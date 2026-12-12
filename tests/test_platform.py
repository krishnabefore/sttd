import unittest

import platform_defaults
import sync_public


class VercelDefaults(unittest.TestCase):
    def test_nothing_changes_away_from_vercel(self):
        env = {}
        platform_defaults.apply(env)
        self.assertEqual(env, {})

    def test_vercel_gets_safe_defaults(self):
        env = {'VERCEL': '1', 'STUDYPATH_SECRET_KEY': 'k' * 40}
        platform_defaults.apply(env)
        self.assertEqual(env['STUDYPATH_DISABLE_RUN'], '1')
        self.assertEqual(env['STUDYPATH_SECURE_COOKIES'], '1')
        self.assertEqual(env['DB_BACKEND'], 'mysql')
        self.assertEqual(env['STUDYPATH_CLIENT_IP_HEADER'], 'X-Forwarded-For')

    def test_your_own_settings_win(self):
        env = {'VERCEL': '1', 'STUDYPATH_SECRET_KEY': 'k' * 40, 'STUDYPATH_CLIENT_IP_HEADER': 'X-Real-IP'}
        platform_defaults.apply(env)
        self.assertEqual(env['STUDYPATH_CLIENT_IP_HEADER'], 'X-Real-IP')

    def test_refuses_to_start_without_a_secret(self):
        for secret in (None, '', 'short'):
            env = {'VERCEL': '1'}
            if secret is not None:
                env['STUDYPATH_SECRET_KEY'] = secret
            with self.assertRaises(RuntimeError):
                platform_defaults.apply(env)


class PublicStaticFiles(unittest.TestCase):
    def test_public_static_matches_static(self):
        self.assertEqual(sync_public.differences(), [],
                         'static/ changed: run  python sync_public.py  and commit public/')


if __name__ == '__main__':
    unittest.main()
