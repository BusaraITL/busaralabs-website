"""Static-only handoff for the protected staging branch. No root Wrangler config."""
import io
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile

from check_build import once
from release import FILES, capture, digest, manifest, package, require

PROJECT = 'busaralabs-website'
REPO = 'BusaraITL/busaralabs-website'
REF = 'refs/heads/staging'
# Pin the reviewed website independently of any workflow-only merge commit.
B2 = 'c2378aa6dd7063b4de931a7b140effee59059489b1a2c47e0250e121a1222405'


def document(blob, sha):
    if digest(blob) != B2:
        raise ValueError('Artifact digest mismatch')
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


# Only fixed labels are logged. Never print Cloudflare payloads or binding names.
RESOURCES = set("""
d1_databases kv_namespaces r2_buckets durable_object_namespaces services
queue_producers queues analytics_engine_datasets hyperdrive_bindings
vectorize_bindings ai_bindings mtls_certificates bindings send_email
dispatch_namespaces browsers email_senders env_vars web_analytics_tag
web_analytics_token fail_open secrets functions workers ai vectorize
hyperdrive browser browser_rendering images workflows pipelines email
""".split())
METADATA = set("""
compatibility_date compatibility_flags placement usage_model limits
always_use_latest_compatibility_date build_image_major_version
wrangler_config_hash deployment_trigger typed_summary observability
""".split())


def check_target(project):
    if not isinstance(project, dict):
        raise ValueError('Unverifiable Pages project')
    errors = []
    if project.get('name') != PROJECT or project.get('subdomain') != PROJECT + '.pages.dev':
        errors.append('Incorrect Pages project')
    source = project.get('source')
    config = source.get('config') if isinstance(source, dict) else None
    if not isinstance(config, dict):
        errors.append('Unverifiable Git configuration')
        config = {}
    if (str(config.get('owner')).lower() != 'busaraitl' or
            config.get('repo_name') != PROJECT):
        errors.append('Incorrect Git repository')
    if project.get('production_branch') != 'main' or config.get('production_branch') != 'main':
        errors.append('Incorrect production branch mapping')
    if config.get('production_deployments_enabled') is not False:
        errors.append('Automatic production deployment enabled or unverified')
    configs = project.get('deployment_configs')
    blockers = []
    for name in ('production', 'preview'):
        section = configs.get(name) if isinstance(configs, dict) else None
        if not isinstance(section, dict):
            errors.append('Unverifiable resource configuration for ' + name)
            continue
        present = sorted((k for k in RESOURCES if section.get(k)),
                         key=lambda k: (k == 'env_vars', k))
        variables = section.get('env_vars')
        if isinstance(variables, dict) and any(isinstance(v, dict) and
                v.get('type') == 'secret_text' for v in variables.values()):
            present.append('secret_text')
        print(name, 'populated categories:', ', '.join(present) or 'none detected')
        if name == 'preview':
            blockers.extend(present)
            if any(section[k] for k in section.keys() - RESOURCES - METADATA):
                errors.append('Unverifiable resource configuration: unknown populated Preview field')
            for key in RESOURCES - {'fail_open', 'web_analytics_tag', 'web_analytics_token'}:
                if section.get(key) is not None and not isinstance(section[key], (dict, list)):
                    errors.append('Unverifiable resource configuration: ' + key)
    if config.get('preview_deployment_setting') != 'none':
        blockers.append('preview_deployment_setting must be none')
    if blockers:
        errors.append('Cloudflare Preview blocked before upload: ' + ', '.join(blockers))
    if errors:
        raise ValueError(' | '.join(errors))


def preview_patch(project):
    """Plan only the legacy Preview detachments. Never send actual resource IDs."""
    import copy
    import tomllib
    planned = copy.deepcopy(project)
    configs = planned.get('deployment_configs', {})
    preview = configs.get('preview')
    production = configs.get('production')
    if not isinstance(preview, dict) or not isinstance(production, dict):
        raise ValueError('Cannot verify Preview and Production configuration')
    legacy = tomllib.loads((Path(__file__).resolve().parents[1] / 'wrangler.toml').read_text())['env']['preview']
    expected = {
        'd1_databases': ('DB', 'id', legacy['d1_databases'][0]['database_id']),
        'kv_namespaces': ('RATE_LIMIT_KV', 'namespace_id', legacy['kv_namespaces'][0]['id']),
        'queue_producers': ('CONTACT_QUEUE', 'name', 'contact-staging'),
    }
    changes = {}
    for kind, (name, field, identity) in expected.items():
        bindings = preview.get(kind)
        if not bindings:
            continue
        live = production.get(kind)
        if (not isinstance(bindings, dict) or set(bindings) != {name}
                or not isinstance(bindings[name], dict) or bindings[name].get(field) != identity
                or not isinstance(live, dict) or not live
                or any(not isinstance(item, dict) or not item.get(field) or item[field] == identity
                       for item in live.values())):
            raise ValueError('Unexpected or shared binding, no change: ' + kind)
        changes[kind] = {name: None}
        preview[kind] = {}
    variables = preview.get('env_vars')
    if variables:
        if not isinstance(variables, dict) or any(
                name not in legacy['vars'] or not isinstance(item, dict)
                or item.get('type') != 'plain_text' or item.get('value') != legacy['vars'][name]
                for name, item in variables.items()):
            raise ValueError('Unexpected Preview variable or secret, no change')
        changes['env_vars'] = dict.fromkeys(variables)
        preview['env_vars'] = {}
    if preview.get('fail_open') is True:
        changes['fail_open'] = preview['fail_open'] = False
    elif preview.get('fail_open') is not False:
        raise ValueError('Cannot verify Preview fail mode')
    print('Checking proposed configuration before any update')
    check_target(planned)
    if not changes:
        return None
    if preview.get('wrangler_config_hash'):
        changes['wrangler_config_hash'] = preview['wrangler_config_hash']
    return {'deployment_configs': {'preview': changes}}


def configure_target(url, token, sha):
    project = cloudflare(url, token)
    if os.environ.get('PREVIEW_CLEANUP_SHA') == sha:
        payload = preview_patch(project)
        if payload:
            print('Applying approved Preview-only configuration')
            cloudflare(url, token, payload)
            current = cloudflare(url, token)
            if (current.get('deployment_configs', {}).get('production') !=
                    project['deployment_configs']['production']):
                raise ValueError('Production configuration changed during update, upload stopped')
            project = current
    check_target(project)
    if project['deployment_configs']['preview'].get('fail_open') is not False:
        raise ValueError('Cannot verify Preview fail-closed mode')


def cloudflare(url, token, payload=None):
    request = urllib.request.Request(url, headers={'Authorization': 'Bearer '+token})
    if payload is not None:
        request.method = 'PATCH'
        request.add_header('Content-Type', 'application/json')
        request.data = json.dumps(payload).encode()
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.load(response)
    except urllib.error.HTTPError as err:
        raise ValueError({401: 'Cloudflare authentication failed',
                          403: 'Cloudflare permission denied',
                          404: 'Pages project or deployment unavailable'}.get(
                              err.code, 'Cloudflare configuration request failed')) from None
    except (OSError, ValueError):
        raise ValueError('Unverifiable Cloudflare response') from None
    if not isinstance(data, dict) or data.get('success') is not True or not isinstance(data.get('result'), dict):
        raise ValueError('Unverifiable Cloudflare resource configuration')
    return data['result']


def confirm_upload(report, url, token, sha):
    try:
        records = [json.loads(line) for line in report.read_text().splitlines() if line.strip()]
        [entry] = [item for item in records if item.get('type') == 'pages-deploy']
        uid = entry['deployment_id']
        if not re.fullmatch(r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}', uid):
            raise ValueError()
    except (OSError, ValueError, AttributeError, TypeError, KeyError):
        raise ValueError('Deployment ID unverifiable after upload') from None
    print('Cloudflare deployment ID:', uid)
    result = cloudflare(url + '/deployments/' + uid, token)
    metadata = result['deployment_trigger']['metadata']
    if (result['id'] != uid or result['project_name'] != PROJECT or
            result['environment'] != 'preview' or metadata['branch'] != 'staging' or
            metadata['commit_hash'] != sha or result['latest_stage']['status'] != 'success' or
            result.get('is_functions') or result.get('env_vars') or
            not re.fullmatch(r'https://[a-z0-9-]+\.' + re.escape(PROJECT) + r'\.pages\.dev/?', result['url'])):
        raise ValueError('Deployment failed or staging identity unverified after upload')
    print('Verified Preview metadata:', result['url'], sha, B2)


def unpack(blob, folder):
    if digest(blob) != B2:
        raise ValueError('Artifact digest mismatch')
    folder.mkdir()
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        require(z.namelist() == sorted(FILES))
        for name in FILES:
            (folder / name).parent.mkdir(exist_ok=True)
            (folder / name).write_bytes(z.read(name))
    require(package(capture(folder)) == blob)


def check_approval(raw, sha):
    if raw is None or raw == '':
        raise ValueError("Missing staging SHA approval")
    approved = raw.rstrip("\r\n")
    if not re.fullmatch(r"[0-9a-f]{40}", approved):
        raise ValueError("Malformed staging SHA approval")
    if approved != sha:
        raise ValueError("Approved SHA differs from the checked-out staging commit")


def deploy(folder, sha):
    for key, expected in (('GITHUB_REPOSITORY', REPO), ('GITHUB_REF', REF),
                          ('GITHUB_EVENT_NAME', 'push')):
        if os.environ.get(key) != expected:
            raise ValueError(f"Staging deployment rejected: unexpected {key}")
    check_approval(os.environ.get('STAGING_APPROVED_SHA'), sha)
    blob = (folder / 'artifact.zip').read_bytes()
    expected = document(blob, sha)
    # Verify the exact expected manifest, outside the checkout and independently
    # of the candidate-supplied build output directory.
    with tempfile.TemporaryDirectory(dir=os.environ['RUNNER_TEMP']) as tmp:
        path = Path(tmp).resolve()
        signed = path / 'manifest.json'
        signed.write_bytes(expected)
        try:
            subprocess.run(['gh','attestation','verify',str(signed),'--repo',REPO,
                            '--bundle',os.environ['ATTESTATION_BUNDLE'],
                            '--signer-workflow',REPO+'/.github/workflows/deploy.yml',
                            '--source-ref',REF,'--source-digest',sha], check=True, capture_output=True, cwd=path,
                           env=dict(PATH=os.environ['PATH'], HOME=tmp, GH_TOKEN=os.environ['GH_TOKEN']))
        except (OSError, subprocess.CalledProcessError):
            raise ValueError('Invalid or unverifiable release signature') from None
        account = os.environ['CLOUDFLARE_ACCOUNT_ID']
        token = os.environ['CLOUDFLARE_API_TOKEN']
        if not re.fullmatch('[a-f0-9]{32}', account) or not token:
            raise ValueError('Missing or malformed Cloudflare credentials')
        url = f'https://api.cloudflare.com/client/v4/accounts/{account}/pages/projects/{PROJECT}'

        public = path / 'public'
        unpack(blob, public)
        configure_target(url, token, sha)
        cli = Path(__file__).resolve().parents[1] / 'node_modules/.bin/wrangler'
        env = dict(PATH=os.environ['PATH'], HOME=tmp, CI='true', WRANGLER_SEND_METRICS='false',
                   CLOUDFLARE_ACCOUNT_ID=account, CLOUDFLARE_API_TOKEN=token)
        report = path / 'wrangler-output.jsonl'
        env['WRANGLER_OUTPUT_FILE_PATH'] = str(report)
        try:
            subprocess.run([str(cli),'pages','deploy',str(public),'--project-name',PROJECT,
                            '--branch','staging','--commit-hash',sha],cwd=path,env=env,check=True,capture_output=True)
        except subprocess.CalledProcessError as exc:
            output = (exc.stdout or b'') + (exc.stderr or b'')
            if b'code: 10000]' in output or b'Authentication error' in output:
                raise ValueError('Cloudflare upload authentication failed') from None
            if b'403 Forbidden' in output or b'permission denied' in output.lower():
                raise ValueError('Cloudflare upload permission denied') from None
            raise ValueError('Cloudflare deployment failed') from None
        if package(capture(public)) != blob:
            raise ValueError('Artifact digest mismatch after upload')
        confirm_upload(report, url, token, sha)



if __name__ == '__main__':
    operation = {'prepare': prepare, 'deploy': deploy}[sys.argv[1]]
    revision = subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip()
    require(revision == os.environ['GITHUB_SHA'])
    if operation is deploy:
        head = subprocess.run(['gh', 'api', 'repos/' + REPO + '/git/ref/heads/staging',
                               '--jq', '.object.sha'], capture_output=True, text=True,
                              env=dict(PATH=os.environ['PATH'], HOME=os.environ['HOME'],
                                       GH_TOKEN=os.environ['GH_TOKEN']))
        if head.returncode or head.stdout.strip() != revision:
            raise ValueError('Staging HEAD changed or cannot be verified')
    operation(Path(os.environ['RUNNER_TEMP']) / 'b2-release', revision)
