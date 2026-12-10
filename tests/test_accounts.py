"""Tests for accounts and private roadmaps (accounts.py).

They use the real database, so run `python seed.py` first; if it is not reachable or not seeded the
tests are skipped. Every user and roadmap the tests create is deleted afterwards.
Run:  python -m unittest tests.test_accounts -v"""
import os
import sys
import tempfile
import unittest
import uuid
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import accounts
from db import query

FORM = {'name': 'Tester', 'role': 'College Student', 'level': 'Intermediate', 'goal': 'Technical Interviews',
        'deadline': '30', 'minutes': '60', 'language': 'Python'}
GOOD_PASSWORD = 'correct horse battery'


class PureHelpers(unittest.TestCase):
    def test_clean_username(self):
        self.assertEqual(accounts.clean_username('  Aarav_01 '), 'aarav_01')
        for bad in ('ab', 'a' * 31, 'has space', 'dash-name', 'café', '', None, '../x', "o'brien"):
            self.assertIsNone(accounts.clean_username(bad), repr(bad))

    def test_password_rules(self):
        self.assertIsNone(accounts.password_problem(GOOD_PASSWORD, 'aarav'))
        self.assertIn('at least 8', accounts.password_problem('short1'))
        self.assertIn('at most', accounts.password_problem('x' * 129))
        self.assertIn('too easy', accounts.password_problem('password'))
        self.assertIn('too easy', accounts.password_problem('aaaaaaaa'))
        self.assertIn('too easy', accounts.password_problem('samename1', 'samename1'))

    def test_safe_next_only_allows_paths_on_this_site(self):
        for good in ('/path/3', '/problems/two-sum?path=3', '/account'):
            self.assertEqual(accounts.safe_next(good), good)
        for bad in (None, '', '//evil.example', 'https://evil.example', '/\\evil.example', 'javascript:alert(1)',
                    'path/3', '/ok\r\nSet-Cookie: x=1', '/' + 'a' * 400):
            self.assertIsNone(accounts.safe_next(bad), repr(bad))

    def test_the_secret_key_is_kept_between_restarts(self):
        with tempfile.TemporaryDirectory() as d:
            fake = os.path.join(d, 'secret')
            with mock.patch.object(accounts, 'SECRET_FILE', fake), mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop('STUDYPATH_SECRET_KEY', None)
                first = accounts.persistent_secret()
                self.assertGreaterEqual(len(first), 32)
                self.assertEqual(accounts.persistent_secret(), first)
                with open(fake, 'w') as f:
                    f.write('tooshort')
                self.assertNotEqual(accounts.persistent_secret(), 'tooshort')
            with mock.patch.dict(os.environ, {'STUDYPATH_SECRET_KEY': 'from-env'}):
                self.assertEqual(accounts.persistent_secret(), 'from-env')

    def test_throttle(self):
        accounts.reset_throttle()
        try:
            for _ in range(accounts.MAX_FAILURES - 1):
                accounts.note_failure('1.2.3.4', 'x')
            self.assertFalse(accounts.throttled('1.2.3.4', 'x'))
            accounts.note_failure('1.2.3.4', 'x')
            self.assertTrue(accounts.throttled('1.2.3.4', 'x'))
            self.assertTrue(accounts.throttled('9.9.9.9', 'x'))           # the username is locked from anywhere
            self.assertTrue(accounts.throttled('1.2.3.4', 'other'))       # and the address is locked for any name
            accounts.forget_failures('x')
            self.assertFalse(accounts.throttled('9.9.9.9', 'x'))
        finally:
            accounts.reset_throttle()


class AccountsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            accounts.ensure_tables()
            query('SELECT COUNT(*) AS n FROM users', one=True)
            row = query("SELECT COUNT(*) AS n FROM problems WHERE slug='two-sum'", one=True)
        except Exception as e:
            raise unittest.SkipTest(f'database not available: {e}')
        if not row or not row['n']:
            raise unittest.SkipTest('database is not seeded: run  python seed.py')
        from app import app
        app.testing = True
        cls.app = app
        cls.tag = 't' + uuid.uuid4().hex[:8]
        cls.paths = []

    def setUp(self):
        accounts.reset_throttle()

    @classmethod
    def tearDownClass(cls):
        for pid in cls.paths:
            query('DELETE FROM paths WHERE path_id=%s', (pid,), commit=True)
        query('DELETE FROM users WHERE username LIKE %s', (cls.tag + '%',), commit=True)

    def name(self, suffix):
        return f'{self.tag}_{suffix}'

    def signed_up(self, suffix):
        """A new test client that has just made an account and is logged in."""
        client = self.app.test_client()
        r = client.post('/signup', data={'username': self.name(suffix), 'password': GOOD_PASSWORD,
                                         'confirm': GOOD_PASSWORD})
        self.assertEqual(r.status_code, 302, r.get_data(as_text=True)[:300])
        return client

    def make_roadmap(self, client):
        r = client.post('/start', data=FORM)
        self.assertEqual(r.status_code, 302)
        path_id = int(r.headers['Location'].rstrip('/').split('/')[-1])
        self.paths.append(path_id)
        return path_id

    # ------------------------------------------------------------ the pages

    def test_pages_render(self):
        c = self.app.test_client()
        for url in ('/login', '/signup'):
            r = c.get(url)
            self.assertEqual(r.status_code, 200, url)
        self.assertIn('Log in', c.get('/learn').get_data(as_text=True))

    def test_signup_logs_you_in_and_shows_your_name(self):
        c = self.signed_up('a1')
        r = c.get('/account')
        self.assertEqual(r.status_code, 200)
        self.assertIn(self.name('a1'), r.get_data(as_text=True))
        self.assertIn(self.name('a1'), c.get('/learn').get_data(as_text=True))     # in the navigation too

    def test_password_is_stored_only_as_a_hash(self):
        self.signed_up('hash')
        row = query('SELECT password_hash FROM users WHERE username=%s', (self.name('hash'),), one=True)
        self.assertNotIn(GOOD_PASSWORD, row['password_hash'])
        self.assertTrue(row['password_hash'].startswith('pbkdf2:'))

    def test_signup_validation(self):
        c = self.app.test_client()
        base = {'username': self.name('v'), 'password': GOOD_PASSWORD, 'confirm': GOOD_PASSWORD}
        for change, text in ((dict(username='a b'), 'letters, numbers'), (dict(password='short', confirm='short'), 'at least 8'),
                             (dict(confirm='different one'), 'not the same')):
            r = c.post('/signup', data=dict(base, **change))
            self.assertEqual(r.status_code, 400)
            self.assertIn(text, r.get_data(as_text=True))
        self.assertIsNone(query('SELECT user_id FROM users WHERE username=%s', (self.name('v'),), one=True))

    def test_a_username_can_only_be_taken_once_ignoring_capitals(self):
        self.signed_up('dup')
        r = self.app.test_client().post('/signup', data={'username': self.name('dup').upper(), 'password': GOOD_PASSWORD,
                                                         'confirm': GOOD_PASSWORD})
        self.assertEqual(r.status_code, 400)
        self.assertIn('taken', r.get_data(as_text=True))

    def test_login_logout(self):
        self.signed_up('lg')
        c = self.app.test_client()
        bad = c.post('/login', data={'username': self.name('lg'), 'password': 'wrong password'})
        self.assertEqual(bad.status_code, 400)
        self.assertIn('Wrong username or password', bad.get_data(as_text=True))
        unknown = c.post('/login', data={'username': self.name('nobody'), 'password': 'whatever123'})
        self.assertIn('Wrong username or password', unknown.get_data(as_text=True))    # same message for both
        ok = c.post('/login', data={'username': self.name('lg').upper(), 'password': GOOD_PASSWORD})
        self.assertEqual(ok.status_code, 302)
        self.assertTrue(ok.headers['Location'].endswith('/account'))
        self.assertEqual(c.get('/account').status_code, 200)
        out = c.post('/logout')
        self.assertEqual(out.status_code, 302)
        after = c.get('/account')
        self.assertEqual(after.status_code, 302)
        self.assertIn('/login', after.headers['Location'])

    def test_next_is_followed_only_for_paths_on_this_site(self):
        self.signed_up('nx')
        data = {'username': self.name('nx'), 'password': GOOD_PASSWORD}
        r = self.app.test_client().post('/login', data=dict(data, next='/learn'))
        self.assertTrue(r.headers['Location'].endswith('/learn'))
        r = self.app.test_client().post('/login', data=dict(data, next='https://evil.example/'))
        self.assertTrue(r.headers['Location'].endswith('/account'))

    def test_logging_in_starts_a_fresh_session(self):
        self.signed_up('fx')
        c = self.app.test_client()
        with c.session_transaction() as s:
            s['planted'] = 'attacker-value'
        c.post('/login', data={'username': self.name('fx'), 'password': GOOD_PASSWORD})
        with c.session_transaction() as s:
            self.assertNotIn('planted', s)
            self.assertIn('uid', s)

    def test_too_many_wrong_passwords_locks_the_login_for_a_while(self):
        self.signed_up('th')
        c = self.app.test_client()
        for _ in range(accounts.MAX_FAILURES):
            self.assertEqual(c.post('/login', data={'username': self.name('th'), 'password': 'nope nope nope'}).status_code, 400)
        r = c.post('/login', data={'username': self.name('th'), 'password': GOOD_PASSWORD})
        self.assertEqual(r.status_code, 429)
        self.assertIn('Too many', r.get_data(as_text=True))

    def test_a_post_from_another_website_cannot_log_you_out(self):
        c = self.signed_up('cs')
        r = c.post('/logout', headers={'Origin': 'https://evil.example'})
        self.assertEqual(r.status_code, 403)
        self.assertEqual(c.get('/account').status_code, 200)

    def test_a_deleted_user_is_treated_as_logged_out(self):
        c = self.signed_up('gone')
        query('DELETE FROM users WHERE username=%s', (self.name('gone'),), commit=True)
        r = c.get('/account')
        self.assertEqual(r.status_code, 302)

    # ------------------------------------------------------------ private roadmaps

    def test_a_roadmap_made_while_logged_in_is_private(self):
        owner, other, anon = self.signed_up('o1'), self.signed_up('o2'), self.app.test_client()
        path_id = self.make_roadmap(owner)
        self.assertIsNotNone(query('SELECT user_id FROM path_owners WHERE path_id=%s', (path_id,), one=True))
        for url in (f'/path/{path_id}', f'/path/{path_id}/dashboard'):
            self.assertEqual(owner.get(url).status_code, 200, url)
            self.assertEqual(other.get(url).status_code, 404, url)
            self.assertEqual(anon.get(url).status_code, 404, url)
        self.assertIn(f'/path/{path_id}', owner.get('/account').get_data(as_text=True))
        self.assertNotIn(f'/path/{path_id}', other.get('/account').get_data(as_text=True))

    def test_other_people_cannot_record_attempts_on_a_private_roadmap(self):
        owner, other = self.signed_up('s1'), self.signed_up('s2')
        path_id = self.make_roadmap(owner)
        slug = query('SELECT p.slug FROM path_items i JOIN problems p ON p.problem_id = i.problem_id '
                     'WHERE i.path_id=%s ORDER BY i.curriculum_order', (path_id,))[0]['slug']
        body = {'language': 'Python', 'code': 'print(0)\n', 'path': path_id}
        count = lambda: query('SELECT COUNT(*) AS n FROM submissions WHERE path_id=%s', (path_id,), one=True)['n']
        r = other.post(f'/api/problems/{slug}/submit', json=body)
        self.assertEqual(r.status_code, 200)
        self.assertIsNone(r.get_json().get('roadmap'))
        self.assertEqual(count(), 0)
        r = owner.post(f'/api/problems/{slug}/submit', json=body)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(count(), 1)
        self.assertNotIn('roadmap-banner', other.get(f'/problems/{slug}?path={path_id}').get_data(as_text=True))

    def test_roadmaps_made_while_logged_out_stay_open_by_link(self):
        path_id = self.make_roadmap(self.app.test_client())
        self.assertIsNone(query('SELECT user_id FROM path_owners WHERE path_id=%s', (path_id,), one=True))
        other = self.signed_up('pub')
        for client in (other, self.app.test_client()):
            self.assertEqual(client.get(f'/path/{path_id}').status_code, 200)

    def test_require_login_setting(self):
        legacy = self.make_roadmap(self.app.test_client())
        c = self.signed_up('rq')
        with mock.patch.dict(os.environ, {'STUDYPATH_REQUIRE_LOGIN': '1'}):
            anon = self.app.test_client()
            r = anon.get('/start')
            self.assertEqual(r.status_code, 302)
            self.assertIn('/login', r.headers['Location'])
            self.assertEqual(c.get('/start').status_code, 200)
            self.assertEqual(c.get(f'/path/{legacy}').status_code, 404)           # ownerless roadmaps are closed
            mine = self.make_roadmap(c)
            self.assertEqual(c.get(f'/path/{mine}').status_code, 200)
        self.assertEqual(anon.get('/start').status_code, 200)                    # setting off again

    # ------------------------------------------------------------ terminal tool

    def test_claim_gives_ownerless_roadmaps_to_a_user(self):
        self.signed_up('cl')
        old = self.make_roadmap(self.app.test_client())
        taken = self.make_roadmap(self.signed_up('cl2'))
        results = dict(accounts.claim(self.name('cl'), [old, taken, 99999999]))
        self.assertEqual(results[old], 'now yours')
        self.assertIn('already has an owner', results[taken])
        self.assertEqual(results[99999999], 'no such roadmap')
        owner = query('SELECT u.username FROM path_owners o JOIN users u ON u.user_id = o.user_id WHERE o.path_id=%s',
                      (old,), one=True)
        self.assertEqual(owner['username'], self.name('cl'))
        with self.assertRaises(SystemExit):
            accounts.claim(self.name('nobody'), [old])

    def test_command_line_usage_message(self):
        with mock.patch('builtins.print') as shown:
            self.assertEqual(accounts.main(['accounts.py']), 2)
        self.assertIn('Usage', shown.call_args[0][0])


if __name__ == '__main__':
    unittest.main()
