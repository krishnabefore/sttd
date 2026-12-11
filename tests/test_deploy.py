"""Tests for deploy_wsgi.py (the public-server entry point). It runs in a separate process because it sets
environment variables when imported. No database is needed.
Run:  python -m unittest tests.test_deploy -v"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROBE = """
import json, os
import deploy_wsgi
app = deploy_wsgi.application
c = app.test_client()
body = {'language': 'Python', 'code': 'print(1)', 'stdin': ''}
out = {'cookie_secure': app.config['SESSION_COOKIE_SECURE'], 'backend': os.environ['DB_BACKEND'],
       'secret_set': bool(app.secret_key), 'debug': app.debug}
for action in ('run', 'samples', 'submit'):
    r = c.post('/api/problems/two-sum/' + action, json=body)
    out[action] = [r.status_code, r.get_json()['error']]
print('RESULT ' + json.dumps(out))
"""


class DeployEntryPoint(unittest.TestCase):
    def probe(self, extra=None):
        with tempfile.TemporaryDirectory() as d:
            env = {k: v for k, v in os.environ.items() if not k.startswith(('STUDYPATH_', 'DB_'))}
            env['STUDYPATH_SQLITE_PATH'] = os.path.join(d, 'x.db')
            env['PYTHONPATH'] = ROOT
            env.update(extra or {})
            done = subprocess.run([sys.executable, '-c', PROBE], capture_output=True, env=env, cwd=d, timeout=60)
        text = done.stdout.decode()
        self.assertIn('RESULT ', text, done.stderr.decode()[-800:])
        return json.loads(text.split('RESULT ', 1)[1])

    def test_safe_settings_are_the_default(self):
        out = self.probe()
        self.assertEqual(out['backend'], 'sqlite')
        self.assertTrue(out['cookie_secure'])
        self.assertTrue(out['secret_set'])
        self.assertFalse(out['debug'])

    def test_running_code_is_refused_with_a_clear_message(self):
        out = self.probe()
        for action in ('run', 'samples', 'submit'):
            self.assertEqual(out[action][0], 503, action)
            self.assertIn('switched off', out[action][1])

    def test_a_real_setting_wins_over_the_default(self):
        out = self.probe({'DB_BACKEND': 'sqlite', 'STUDYPATH_SECURE_COOKIES': '0'})
        self.assertFalse(out['cookie_secure'])

    def test_gitignore_keeps_secrets_and_data_out(self):
        with open(os.path.join(ROOT, '.gitignore'), encoding='utf-8') as f:
            lines = [x.strip() for x in f if x.strip() and not x.startswith('#')]
        for needed in ('studypath.db', '.studypath_secret', 'venv/', '__pycache__/'):
            self.assertIn(needed, lines)


if __name__ == '__main__':
    unittest.main()
