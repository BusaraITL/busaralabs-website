"""Static-only handoff for the protected staging branch. No root Wrangler config."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

from check_build import once
from release import FILES, capture, digest, manifest, package, require

PROJECT = 'busaralabs-website'
REPO = 'BusaraITL/busaralabs-website'
REF = 'refs/heads/staging'
# Pin the reviewed website independently of any workflow-only merge commit.
B2 = 'b236fde4f357335aa18ee61063f382058e24fc72fcb6830126d2daa7c72e712c'


def document(blob, sha):
    require(digest(blob) == B2)
    record = json.loads(manifest(blob, sha))
    record.update(scope='busara/staging/static/v1', project=PROJECT, branch='staging')
    return json.dumps(record, sort_keys=True, separators=(',', ':')).encode()


def prepare(folder, sha):
    blob = once('B2')
    require(blob == once('B2'))
    data = document(blob, sha)
    folder.mkdir()
    (folder / 'artifact.zip').write_bytes(blob)
    (folder / 'manifest.json').write_bytes(data)
    print(sha, digest(blob), digest(data))


def check_target(project):
    require(project['name'] == PROJECT and project['production_branch'] == 'main')
    require(project['subdomain'] == PROJECT + '.pages.dev')
    preview = project['deployment_configs']['preview']
    # Only fixed category labels may appear in public Actions logs.
    categories = ('d1_databases', 'kv_namespaces', 'r2_buckets', 'durable_object_namespaces',
                'services', 'queue_producers', 'queues', 'analytics_engine_datasets',
                'hyperdrive_bindings', 'vectorize_bindings', 'ai_bindings', 'mtls_certificates',
                'bindings', 'send_email', 'dispatch_namespaces', 'browsers', 'email_senders',
                'env_vars', 'web_analytics_tag', 'fail_open')
    blockers = [key for key in categories if preview.get(key)]
    config = project['source']['config']
    if config.get('preview_deployment_setting') != 'none':
        blockers.append('preview_deployment_setting must be none')
    if blockers:
        raise ValueError('Cloudflare Preview blocked before upload: ' + ', '.join(blockers))
    require(config['production_branch'] == 'main')
    require(config['owner'].lower() == 'busaraitl' and config['repo_name'] == 'busaralabs-website')


def unpack(blob, folder):
    require(digest(blob) == B2)
    folder.mkdir()
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        require(z.namelist() == sorted(FILES))
        for name in FILES:
            (folder / name).write_bytes(z.read(name))
    require(package(capture(folder)) == blob)


def deploy(folder, sha):
    require(os.environ['GITHUB_REPOSITORY'] == REPO and os.environ['GITHUB_REF'] == REF)
    require(os.environ['GITHUB_EVENT_NAME'] == 'push' and os.environ['STAGING_APPROVED_SHA'] == sha)
    blob = (folder / 'artifact.zip').read_bytes()
    expected = document(blob, sha)
    # Verify the exact expected manifest, outside the checkout and independently
    # of the candidate-supplied build output directory.
    with tempfile.TemporaryDirectory(dir=os.environ['RUNNER_TEMP']) as tmp:
        path = Path(tmp).resolve()
        signed = path / 'manifest.json'
        signed.write_bytes(expected)
        subprocess.run(['gh','attestation','verify',str(signed),'--repo',REPO,
                        '--bundle',os.environ['ATTESTATION_BUNDLE'],
                        '--signer-workflow',REPO+'/.github/workflows/deploy.yml',
                        '--source-ref',REF,'--source-digest',sha], check=True, cwd=path,
                       env=dict(PATH=os.environ['PATH'], HOME=tmp, GH_TOKEN=os.environ['GH_TOKEN']))
        account = os.environ['CLOUDFLARE_ACCOUNT_ID']
        token = os.environ['CLOUDFLARE_API_TOKEN']
        require(len(account) == 32 and all(c in '0123456789abcdef' for c in account) and token)
        url = f'https://api.cloudflare.com/client/v4/accounts/{account}/pages/projects/{PROJECT}'
        request = urllib.request.Request(url, headers={'Authorization': 'Bearer '+token})
        with urllib.request.urlopen(request, timeout=20) as response:
            result = json.load(response)
        require(result['success'] is True)
        check_target(result['result'])
        public = path / 'public'
        unpack(blob, public)
        cli = Path(__file__).resolve().parents[1] / 'node_modules/.bin/wrangler'
        env = dict(PATH=os.environ['PATH'], HOME=tmp, CI='true', WRANGLER_SEND_METRICS='false',
                   CLOUDFLARE_ACCOUNT_ID=account, CLOUDFLARE_API_TOKEN=token)
        subprocess.run([str(cli),'pages','deploy',str(public),'--project-name',PROJECT,
                        '--branch','staging','--commit-hash',sha],cwd=path,env=env,check=True)
        require(package(capture(public)) == blob)


if __name__ == '__main__':
    operation = {'prepare': prepare, 'deploy': deploy}[sys.argv[1]]
    revision = subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip()
    require(revision == os.environ['GITHUB_SHA'])
    operation(Path(os.environ['RUNNER_TEMP']) / 'b2-release', revision)
