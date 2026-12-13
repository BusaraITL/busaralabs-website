from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from staging import PROJECT, check_target, document, once, unpack

class Staging(unittest.TestCase):
    def test_isolation(self):
        clean = dict(name=PROJECT, production_branch='main', subdomain=PROJECT+'.pages.dev',
                     source=dict(config=dict(owner='BusaraITL', repo_name=PROJECT,
                                             production_branch='main', preview_deployment_setting='none')),
                     deployment_configs=dict(preview={}))
        check_target(clean)
        for key in ['env_vars','d1_databases','kv_namespaces','queue_producers','services','web_analytics_tag']:
            case = deepcopy(clean)
            case['deployment_configs']['preview'][key] = {'unsafe':True}
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_target(case)
        for obj,key in [(clean,'production_branch'),(clean['source']['config'],'preview_deployment_setting')]:
            saved = obj[key]
            obj[key] = 'staging'
            with self.assertRaises(ValueError):
                check_target(clean)
            obj[key] = saved

    def test_report_all_categories_without_values(self):
        project = dict(name=PROJECT, production_branch='main', subdomain=PROJECT+'.pages.dev',
                       source=dict(config=dict(owner='BusaraITL',repo_name=PROJECT,
                                               production_branch='main', preview_deployment_setting='all')),
                       deployment_configs=dict(preview=dict(
                           d1_databases={'private_name': 'private_id'},
                           kv_namespaces={}, services=None,
                           queue_producers={'hidden': True},
                           env_vars={'private_variable': 'private_value'})))
        with self.assertRaises(ValueError) as error:
            check_target(project)
        self.assertEqual(str(error.exception),
                         'Cloudflare Preview blocked before upload: d1_databases, '
                         'queue_producers, env_vars, preview_deployment_setting must be none')

    def test_exact_bytes(self):
        blob = once('B2')
        self.assertNotEqual(document(blob,'1'*40), document(blob,'2'*40))
        with TemporaryDirectory() as temp:
            unpack(blob, Path(temp).resolve()/'public')
            with self.assertRaises(ValueError):
                unpack(blob+b'changed',Path(temp)/'other')
        with self.assertRaises(ValueError):
            document(once('B1'),'1'*40)

    def test_deploy_rejects_wrong_branch_or_approval_before_network(self):
        from unittest.mock import patch
        from staging import deploy, REPO, REF
        sha = '1'*40
        for ref, approval in [('refs/heads/main',sha),(REF,'2'*40)]:
            with patch.dict('os.environ',dict(GITHUB_REPOSITORY=REPO,GITHUB_REF=ref,
                            GITHUB_EVENT_NAME='push', STAGING_APPROVED_SHA=approval)):
                with self.assertRaises(ValueError):
                    deploy(Path('unread'),sha)

    def test_isolated_upload_mock(self):
        import json
        from unittest.mock import patch, MagicMock
        from staging import deploy, prepare, REPO, REF, FILES
        sha = '1'*40
        project = dict(name=PROJECT, production_branch='main', subdomain=PROJECT+'.pages.dev',
                       source=dict(config=dict(owner='BusaraITL',repo_name=PROJECT,
                                               production_branch='main',preview_deployment_setting='none')),
                       deployment_configs=dict(preview={}))
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(dict(success=True,result=project))
        with TemporaryDirectory() as temp:
            folder = Path(temp)/'release'
            prepare(folder,sha)
            env = dict(GITHUB_REPOSITORY=REPO,GITHUB_REF=REF,GITHUB_EVENT_NAME='push',
                       STAGING_APPROVED_SHA=sha, RUNNER_TEMP=temp, CLOUDFLARE_ACCOUNT_ID='0'*32,
                       ATTESTATION_BUNDLE='fixture', GH_TOKEN='fixture', CLOUDFLARE_API_TOKEN='fixture')
            def inspect(cmd, **kwargs):
                if cmd[0]=='gh':
                    self.assertNotIn('CLOUDFLARE_API_TOKEN',kwargs['env'])
                    return
                self.assertEqual(cmd[1:3],['pages','deploy'])
                self.assertEqual(cmd[-4:],['--branch','staging','--commit-hash',sha])
                self.assertEqual(Path(cmd[3]),kwargs['cwd']/'public')
                self.assertEqual({p.name for p in Path(cmd[3]).iterdir()},FILES)
                self.assertNotIn('GH_TOKEN',kwargs['env'])
            with patch.dict('os.environ',env), patch('urllib.request.urlopen',return_value=response), \
                    patch('subprocess.run',side_effect=inspect) as run:
                deploy(folder,sha)
                self.assertEqual(run.call_count,2)
