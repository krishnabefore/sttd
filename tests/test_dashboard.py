"""Tests for the roadmap dashboard (dashboard.py).

The calculations are tested without a database. The page tests use the real database, so run
`python seed.py` first; they are skipped if it is not reachable or not seeded, and every roadmap
they create is deleted afterwards.   Run:  python -m unittest tests.test_dashboard -v"""
import os
import sys
import unittest
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import dashboard
import problems
from db import query

TODAY = date(2026, 11, 30)


def item(pid, status='pending', unit='Arrays', difficulty='Easy', solved_at=None, title=None):
    return {'problem_id': pid, 'slug': f'p{pid}', 'title': title or f'Problem {pid}', 'difficulty': difficulty,
            'pattern': 'Pattern', 'unit_name': unit, 'status': status, 'solved_at': solved_at}


def sub(pid, verdict, when='2026-11-30 10:00:00', n=[0]):
    n[0] += 1
    return {'submission_id': n[0], 'problem_id': pid, 'verdict': verdict, 'created_at': when,
            'language': 'Python', 'slug': f'p{pid}', 'title': f'Problem {pid}'}


class Calculations(unittest.TestCase):
    def test_best_streak(self):
        d = date(2026, 11, 1)
        self.assertEqual(dashboard.best_streak([]), 0)
        self.assertEqual(dashboard.best_streak([d]), 1)
        self.assertEqual(dashboard.best_streak([d, d + timedelta(1), d + timedelta(2), d + timedelta(5)]), 3)
        self.assertEqual(dashboard.best_streak([d + timedelta(5), d, d + timedelta(1), d, None]), 2)

    def test_to_day_and_nice_time(self):
        self.assertEqual(dashboard.to_day('2026-11-30 10:15:00'), date(2026, 11, 30))
        self.assertIsNone(dashboard.to_day('nonsense'))
        self.assertIsNone(dashboard.to_day(None))
        self.assertEqual(dashboard.nice_time('2026-11-30 10:15:00'), '30 Nov, 10:15')
        self.assertEqual(dashboard.nice_time('bad'), 'bad')

    def test_an_empty_roadmap_does_not_crash(self):
        d = dashboard.build_dashboard([], [], TODAY)
        self.assertEqual((d['overall']['solved'], d['overall']['total'], d['overall']['percent']), (0, 0, 0))
        self.assertIsNone(d['overall']['accuracy'])
        self.assertEqual((d['weak'], d['stuck'], d['recent'], d['topics']), ([], [], [], []))
        self.assertEqual(len(d['activity']), 14)

    def test_overall_numbers(self):
        items = [item(1, 'solved', solved_at='2026-11-30 09:00:00'), item(2), item(3), item(4)]
        subs = [sub(1, 'Accepted'), sub(2, 'Wrong Answer'), sub(2, 'Accepted'), sub(3, 'Wrong Answer')]
        o = dashboard.build_dashboard(items, subs, TODAY)['overall']
        self.assertEqual((o['solved'], o['total'], o['percent']), (1, 4, 25))
        self.assertEqual((o['attempts'], o['accepted'], o['accuracy']), (4, 2, 50))
        self.assertEqual((o['first_try'], o['tried']), (1, 3))     # only problem 1 was accepted at the first attempt

    def test_difficulty_split_skips_empty_groups(self):
        items = [item(1, 'solved', difficulty='Easy'), item(2, difficulty='Easy'), item(3, difficulty='Hard')]
        names = {x['name']: x for x in dashboard.build_dashboard(items, [], TODAY)['difficulty']}
        self.assertEqual(set(names), {'Easy', 'Hard'})
        self.assertEqual((names['Easy']['solved'], names['Easy']['total'], names['Easy']['percent']), (1, 2, 50))

    def test_a_topic_with_mostly_rejected_attempts_is_weak(self):
        items = [item(1, unit='Graphs'), item(2, unit='Arrays', status='solved', solved_at='2026-11-30 09:00:00')]
        subs = [sub(1, 'Wrong Answer'), sub(1, 'Wrong Answer'), sub(1, 'Time Limit Exceeded'),
                sub(2, 'Accepted')]
        d = dashboard.build_dashboard(items, subs, TODAY)
        self.assertEqual([t['name'] for t in d['weak']], ['Graphs'])
        self.assertIn('3 of 3 attempts were not accepted', d['weak'][0]['reasons'][0])
        self.assertEqual([s['slug'] for s in d['stuck']], ['p1'])

    def test_few_attempts_are_not_judged(self):
        d = dashboard.build_dashboard([item(1)], [sub(1, 'Wrong Answer')], TODAY)
        self.assertEqual(d['weak'], [])            # one failed try is not a pattern

    def test_a_solved_problem_is_not_stuck(self):
        items = [item(1, 'solved', solved_at='2026-11-30 09:00:00')]
        subs = [sub(1, 'Wrong Answer'), sub(1, 'Wrong Answer'), sub(1, 'Accepted')]
        d = dashboard.build_dashboard(items, subs, TODAY)
        self.assertEqual(d['stuck'], [])
        self.assertEqual(d['weak'], [])            # a finished topic is never flagged, even after a few failed tries

    def test_a_finished_topic_is_not_weak_but_an_unfinished_one_with_the_same_history_is(self):
        subs = [sub(1, 'Wrong Answer'), sub(1, 'Wrong Answer'), sub(1, 'Accepted')]
        done = [item(1, 'solved', solved_at='2026-11-30 09:00:00')]
        open_ = [item(1, 'solved', solved_at='2026-11-30 09:00:00'), item(2)]
        self.assertEqual(dashboard.build_dashboard(done, subs, TODAY)['weak'], [])
        self.assertEqual([t['name'] for t in dashboard.build_dashboard(open_, subs, TODAY)['weak']], ['Arrays'])

    def test_stuck_problem_without_a_low_rate_still_flags_the_topic(self):
        items = [item(1, unit='DP'), item(2, 'solved', unit='DP', solved_at='2026-11-30 09:00:00')]
        subs = [sub(1, 'Wrong Answer'), sub(1, 'Wrong Answer'), sub(2, 'Accepted'), sub(2, 'Accepted'),
                sub(2, 'Accepted')]
        d = dashboard.build_dashboard(items, subs, TODAY)
        self.assertEqual([t['name'] for t in d['weak']], ['DP'])
        self.assertTrue(d['weak'][0]['reasons'][0].startswith('stuck on Problem 1'))

    def test_activity_covers_the_last_14_days(self):
        items = [item(1, 'solved', solved_at='2026-11-30 09:00:00'), item(2, 'solved', solved_at='2026-11-30 11:00:00'),
                 item(3, 'solved', solved_at='2026-11-17 09:00:00'), item(4, 'solved', solved_at='2026-11-16 09:00:00')]
        subs = [sub(1, 'Accepted', '2026-11-30 09:00:00'), sub(9, 'Wrong Answer', '2026-11-29 08:00:00')]
        d = dashboard.build_dashboard(items, subs, TODAY)
        act = d['activity']
        self.assertEqual((act[0]['date'], act[-1]['date']), (date(2026, 11, 17), TODAY))
        self.assertEqual((act[-1]['solved'], act[-1]['level']), (2, 2))
        self.assertEqual((act[0]['solved'], act[0]['level']), (1, 1))     # 17 Nov is the first day shown
        self.assertEqual(act[-2]['attempts'], 1)
        self.assertEqual(d['active_days_14'], 3)                           # 17 Nov, 29 Nov, 30 Nov (16 Nov is outside)

    def test_level_is_capped_at_three(self):
        items = [item(i, 'solved', solved_at='2026-11-30 09:00:00') for i in range(1, 7)]
        self.assertEqual(dashboard.build_dashboard(items, [], TODAY)['activity'][-1]['level'], 3)

    def test_recent_attempts_are_newest_first_and_limited(self):
        subs = [sub(1, 'Accepted', f'2026-11-{day:02d} 10:00:00') for day in range(1, 13)]
        recent = dashboard.build_dashboard([item(1)], subs, TODAY)['recent']
        self.assertEqual(len(recent), 8)
        self.assertEqual(recent[0]['created_at'], '2026-11-12 10:00:00')
        self.assertEqual(recent[0]['when'], '12 Nov, 10:00')

    def test_unit_name_falls_back_to_the_pattern(self):
        topics = dashboard.build_dashboard([item(1, unit=None)], [], TODAY)['topics']
        self.assertEqual(topics[0]['name'], 'Pattern')


class DashboardPage(unittest.TestCase):
    FORM = {'name': 'Dash', 'role': 'College Student', 'level': 'Intermediate', 'goal': 'Technical Interviews',
            'deadline': '30', 'minutes': '60', 'language': 'Python'}
    WRONG = 'print(0, 0)\n'

    @classmethod
    def setUpClass(cls):
        try:
            row = query("SELECT COUNT(*) AS n FROM problems WHERE slug='two-sum'", one=True)
            query('SELECT COUNT(*) AS n FROM submissions', one=True)
        except Exception as e:
            raise unittest.SkipTest(f'database not available: {e}')
        if not row or not row['n']:
            raise unittest.SkipTest('no problems loaded; run python seed.py first')
        from app import app
        app.testing = True
        cls.client = app.test_client()
        cls.created = []

    @classmethod
    def tearDownClass(cls):
        for pid in cls.created:
            for table in ('submissions', 'path_items', 'paths'):
                query(f'DELETE FROM {table} WHERE path_id=%s', (pid,), commit=True)

    def setUp(self):
        problems._hits.clear()

    def make(self, **overrides):
        r = self.client.post('/start', data=dict(self.FORM, **overrides))
        self.assertEqual(r.status_code, 302)
        pid = int(r.headers['Location'].rstrip('/').split('/')[-1])
        self.created.append(pid)
        return pid

    def test_a_new_roadmap_has_an_empty_dashboard(self):
        pid = self.make(name='Fresh')
        r = self.client.get(f'/path/{pid}/dashboard')
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        for text in ("Fresh's interview track", "Today's plan", 'Needs attention', 'No weak spots yet',
                     'No attempts yet', 'By topic', 'By difficulty', 'Recent attempts'):
            self.assertIn(text, html)
        self.assertIn(f'href="/path/{pid}"', html)               # link back to the roadmap
        self.assertIn(f'/problems/two-sum?path={pid}', html)     # today's plan links into the workspace

    def test_the_roadmap_links_to_the_dashboard(self):
        pid = self.make()
        self.assertIn(f'href="/path/{pid}/dashboard"', self.client.get(f'/path/{pid}').get_data(as_text=True))

    def test_attempts_and_solves_show_up(self):
        pid = self.make()
        slug = 'two-sum'
        for _ in range(3):
            self.client.post(f'/api/problems/{slug}/submit', json={'language': 'Python', 'code': self.WRONG, 'path': pid})
        html = self.client.get(f'/path/{pid}/dashboard').get_data(as_text=True)
        self.assertIn('Wrong Answer', html)
        self.assertNotIn('No attempts yet', html)
        self.assertIn('0 of 3 submissions', html)
        self.assertIn('stuck on Two Sum (3 failed tries)', html)
        self.assertIn('Try Two Sum again', html)
        self.assertNotIn('No weak spots yet', html)

    def test_unknown_dashboard_is_404(self):
        self.assertEqual(self.client.get('/path/99999999/dashboard').status_code, 404)
        self.assertEqual(self.client.get('/path/abc/dashboard').status_code, 404)

    def test_the_name_is_escaped(self):
        pid = self.make(name='<img src=x onerror=alert(1)>')
        html = self.client.get(f'/path/{pid}/dashboard').get_data(as_text=True)
        self.assertNotIn('<img src=x', html)
        self.assertIn('&lt;img', html)


if __name__ == '__main__':
    unittest.main()
