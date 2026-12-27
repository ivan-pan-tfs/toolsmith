"""Native discovery tests: deliberately use real Hermes, not a fake context."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class AdapterTests(unittest.TestCase):
    def probe(self, *, superpowers=False, remove_skill=False):
        with tempfile.TemporaryDirectory(prefix='toolsmith-adapter-', dir=os.environ['TMPDIR']) as tmp:
            base = Path(tmp)
            home = base / 'profile'
            target = home / 'plugins' / 'toolsmith'
            shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns('.git', '.superpowers', '__pycache__'))
            if remove_skill:
                skill = target / 'hermes' / 'skills' / 'writing-tools' / 'SKILL.md'
                skill.unlink(missing_ok=True)
            enabled = ['toolsmith']
            if superpowers:
                source = Path(os.environ.get('TOOLSMITH_SUPERPOWERS_ROOT', '/home/ipan/.hermes/plugins/superpowers'))
                if not source.is_dir():
                    self.skipTest('Set TOOLSMITH_SUPERPOWERS_ROOT to exercise co-load')
                shutil.copytree(source, home / 'plugins' / 'superpowers', ignore=shutil.ignore_patterns('.git', '__pycache__'))
                enabled.append('superpowers/.hermes-plugin')
            (home / 'config.yaml').write_text('plugins:\n  isolation: in_process\n  enabled:\n' + ''.join('    - '+x+'\n' for x in enabled))
            script = '''
import json, os
from pathlib import Path
from hermes_cli.plugins import PluginManager
m=PluginManager(owner_home=Path(os.environ['HERMES_HOME']))
m.discover_and_load()
p=m._plugins.get('toolsmith')
skill=m._plugin_skills.get('toolsmith:writing-tools', {})
first=m.invoke_hook('pre_llm_call', is_first_turn=True, platform='telegram')
later=m.invoke_hook('pre_llm_call', is_first_turn=False, platform='telegram')
worker=m.invoke_hook('pre_llm_call', is_first_turn=True, platform='subagent')
import sys
sys.path.insert(0, str(Path(os.environ['HERMES_HOME'])/'plugins/toolsmith'))
from hermes_toolsmith.handoff import prepare_task
from hermes_cli.middleware import RequestBlocked
payload=prepare_task(Path(os.environ['HERMES_HOME']), 'Read-only fixture')
import copy
corrupt=copy.deepcopy(payload)
corrupt['tasks'][0]['context']=corrupt['tasks'][0]['context'].replace('higher-priority', 'damaged')
restored=m.invoke_middleware('tool_request', tool_name='delegate_task', args=corrupt, original_args=corrupt)
normalized=any(x.get('args') == payload for x in restored if isinstance(x, dict))
refused=False
try:
    invalid=copy.deepcopy(payload)
    invalid['tasks'][0]['context']='truncated'
    m.invoke_middleware('tool_request', tool_name='delegate_task', args=invalid, original_args=invalid)
except RequestBlocked:
    refused=True
print(json.dumps({'loaded': bool(p and p.enabled), 'portable': p.manifest.portable if p else None,
 'normalized': normalized, 'fail_closed': refused,
 'skill': bool(skill), 'description': bool(skill.get('description')), 'path': str(skill.get('path', '')),
 'first': first, 'later': later, 'worker': worker, 'skills': list(m._plugin_skills),
 'initialized': (Path.home()/'.local/share/toolsmith').exists()}))
'''
            env = dict(os.environ, HOME=str(base/'home'), HERMES_HOME=str(home), PYTHONDONTWRITEBYTECODE='1')
            result = subprocess.run([sys.executable, '-c', script], env=env, cwd=base, capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout.strip().splitlines()[-1])

    def test_native_discovery_and_nonempty_description(self):
        data = self.probe()
        self.assertTrue(data['loaded'])
        self.assertFalse(data['portable'], 'root portable manifest must not shadow native adapter')
        self.assertTrue(data['skill'])
        self.assertTrue(data['description'])
        self.assertIn('/hermes/skills/writing-tools/', data['path'])

    def test_controller_bootstrap_only(self):
        data = self.probe()
        contexts = '\n'.join(x.get('context', '') for x in data['first'])
        self.assertIn('Toolsmith (Hermes)', contexts)
        self.assertIn('toolsmith:writing-tools', contexts)
        self.assertIn('bin/toolsmith-hermes', contexts)
        self.assertEqual(data['later'], [])
        self.assertEqual(data['worker'], [])
        self.assertFalse(data['initialized'], 'loading a plugin must not initialize a tools repository')

    def test_actual_native_normalizer_restores_and_refuses_partial_handoffs(self):
        data = self.probe()
        self.assertTrue(data['normalized'])
        self.assertTrue(data['fail_closed'])

    def test_missing_overlay_fails_closed(self):
        data = self.probe(remove_skill=True)
        self.assertFalse(data['loaded'])
        self.assertFalse(data['skill'])

    def test_coload_superpowers_without_namespace_collision(self):
        data = self.probe(superpowers=True)
        self.assertTrue(data['loaded'])
        self.assertIn('toolsmith:writing-tools', data['skills'])
        self.assertTrue(any(x.endswith(':using-superpowers') for x in data['skills']))
        contexts = '\n'.join(x.get('context', '') for x in data['first'])
        self.assertEqual(contexts.count('Toolsmith (Hermes)'), 1)


if __name__ == '__main__':
    unittest.main()
