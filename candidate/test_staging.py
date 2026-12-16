from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from staging import PROJECT, check_target, document, once, unpack

class Staging(unittest.TestCase):
    def test_approval_line_endings(self):
        from staging import check_approval
        sha = '09f71eb58f965a3f2faaa319af6743b019d0089c'
        for suffix in ('', '\r', '\n', '\r\n'):
            with self.subTest(suffix=suffix):
                check_approval(sha + suffix, sha)

    def test_invalid_approval(self):
        from staging import check_approval
        sha = 'a'*40
        for value in (None, '', '\n', ' '+sha, sha+' ', sha+'\t', sha.upper(),
                      sha[:-1], sha+'b', 'g'*40, sha[:20]+'\n'+sha[20:],
                      sha+'\n'+sha, 'b'*40+'\r\n', 'b'*40):
            with self.subTest(value=value), self.assertRaises(ValueError):
                check_approval(value, sha)

    def test_isolation(self):
        clean = dict(name=PROJECT, production_branch='main', subdomain=PROJECT+'.pages.dev',
                     source=dict(config=dict(owner='BusaraITL', repo_name=PROJECT,
                                             production_branch='main', production_deployments_enabled=False, preview_deployment_setting='none')),
                     deployment_configs=dict(production={},preview=dict(fail_open=False)))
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
                                               production_branch='main', production_deployments_enabled=False, preview_deployment_setting='all')),
                       deployment_configs=dict(production={},preview=dict(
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
                                               production_branch='main',production_deployments_enabled=False, preview_deployment_setting='none')),
                       deployment_configs=dict(production={},preview=dict(fail_open=False)))
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(dict(success=True,result=project))
        with TemporaryDirectory() as temp:
            folder = Path(temp)/'release'
            prepare(folder,sha)
            env = dict(GITHUB_REPOSITORY=REPO,GITHUB_REF=REF,GITHUB_EVENT_NAME='push',
                       STAGING_APPROVED_SHA=sha+'\r\n', RUNNER_TEMP=temp, CLOUDFLARE_ACCOUNT_ID='0'*32,
                       ATTESTATION_BUNDLE='fixture', GH_TOKEN='fixture', CLOUDFLARE_API_TOKEN='fixture')
            def inspect(cmd, **kwargs):
                if cmd[0]=='gh':
                    self.assertNotIn('CLOUDFLARE_API_TOKEN',kwargs['env'])
                    return
                Path(kwargs['env']['WRANGLER_OUTPUT_FILE_PATH']).write_text(json.dumps(
                    dict(type='pages-deploy', deployment_id='12345678-1234-1234-1234-123456789abc')))
                response.__enter__.return_value.read.return_value = json.dumps(dict(success=True,result=dict(
                    id='12345678-1234-1234-1234-123456789abc', project_name=PROJECT, environment='preview',
                    deployment_trigger=dict(metadata=dict(branch='staging',commit_hash=sha)),
                    latest_stage=dict(status='success'),url='https://abc.'+PROJECT+'.pages.dev')))
                self.assertEqual(cmd[1:3],['pages','deploy'])
                self.assertEqual(cmd[-4:],['--branch','staging','--commit-hash',sha])
                self.assertEqual(Path(cmd[3]),kwargs['cwd']/'public')
                self.assertEqual({p.relative_to(cmd[3]).as_posix() for p in Path(cmd[3]).rglob('*') if p.is_file()},FILES)
                self.assertNotIn('GH_TOKEN',kwargs['env'])
            with patch('builtins.print'), patch.dict('os.environ',env), patch('urllib.request.urlopen',return_value=response), \
                    patch('subprocess.run',side_effect=inspect) as run:
                deploy(folder,sha)
                self.assertEqual(run.call_count,2)

    def test_stale_real_approval(self):
        from staging import check_approval
        with self.assertRaisesRegex(ValueError, 'differs'):
            check_approval('270b50e09eb98a51d66a97deb44a668ea77e09fa',
                           '09f71eb58f965a3f2faaa319af6743b019d0089c')

    def test_approved_commit_invalid_digest_and_signature(self):
        from staging import deploy, REPO, REF
        from unittest.mock import patch
        import subprocess
        sha = '1'*40
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            env = dict(GITHUB_REPOSITORY=REPO, GITHUB_REF=REF, GITHUB_EVENT_NAME='push',
                       STAGING_APPROVED_SHA=sha, RUNNER_TEMP=temp, GH_TOKEN='fixture',
                       ATTESTATION_BUNDLE='invalid')
            with patch.dict('os.environ', env), patch('urllib.request.urlopen') as web, \
                    patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'gh')) as run:
                artifact = folder / 'artifact.zip'
                artifact.write_bytes(b'changed')
                with self.assertRaisesRegex(ValueError, 'digest mismatch'):
                    deploy(folder, sha)
                run.assert_not_called()
            artifact.write_bytes(once('B2'))
            with patch.dict('os.environ', env), patch('urllib.request.urlopen') as request, \
                    patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'gh')) as verify:
                with self.assertRaisesRegex(ValueError, 'signature'):
                    deploy(folder, sha)
                verify.assert_called_once()
                self.assertEqual(verify.call_args.args[0][:3], ['gh','attestation','verify'])
                request.assert_not_called()
            web.assert_not_called()

    def test_provider_errors_redacted(self):
        from staging import cloudflare
        from urllib.error import HTTPError
        from unittest.mock import patch
        for code, label in [(401,'authentication'),(403,'permission'),(404,'unavailable'),(500,'request failed')]:
            with patch('urllib.request.urlopen', side_effect=HTTPError('hidden',code,'private',{},None)):
                with self.assertRaisesRegex(ValueError, label) as err:
                    cloudflare('https://example.invalid', 'fixture')
                self.assertNotIn('private', str(err.exception))

    def test_incomplete_and_unknown_config(self):
        for preview in (None, {'unknown': {'private': True}}, {'services': False}):
            with self.assertRaisesRegex(ValueError, 'Unverifiable resource configuration') as error:
                check_target(dict(deployment_configs=dict(preview=preview)))
            self.assertIn('Incorrect Pages project', str(error.exception))
            self.assertIn('Incorrect production branch mapping', str(error.exception))
            self.assertNotIn('private', str(error.exception))

class PreviewConfiguration(unittest.TestCase):
    def setUp(self):
        import tomllib
        legacy = tomllib.loads((Path(__file__).resolve().parents[1] / 'wrangler.toml').read_text())['env']['preview']
        self.preview = dict(
            d1_databases={'DB': dict(id=legacy['d1_databases'][0]['database_id'])},
            kv_namespaces={'RATE_LIMIT_KV': dict(namespace_id=legacy['kv_namespaces'][0]['id'])},
            queue_producers={'CONTACT_QUEUE': dict(name='contact-staging')},
            env_vars={k: dict(type='plain_text', value=v) for k,v in legacy['vars'].items()},
            fail_open=True)
        self.project = dict(name=PROJECT, production_branch='main', subdomain=PROJECT+'.pages.dev',
            source=dict(config=dict(owner='BusaraITL',repo_name=PROJECT,production_branch='main',
                                    production_deployments_enabled=False,preview_deployment_setting='none')),
            deployment_configs=dict(preview=self.preview,production=dict(
                d1_databases={'DB': dict(id='other')},kv_namespaces={'KV': dict(namespace_id='other')},
                queue_producers={'Q': dict(name='other')})))
        self.clean = deepcopy(self.project)
        self.clean['deployment_configs']['preview'] = dict(fail_open=False)

    def test_exact_patch_and_readback(self):
        from unittest.mock import patch
        from staging import configure_target, preview_patch
        sha = 'a'*40
        expected = dict(deployment_configs=dict(preview=dict(
            d1_databases={'DB':None},kv_namespaces={'RATE_LIMIT_KV':None},
            queue_producers={'CONTACT_QUEUE':None},env_vars=dict.fromkeys(self.preview['env_vars']),
            fail_open=False)))
        self.assertEqual(preview_patch(self.project), expected)
        self.assertIsNone(preview_patch(self.clean))
        with patch.dict('os.environ', PREVIEW_CLEANUP_SHA=sha), patch('staging.cloudflare',
                side_effect=[self.project, {}, self.clean]) as cf:
            configure_target('url','fixture',sha)
            self.assertEqual(cf.call_count,3)
            self.assertEqual(cf.call_args_list[1].args[2],expected)

    def test_reject_unsafe_plans(self):
        from staging import preview_patch
        for key in ('d1_databases','kv_namespaces','queue_producers'):
            case = deepcopy(self.project)
            case['deployment_configs']['production'][key] = self.preview[key]
            with self.assertRaises(ValueError):
                preview_patch(case)
        for extra in [dict(env_vars={'ENVIRONMENT':dict(type='secret_text',value='staging')}),
                      dict(services={'new':{}}), dict(d1_databases={'DB':dict(id='other')}),
                      dict(fail_open=None), dict(env_vars={'unexpected':{}})]:
            case = deepcopy(self.project)
            case['deployment_configs']['preview'].update(extra)
            with self.assertRaises(ValueError):
                preview_patch(case)
        self.project['production_branch']='staging'
        with self.assertRaises(ValueError):
            preview_patch(self.project)

    def test_no_write_without_specific_permission(self):
        from staging import configure_target
        from unittest.mock import patch
        for approval in ('','b'*40):
            with patch.dict('os.environ', PREVIEW_CLEANUP_SHA=approval), patch('staging.cloudflare',
                    return_value=self.project) as cf:
                with self.assertRaises(ValueError):
                    configure_target('url','fixture','a'*40)
                cf.assert_called_once_with('url','fixture')

    def test_readback_blocks_residual_bindings_or_production_drift(self):
        from staging import configure_target
        from unittest.mock import patch
        changed = deepcopy(self.clean)
        changed['deployment_configs']['production'] = {}
        for response in (changed,self.project):
            with patch.dict('os.environ', PREVIEW_CLEANUP_SHA='a'*40), patch('staging.cloudflare',
                    side_effect=[self.project,{},response]):
                with self.assertRaises(ValueError):
                    configure_target('url','fixture','a'*40)
