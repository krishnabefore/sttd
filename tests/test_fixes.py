"""Tests for the review fixes: the visitor address behind a proxy, debug mode, version limits, the new Hard problems,
the extra tests for thin problems, and the unused article files.
Run:  python -m unittest tests.test_fixes -v"""
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import accounts
import hardening
import problems_more_tests
import problems_seed
from app import app


def read(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return f.read()


class VisitorAddress(unittest.TestCase):
    def ip(self, headers=None, setting=None):
        env = {'STUDYPATH_CLIENT_IP_HEADER': setting} if setting is not None else {}
        with mock.patch.dict(os.environ, env):
            if setting is None:
                os.environ.pop('STUDYPATH_CLIENT_IP_HEADER', None)
            with app.test_request_context('/', headers=headers or {}, environ_base={'REMOTE_ADDR': '10.0.0.1'}):
                return hardening.client_ip()

    def test_default_is_the_connection_address(self):
        self.assertEqual(self.ip({'X-Real-IP': '1.2.3.4'}), '10.0.0.1')

    def test_a_trusted_header_gives_the_real_visitor(self):
        self.assertEqual(self.ip({'X-Real-IP': ' 1.2.3.4 '}, 'X-Real-IP'), '1.2.3.4')

    def test_missing_or_empty_header_falls_back(self):
        self.assertEqual(self.ip({}, 'X-Real-IP'), '10.0.0.1')
        self.assertEqual(self.ip({'X-Real-IP': '  '}, 'X-Real-IP'), '10.0.0.1')

    def test_forwarded_for_uses_the_entry_the_proxy_added_last(self):
        self.assertEqual(self.ip({'X-Forwarded-For': '6.6.6.6, 7.7.7.7, 9.9.9.9'}, 'X-Forwarded-For'), '9.9.9.9')

    def test_a_huge_header_value_is_cut(self):
        self.assertLessEqual(len(self.ip({'X-Real-IP': 'x' * 500}, 'X-Real-IP')), 64)

    def test_the_public_entry_point_trusts_the_hosts_header(self):
        self.assertIn("'STUDYPATH_CLIENT_IP_HEADER': 'X-Real-IP'", read('deploy_wsgi.py'))

    def test_failed_logins_from_one_visitor_do_not_lock_out_another(self):
        accounts._failures.clear()
        client = app.test_client()
        try:
            with mock.patch.dict(os.environ, {'STUDYPATH_CLIENT_IP_HEADER': 'X-Real-IP'}):
                for _ in range(accounts.MAX_FAILURES):
                    client.post('/login', data={'username': 'nobody_one', 'password': 'wrong-password'},
                                headers={'X-Real-IP': '5.5.5.5'}, environ_overrides={'REMOTE_ADDR': '10.0.0.1'})
                blocked = client.post('/login', data={'username': 'nobody_two', 'password': 'x'},
                                      headers={'X-Real-IP': '5.5.5.5'}, environ_overrides={'REMOTE_ADDR': '10.0.0.1'})
                other = client.post('/login', data={'username': 'nobody_three', 'password': 'x'},
                                    headers={'X-Real-IP': '8.8.4.4'}, environ_overrides={'REMOTE_ADDR': '10.0.0.1'})
            self.assertEqual(blocked.status_code, 429)
            self.assertNotEqual(other.status_code, 429)
        finally:
            accounts._failures.clear()


class DebugAndRequirements(unittest.TestCase):
    def test_debug_follows_the_setting(self):
        text = read('app.py')
        self.assertIn('debug=hardening.debug_enabled()', text)
        self.assertNotIn('debug=True', text)

    def test_start_bat_turns_debug_on_for_your_own_computer(self):
        self.assertIn('STUDYPATH_DEBUG=1', read('start.bat'))

    def test_requirements_have_version_limits(self):
        lines = [x.strip() for x in read('requirements.txt').splitlines() if x.strip()]
        self.assertTrue(lines)
        for line in lines:
            self.assertIn('<', line, line)
            self.assertIn('>=', line, line)

    def test_junk_is_ignored_by_git(self):
        lines = [x.strip() for x in read('.gitignore').splitlines()]
        for needed in ('backup_before_progress/', 'older.txt', 'README.old', 'try_roadmap.py'):
            self.assertIn(needed, lines)


class ProblemBank(unittest.TestCase):
    def test_there_are_several_hard_problems(self):
        hard = [p['slug'] for p in problems_seed.PROBLEMS if p['difficulty'] == 'Hard']
        self.assertGreaterEqual(len(hard), 7, hard)
        for slug in ('edit-distance', 'trapping-rain-water', 'largest-rectangle-histogram',
                     'minimum-window-substring', 'queens-with-blocked-squares', 'dijkstra-shortest-paths'):
            self.assertIn(slug, hard)

    def test_thin_problems_now_have_at_least_eight_tests(self):
        by_slug = {p['slug']: p for p in problems_seed.PROBLEMS}
        for slug in problems_more_tests.EXTRA:
            p = by_slug[slug]
            with self.subTest(problem=slug):
                self.assertGreaterEqual(len(p['public_tests']) + len(p['hidden_tests']), 8)

    def test_applying_the_extra_tests_twice_adds_nothing(self):
        copy = [dict(p, public_tests=list(p['public_tests']), hidden_tests=list(p['hidden_tests']))
                for p in problems_seed.PROBLEMS]
        self.assertEqual(problems_more_tests.apply(copy), 0)


class ContentFolder(unittest.TestCase):
    def test_topics_still_load_and_the_folder_is_explained(self):
        from content.curriculum_data import TOPICS
        self.assertEqual(len(TOPICS), 19)
        self.assertTrue(os.path.exists(os.path.join(ROOT, 'content', 'README.md')))


if __name__ == '__main__':
    unittest.main()
