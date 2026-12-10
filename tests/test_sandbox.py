"""Tests for sandbox.py and judge_worker.py: the container command, the way answers are accepted or refused,
the fail-closed rule for public servers, and the settings.

Docker itself is not needed: a small stand-in program plays the part of `docker run`, runs the real judge worker,
and records the exact command it was given. To test the real thing on a server, run  python sandbox.py selftest.
Run:  python -m unittest tests.test_sandbox -v"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import executor
import judge
import sandbox

class Fake(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.script = os.path.join(ROOT, 'tests', 'fake_docker.py')
        self.log = os.path.join(self.dir.name, 'calls.log')
        env = {'STUDYPATH_SANDBOX': 'docker', 'FAKE_DOCKER_LOG': self.log, 'FAKE_ROOT': ROOT}
        self.patches = [mock.patch.dict(os.environ, env),
                        mock.patch.object(sandbox, 'docker_argv', lambda: [sys.executable, self.script])]
        for p in self.patches:
            p.start()
        for key in ('STUDYPATH_PUBLIC', 'STUDYPATH_ALLOW_UNSAFE_LOCAL', 'FAKE_MODE', 'FAKE_REPLY'):
            os.environ.pop(key, None)

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.dir.cleanup()

    def calls(self):
        try:
            with open(self.log) as f:
                return [json.loads(line) for line in f if line.strip()]
        except OSError:
            return []


class TheContainerCommand(Fake):
    def test_the_container_is_locked_down(self):
        judge.run_custom('Python', 'print(1)', '')
        run = next(c for c in self.calls() if c[0] == 'run')
        text = ' '.join(run)
        for needed in ('--rm', '-i', '--read-only', '--cap-drop ALL', 'no-new-privileges', '--network none',
                       '--user 65534:65534', '--pids-limit', '--memory', '--memory-swap', '--cpus', 'studypath-judge'):
            self.assertIn(needed, text)
        for forbidden in ('--privileged', '-v ', '--volume', '--mount', '--env', ' -e ', '--env-file',
                          '--network host', '--pid ', '--cap-add', '/var/run/docker.sock'):
            self.assertNotIn(forbidden, text)
        self.assertEqual(run[-1], 'studypath-judge')

    def test_settings_change_the_command(self):
        with mock.patch.dict(os.environ, {'STUDYPATH_SANDBOX_MEMORY': '1g', 'STUDYPATH_SANDBOX_CPUS': '2',
                                          'STUDYPATH_SANDBOX_PIDS': '99', 'STUDYPATH_JUDGE_IMAGE': 'mine/judge:2'}):
            cmd = sandbox.docker_command('sp-x')
        self.assertEqual(cmd[cmd.index('--memory') + 1], '1g')
        self.assertEqual(cmd[cmd.index('--memory-swap') + 1], '1g')
        self.assertEqual(cmd[cmd.index('--cpus') + 1], '2')
        self.assertEqual(cmd[cmd.index('--pids-limit') + 1], '99')
        self.assertEqual(cmd[-1], 'mine/judge:2')

    def test_each_run_gets_its_own_container_name(self):
        judge.run_custom('Python', 'print(1)', '')
        judge.run_custom('Python', 'print(2)', '')
        names = [c[c.index('--name') + 1] for c in self.calls() if c[0] == 'run']
        self.assertEqual(len(set(names)), 2)
        self.assertTrue(all(n.startswith('sp-') for n in names))


class TheAnswers(Fake):
    def test_run_custom_in_the_container_matches_a_local_run(self):
        remote = judge.run_custom('Python', 'print(int(input()) * 2)', '21\n')
        with mock.patch.dict(os.environ, {'STUDYPATH_SANDBOX': 'local'}):
            local = judge.run_custom('Python', 'print(int(input()) * 2)', '21\n')
        self.assertEqual(remote['status'], 'ok')
        self.assertEqual(remote['stdout'], local['stdout'])
        self.assertEqual(remote['stdout'].strip(), '42')

    def test_judging_in_the_container_gives_the_usual_verdicts(self):
        tests = [{'input_text': '2\n', 'expected_text': '4\n', 'is_public': True},
                 {'input_text': '5\n', 'expected_text': '10\n', 'is_public': False}]
        good = judge.judge('Python', 'print(int(input()) * 2)', tests)
        self.assertEqual((good['verdict'], good['passed'], good['total']), ('Accepted', 2, 2))
        bad = judge.judge('Python', 'print(int(input()) * 3)', tests)
        self.assertEqual(bad['verdict'], 'Wrong Answer')
        hidden = bad['cases'][1]
        self.assertNotIn('expected', hidden)
        self.assertNotIn('input', hidden)

    def test_a_compile_error_comes_back_as_a_verdict(self):
        v = judge.judge('Python', 'print(', [{'input_text': '', 'expected_text': '1\n', 'is_public': True}])
        self.assertIn(v['verdict'], ('Runtime Error', 'Compilation Error'))

    def test_only_the_three_test_fields_are_sent(self):
        seen = {}
        real = sandbox.run

        def spy(op, payload):
            seen.update(payload)
            return real(op, payload)
        with mock.patch.object(sandbox, 'run', spy):
            judge.judge('Python', 'print(1)', [{'input_text': '', 'expected_text': '1\n', 'is_public': 1,
                                                 'test_id': 7, 'problem_id': 3}])
        self.assertEqual(set(seen['tests'][0]), {'input_text', 'expected_text', 'is_public'})

    def test_bad_requests_are_still_refused_before_any_container_starts(self):
        with self.assertRaises(judge.BadRequest):
            judge.run_custom('Python', '   ', '')
        self.assertEqual(self.calls(), [])

    def test_errors_from_inside_the_container_become_the_usual_exceptions(self):
        os.environ['FAKE_MODE'] = 'reply'
        os.environ['FAKE_REPLY'] = json.dumps({'ok': False, 'kind': 'bad_request', 'error': 'Write some code first.'})
        with self.assertRaises(judge.BadRequest):
            judge.run_custom('Python', 'print(1)', '')
        os.environ['FAKE_REPLY'] = json.dumps({'ok': False, 'kind': 'language', 'error': 'Java is not installed.'})
        with self.assertRaises(executor.LanguageUnavailable):
            judge.run_custom('Python', 'print(1)', '')
        os.environ['FAKE_REPLY'] = json.dumps({'ok': False, 'kind': 'error', 'error': 'KeyError'})
        with self.assertRaises(sandbox.SandboxUnavailable):
            judge.run_custom('Python', 'print(1)', '')

    def test_an_answer_without_the_secret_token_is_ignored(self):
        os.environ['FAKE_MODE'] = 'forge'
        with self.assertRaises(sandbox.SandboxUnavailable):
            judge.judge('Python', 'print(1)', [{'input_text': '', 'expected_text': '1\n', 'is_public': True}])

    def test_a_failing_container_is_a_clean_503_style_error(self):
        os.environ['FAKE_MODE'] = 'crash'
        with self.assertRaises(sandbox.SandboxUnavailable) as caught:
            judge.run_custom('Python', 'print(1)', '')
        self.assertIsInstance(caught.exception, executor.SlotTimeout)           # the API turns it into a 503
        self.assertNotIn('Unable to find image', str(caught.exception))           # no server details for the learner

    def test_docker_missing_is_a_clean_error(self):
        with mock.patch.object(sandbox, 'docker_argv', lambda: [os.path.join(self.dir.name, 'nope')]):
            with self.assertRaises(sandbox.SandboxUnavailable) as caught:
                judge.run_custom('Python', 'print(1)', '')
        self.assertIn('not available', str(caught.exception))

    def test_a_stuck_container_is_killed(self):
        os.environ['FAKE_MODE'] = 'hang'
        started = time.monotonic()
        with mock.patch.object(sandbox, 'deadline_s', lambda op, payload: 1.0):
            with self.assertRaises(sandbox.SandboxUnavailable) as caught:
                judge.run_custom('Python', 'print(1)', '')
        self.assertLess(time.monotonic() - started, 20)
        self.assertIn('too long', str(caught.exception))
        calls = self.calls()
        kills = [c for c in calls if c[0] == 'kill']
        runs = [c for c in calls if c[0] == 'run']
        self.assertEqual(len(kills), 1)
        self.assertEqual(kills[0][1], runs[0][runs[0].index('--name') + 1])

    def test_the_deadline_grows_with_the_number_of_tests_but_is_capped(self):
        small = sandbox.deadline_s('judge', {'tests': [1] * 2, 'time_limit_ms': 2000})
        big = sandbox.deadline_s('judge', {'tests': [1] * 20, 'time_limit_ms': 2000})
        self.assertGreater(big, small)
        self.assertLessEqual(sandbox.deadline_s('judge', {'tests': [1] * 5000, 'time_limit_ms': 10000}), 300)


class SettingsAndPublicMode(unittest.TestCase):
    def setUp(self):
        keys = ('STUDYPATH_SANDBOX', 'STUDYPATH_PUBLIC', 'STUDYPATH_ALLOW_UNSAFE_LOCAL')
        self.saved = {k: os.environ.pop(k, None) for k in keys}

    def tearDown(self):
        for k, v in self.saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def test_default_is_the_old_local_behaviour(self):
        self.assertFalse(sandbox.isolated())
        r = judge.run_custom('Python', 'print(7)', '')
        self.assertEqual(r['stdout'].strip(), '7')

    def test_a_public_server_without_a_sandbox_refuses_to_run_code(self):
        os.environ['STUDYPATH_PUBLIC'] = '1'
        with self.assertRaises(sandbox.SandboxUnavailable):
            judge.run_custom('Python', 'print(7)', '')
        with self.assertRaises(sandbox.SandboxUnavailable):
            judge.judge('Python', 'print(7)', [{'input_text': '', 'expected_text': '7\n', 'is_public': True}])

    def test_the_unsafe_override_is_explicit(self):
        os.environ['STUDYPATH_PUBLIC'] = '1'
        os.environ['STUDYPATH_ALLOW_UNSAFE_LOCAL'] = '1'
        self.assertEqual(judge.run_custom('Python', 'print(7)', '')['stdout'].strip(), '7')

    def test_a_typo_in_the_mode_fails_closed(self):
        os.environ['STUDYPATH_SANDBOX'] = 'dockr'
        with self.assertRaises(sandbox.SandboxUnavailable):
            sandbox.isolated()

    def test_docker_mode_offers_every_language_and_says_so(self):
        os.environ['STUDYPATH_SANDBOX'] = 'docker'
        self.assertTrue(all(executor.available_languages().values()))
        info = executor.sandbox_info()
        self.assertEqual(info['mode'], 'docker')
        self.assertTrue(info['network_isolated'])

    def test_status_command_runs(self):
        with mock.patch('builtins.print') as shown:
            self.assertEqual(sandbox.main(['sandbox.py', 'status']), 0)
        self.assertTrue(shown.called)
        with mock.patch('builtins.print') as shown:
            self.assertEqual(sandbox.main(['sandbox.py']), 2)
        self.assertIn('Usage', shown.call_args[0][0])

    def test_the_image_files_exist(self):
        for name in sandbox.IMAGE_FILES + ['Dockerfile.judge']:
            self.assertTrue(os.path.exists(os.path.join(ROOT, name)), name)
        with open(os.path.join(ROOT, 'Dockerfile.judge')) as f:
            text = f.read()
        self.assertIn('USER 65534', text)
        for name in sandbox.IMAGE_FILES:
            self.assertIn(name, text)


class TheWorker(unittest.TestCase):
    """The program that runs inside the container, started directly."""

    def ask(self, request):
        env = dict(os.environ, STUDYPATH_SANDBOX='docker')       # the worker must force local mode itself
        done = subprocess.run([sys.executable, os.path.join(ROOT, 'judge_worker.py')], input=json.dumps(request).encode(),
                              capture_output=True, env=env, cwd=ROOT, timeout=60)
        last = done.stdout.decode().strip().splitlines()[-1]
        token, _, body = last.partition(' ')
        return token, json.loads(body)

    def test_it_answers_with_the_token_it_was_given(self):
        token, answer = self.ask({'op': 'ping', 'token': 'abc123'})
        self.assertEqual(token, 'abc123')
        self.assertTrue(answer['ok'])
        self.assertTrue(answer['result']['languages']['Python'])

    def test_the_learners_output_cannot_pose_as_the_answer(self):
        code = 'print("abc123 " + \'{"ok": true, "result": {"verdict": "Accepted"}}\')'
        token, answer = self.ask({'op': 'run_custom', 'token': 'abc123', 'language': 'Python', 'code': code,
                                  'stdin_text': ''})
        self.assertTrue(answer['ok'])
        self.assertIn('abc123', answer['result']['stdout'])                      # it is only program output
        self.assertEqual(answer['result']['status'], 'ok')
        self.assertNotIn('verdict', answer['result'])

    def test_bad_requests_and_unknown_operations_are_reported(self):
        _, answer = self.ask({'op': 'run_custom', 'token': 't', 'language': 'Python', 'code': ' ', 'stdin_text': ''})
        self.assertEqual((answer['ok'], answer['kind']), (False, 'bad_request'))
        _, answer = self.ask({'op': 'nope', 'token': 't'})
        self.assertEqual((answer['ok'], answer['kind']), (False, 'error'))


class TheApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from db import query
            row = query("SELECT COUNT(*) AS n FROM problems WHERE slug='two-sum'", one=True)
        except Exception as e:
            raise unittest.SkipTest(f'database not available: {e}')
        if not row or not row['n']:
            raise unittest.SkipTest('database is not seeded: run  python seed.py')
        from app import app
        app.testing = True
        cls.client = app.test_client()

    def test_a_public_server_without_a_sandbox_answers_503_and_reads_still_work(self):
        body = {'language': 'Python', 'code': 'print(1)', 'stdin': ''}
        with mock.patch.dict(os.environ, {'STUDYPATH_PUBLIC': '1'}):
            os.environ.pop('STUDYPATH_SANDBOX', None)
            os.environ.pop('STUDYPATH_ALLOW_UNSAFE_LOCAL', None)
            for action in ('run', 'samples', 'submit'):
                r = self.client.post(f'/api/problems/two-sum/{action}', json=body)
                self.assertEqual(r.status_code, 503, action)
                self.assertIn('switched off', r.get_json()['error'])
            self.assertEqual(self.client.get('/api/problems/two-sum/hint/1').status_code, 200)
            self.assertEqual(self.client.get('/problems/two-sum').status_code, 200)


if __name__ == '__main__':
    unittest.main()
