"""Tests for changing a password, deleting an account and the terminal reset (accounts.py).

They use the real database, so run `python seed.py` first; if it is not reachable or not seeded the
tests are skipped. Every user and roadmap the tests create is deleted afterwards.
Run:  python -m unittest tests.test_account_manage -v"""
import os
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import accounts
from db import query

FORM = {'name': 'Tester', 'role': 'College Student', 'level': 'Intermediate', 'goal': 'Technical Interviews',
        'deadline': '30', 'minutes': '60', 'language': 'Python'}
OLD = 'correct horse battery'
NEW = 'purple tractor sunrise'


class AccountManagement(unittest.TestCase):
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
        cls.tag = 'm' + uuid.uuid4().hex[:8]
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

    def signed_up(self, suffix, password=OLD):
        client = self.app.test_client()
        r = client.post('/signup', data={'username': self.name(suffix), 'password': password, 'confirm': password})
        self.assertEqual(r.status_code, 302, r.get_data(as_text=True)[:300])
        return client

    def logged_in(self, suffix, password):
        client = self.app.test_client()
        r = client.post('/login', data={'username': self.name(suffix), 'password': password})
        return client, r

    def make_roadmap(self, client):
        r = client.post('/start', data=FORM)
        self.assertEqual(r.status_code, 302)
        path_id = int(r.headers['Location'].rstrip('/').split('/')[-1])
        self.paths.append(path_id)
        return path_id

    def change(self, client, current=OLD, new=NEW, confirm=None):
        return client.post('/account/password', data={'current': current, 'password': new,
                                                      'confirm': new if confirm is None else confirm})

    # ------------------------------------------------------------ the page

    def test_account_page_has_both_forms(self):
        c = self.signed_up('page')
        html = c.get('/account').get_data(as_text=True)
        self.assertIn('/account/password', html)
        self.assertIn('/account/delete', html)
        self.assertIn('Delete my account', html)

    # ------------------------------------------------------------ changing the password

    def test_changing_the_password(self):
        c = self.signed_up('chg')
        r = self.change(c)
        self.assertEqual(r.status_code, 200)
        self.assertIn('password was changed', r.get_data(as_text=True))
        self.assertEqual(c.get('/account').status_code, 200)                       # still logged in here
        self.assertEqual(self.logged_in('chg', OLD)[1].status_code, 400)           # the old one no longer works
        self.assertEqual(self.logged_in('chg', NEW)[1].status_code, 302)
        row = query('SELECT password_hash FROM users WHERE username=%s', (self.name('chg'),), one=True)
        self.assertNotIn(NEW, row['password_hash'])
        self.assertTrue(row['password_hash'].startswith('pbkdf2:'))

    def test_a_new_password_ends_the_other_logins(self):
        phone = self.signed_up('dev')
        laptop, _ = self.logged_in('dev', OLD)
        self.assertEqual(laptop.get('/account').status_code, 200)
        self.change(phone)
        r = laptop.get('/account')
        self.assertEqual(r.status_code, 302)
        self.assertIn('/login', r.headers['Location'])
        self.assertEqual(phone.get('/account').status_code, 200)

    def test_an_old_login_cannot_open_a_private_roadmap_after_a_change(self):
        phone = self.signed_up('priv')
        path_id = self.make_roadmap(phone)
        laptop, _ = self.logged_in('priv', OLD)
        self.assertEqual(laptop.get(f'/path/{path_id}').status_code, 200)
        self.change(phone)
        self.assertEqual(laptop.get(f'/path/{path_id}').status_code, 404)
        self.assertEqual(phone.get(f'/path/{path_id}').status_code, 200)

    def test_wrong_current_password_changes_nothing(self):
        c = self.signed_up('wrong')
        r = self.change(c, current='not the password')
        self.assertEqual(r.status_code, 400)
        self.assertIn('not your current password', r.get_data(as_text=True))
        self.assertEqual(self.logged_in('wrong', OLD)[1].status_code, 302)

    def test_weak_mismatched_or_unchanged_passwords_are_refused(self):
        c = self.signed_up('weak')
        for new, confirm, words in (('short', None, 'at least 8'), ('password', None, 'too easy'),
                                    (NEW, 'something else entirely', 'not the same'), (OLD, None, 'different')):
            r = self.change(c, new=new, confirm=confirm)
            self.assertEqual(r.status_code, 400, new)
            self.assertIn(words, r.get_data(as_text=True))
        self.assertEqual(self.logged_in('weak', OLD)[1].status_code, 302)

    def test_guessing_the_current_password_is_throttled(self):
        c = self.signed_up('thr')
        for _ in range(accounts.MAX_FAILURES):
            self.assertEqual(self.change(c, current='guess').status_code, 400)
        r = self.change(c, current=OLD)
        self.assertEqual(r.status_code, 429)
        self.assertEqual(self.logged_in('thr', OLD)[1].status_code, 429)

    def test_you_must_be_logged_in(self):
        anon = self.app.test_client()
        for url in ('/account/password', '/account/delete'):
            r = anon.post(url, data={'current': OLD})
            self.assertEqual(r.status_code, 302, url)
            self.assertIn('/login', r.headers['Location'])

    def test_a_login_from_before_this_feature_is_treated_as_logged_out(self):
        c = self.signed_up('old')
        with c.session_transaction() as s:
            s.pop('pw', None)
        self.assertEqual(c.get('/account').status_code, 302)

    def test_posts_from_another_website_are_refused(self):
        c = self.signed_up('xs')
        for url in ('/account/password', '/account/delete'):
            r = c.post(url, data={'current': OLD, 'password': NEW, 'confirm': NEW, 'sure': 'yes'},
                       headers={'Origin': 'https://evil.example'})
            self.assertEqual(r.status_code, 403, url)
        self.assertEqual(self.logged_in('xs', OLD)[1].status_code, 302)

    # ------------------------------------------------------------ deleting the account

    def test_deleting_removes_the_account_and_its_roadmaps_only(self):
        mine = self.signed_up('del')
        other = self.signed_up('keep')
        my_path = self.make_roadmap(mine)
        other_path = self.make_roadmap(other)
        open_path = self.make_roadmap(self.app.test_client())                       # made while logged out
        items = query('SELECT COUNT(*) AS n FROM path_items WHERE path_id=%s', (my_path,), one=True)['n']
        self.assertGreater(items, 0)
        r = mine.post('/account/delete', data={'current': OLD, 'sure': 'yes'})
        self.assertEqual(r.status_code, 302)
        self.assertIsNone(query('SELECT user_id FROM users WHERE username=%s', (self.name('del'),), one=True))
        self.assertIsNone(query('SELECT path_id FROM paths WHERE path_id=%s', (my_path,), one=True))
        self.assertEqual(query('SELECT COUNT(*) AS n FROM path_items WHERE path_id=%s', (my_path,), one=True)['n'], 0)
        self.assertEqual(query('SELECT COUNT(*) AS n FROM path_owners WHERE path_id=%s', (my_path,), one=True)['n'], 0)
        self.assertEqual(mine.get('/account').status_code, 302)                     # logged out now
        self.assertEqual(self.logged_in('del', OLD)[1].status_code, 400)
        self.assertEqual(other.get(f'/path/{other_path}').status_code, 200)          # other people are untouched
        self.assertEqual(self.app.test_client().get(f'/path/{open_path}').status_code, 200)

    def test_deleting_needs_the_password_and_the_tick(self):
        c = self.signed_up('guard')
        r = c.post('/account/delete', data={'current': 'wrong', 'sure': 'yes'})
        self.assertEqual(r.status_code, 400)
        r = c.post('/account/delete', data={'current': OLD})
        self.assertEqual(r.status_code, 400)
        self.assertIn('Tick the box', r.get_data(as_text=True))
        self.assertIsNotNone(query('SELECT user_id FROM users WHERE username=%s', (self.name('guard'),), one=True))
        self.assertEqual(c.get('/account').status_code, 200)

    def test_the_username_can_be_used_again_after_deleting(self):
        c = self.signed_up('again')
        c.post('/account/delete', data={'current': OLD, 'sure': 'yes'})
        self.signed_up('again', password=NEW)

    # ------------------------------------------------------------ terminal reset

    def test_passwd_command_resets_a_password_and_ends_logins(self):
        c = self.signed_up('cli')
        with mock.patch('getpass.getpass', side_effect=[NEW, NEW]):
            self.assertEqual(accounts.passwd_command(self.name('cli')), 0)
        self.assertEqual(c.get('/account').status_code, 302)
        self.assertEqual(self.logged_in('cli', OLD)[1].status_code, 400)
        self.assertEqual(self.logged_in('cli', NEW)[1].status_code, 302)

    def test_passwd_command_checks_the_input(self):
        self.signed_up('cli2')
        with mock.patch('getpass.getpass', side_effect=['short']):
            self.assertEqual(accounts.passwd_command(self.name('cli2')), 1)
        with mock.patch('getpass.getpass', side_effect=[NEW, 'different']):
            self.assertEqual(accounts.passwd_command(self.name('cli2')), 1)
        with mock.patch('getpass.getpass', side_effect=[NEW, NEW]):
            self.assertEqual(accounts.passwd_command(self.name('nobody')), 1)
        self.assertEqual(self.logged_in('cli2', OLD)[1].status_code, 302)

    def test_main_routes_the_passwd_command(self):
        with mock.patch.object(accounts, 'passwd_command', return_value=0) as called:
            self.assertEqual(accounts.main(['accounts.py', 'passwd', 'someone']), 0)
        called.assert_called_once_with('someone')


if __name__ == '__main__':
    unittest.main()
