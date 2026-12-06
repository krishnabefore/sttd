"""Tests for progress tracking (progress.py): saved attempts, solved ticks, re-planning, streaks.

They use the real database, so run `python seed.py` first; if it is not reachable or not seeded the
tests are skipped. Every roadmap the tests create is deleted afterwards.
Run:  python -m unittest tests.test_progress -v"""
import os
import sys
import unittest
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import problems
import progress
import roadmap
from db import query

FORM = {'name': 'Tester', 'role': 'College Student', 'level': 'Intermediate', 'goal': 'Technical Interviews',
        'deadline': '30', 'minutes': '60', 'language': 'Python'}
TWO_SUM_OK = (
    'import sys\n'
    'data = sys.stdin.read().split()\n'
    'n, t = int(data[0]), int(data[1])\n'
    'a = list(map(int, data[2:2 + n]))\n'
    'seen = {}\n'
    'for j, x in enumerate(a):\n'
    '    if t - x in seen:\n'
    '        print(seen[t - x], j)\n'
    '        break\n'
    '    seen[x] = j\n')
WRONG = 'print(0, 0)\n'


class PureHelpers(unittest.TestCase):
    def test_parse_path_id(self):
        self.assertEqual(progress.parse_path_id('12'), 12)
        self.assertEqual(progress.parse_path_id(12), 12)
        for bad in (None, '', 'abc', '-3', '0', 0, -1, True, False, '1.5', '\u0663', '1' * 30, [], {}):
            self.assertIsNone(progress.parse_path_id(bad), repr(bad))


class ProgressTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            row = query("SELECT COUNT(*) AS n FROM problems WHERE slug='two-sum'", one=True)
            query('SELECT COUNT(*) AS n FROM submissions', one=True)
        except Exception as e:
            raise unittest.SkipTest(f'database not available: {e}')
        if not row or not row['n']:
            raise unittest.SkipTest('no problems loaded; run python seed.py first')
        import executor
        if not executor.available_languages().get('Python'):
            raise unittest.SkipTest('Python is not available to the judge')
        from app import app
        app.testing = True
        cls.client = app.test_client()
        cls.created = []
        cls.two_sum = query("SELECT problem_id FROM problems WHERE slug='two-sum'", one=True)['problem_id']

    @classmethod
    def tearDownClass(cls):
        for pid in cls.created:
            for table in ('submissions', 'path_items', 'paths'):
                query(f'DELETE FROM {table} WHERE path_id=%s', (pid,), commit=True)

    def setUp(self):
        problems._hits.clear()

    def make_path(self, **overrides):
        r = self.client.post('/start', data=dict(FORM, **overrides))
        self.assertEqual(r.status_code, 302, r.get_data(as_text=True)[:300])
        pid = int(r.headers['Location'].rstrip('/').split('/')[-1])
        self.created.append(pid)
        return pid

    def submit(self, code, path=None, slug='two-sum'):
        body = {'language': 'Python', 'code': code}
        if path is not None:
            body['path'] = path
        r = self.client.post(f'/api/problems/{slug}/submit', json=body)
        self.assertEqual(r.status_code, 200, r.get_data(as_text=True)[:300])
        return r.get_json()

    def item(self, pid, problem_id=None):
        return query('SELECT * FROM path_items WHERE path_id=%s AND problem_id=%s',
                     (pid, problem_id or self.two_sum), one=True)

    def count_submissions(self, pid):
        return query('SELECT COUNT(*) AS n FROM submissions WHERE path_id=%s', (pid,), one=True)['n']

    # ---- the workspace page

    def test_workspace_shows_the_roadmap_banner_only_for_a_valid_link(self):
        pid = self.make_path(name='Banner')
        html = self.client.get(f'/problems/two-sum?path={pid}').get_data(as_text=True)
        self.assertIn("Banner's roadmap", html)
        self.assertIn('class="roadmap-banner"', html)
        self.assertIn(f'data-path="{pid}"', html)
        self.assertIn('data-language="Python"', html)
        other = query("SELECT slug FROM problems WHERE problem_id NOT IN "
                      "(SELECT problem_id FROM path_items WHERE path_id=%s) LIMIT 1", (pid,), one=True)
        urls = ['/problems/two-sum', '/problems/two-sum?path=abc', '/problems/two-sum?path=99999999',
                '/problems/two-sum?path=-1', '/problems/two-sum?path=']
        if other:
            urls.append(f'/problems/{other["slug"]}?path={pid}')    # a problem that is not on this roadmap
        for url in urls:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            html = r.get_data(as_text=True)
            self.assertNotIn('class="roadmap-banner"', html, url)
            self.assertIn('data-path=""', html, url)

    # ---- saving attempts and marking problems solved

    def test_accepted_marks_the_problem_solved_and_saves_the_attempt(self):
        pid = self.make_path()
        d = self.submit(TWO_SUM_OK, pid)
        self.assertEqual(d['verdict'], 'Accepted')
        self.assertTrue(d['roadmap']['accepted'])
        self.assertFalse(d['roadmap']['already'])
        self.assertEqual(d['roadmap']['url'], f'/path/{pid}')
        self.assertEqual(d['roadmap']['streak'], 1)
        item = self.item(pid)
        self.assertEqual(item['status'], 'solved')
        self.assertEqual(item['solved_at'][:10], date.today().isoformat())
        sub = query('SELECT * FROM submissions WHERE path_id=%s', (pid,), one=True)
        self.assertEqual((sub['verdict'], sub['language'], sub['code']), ('Accepted', 'Python', TWO_SUM_OK))
        self.assertEqual(sub['passed'], sub['total'])
        html = self.client.get(f'/path/{pid}').get_data(as_text=True)
        self.assertIn('task-done', html)
        self.assertIn('1 of ', html)
        self.assertIn('1-day streak', html)

    def test_wrong_answer_is_saved_but_does_not_mark_solved(self):
        pid = self.make_path()
        d = self.submit(WRONG, pid)
        self.assertEqual(d['verdict'], 'Wrong Answer')
        self.assertFalse(d['roadmap']['accepted'])
        self.assertEqual(self.item(pid)['status'], 'pending')
        self.assertEqual(query('SELECT verdict FROM submissions WHERE path_id=%s', (pid,), one=True)['verdict'],
                         'Wrong Answer')

    def test_solving_twice_keeps_one_solved_item_and_two_attempts(self):
        pid = self.make_path()
        self.submit(TWO_SUM_OK, pid)
        first = self.item(pid)['solved_at']
        d = self.submit(TWO_SUM_OK, pid)
        self.assertTrue(d['roadmap']['already'])
        self.assertEqual(self.count_submissions(pid), 2)
        self.assertEqual(self.item(pid)['solved_at'], first)

    def test_a_failed_attempt_after_solving_keeps_it_solved(self):
        pid = self.make_path()
        self.submit(TWO_SUM_OK, pid)
        self.submit(WRONG, pid)
        self.assertEqual(self.item(pid)['status'], 'solved')

    def test_no_roadmap_means_nothing_is_saved(self):
        pid = self.make_path()
        before = query('SELECT COUNT(*) AS n FROM submissions', one=True)['n']
        for path in (None, 'abc', 99999999, -4, 0, True, 'x' * 40):
            d = self.submit(TWO_SUM_OK, path)
            self.assertEqual(d['verdict'], 'Accepted')
            self.assertIsNone(d['roadmap'], path)
        self.assertEqual(query('SELECT COUNT(*) AS n FROM submissions', one=True)['n'], before)
        self.assertEqual(self.item(pid)['status'], 'pending')

    def test_a_problem_that_is_not_on_the_roadmap_is_ignored(self):
        pid = self.make_path()
        other = query('SELECT slug FROM problems WHERE problem_id NOT IN '
                      '(SELECT problem_id FROM path_items WHERE path_id=%s) LIMIT 1', (pid,), one=True)
        if not other:
            self.skipTest('every problem is on the roadmap')
        r = self.client.post(f'/api/problems/{other["slug"]}/submit', json={'language': 'Python', 'code': 'print(1)', 'path': pid})
        self.assertEqual(r.status_code, 200)
        self.assertIsNone(r.get_json()['roadmap'])
        self.assertEqual(self.count_submissions(pid), 0)

    def test_run_and_samples_do_not_save_anything(self):
        pid = self.make_path()
        self.client.post('/api/problems/two-sum/samples', json={'language': 'Python', 'code': TWO_SUM_OK, 'path': pid})
        self.client.post('/api/problems/two-sum/run', json={'language': 'Python', 'code': TWO_SUM_OK, 'stdin': '2 3\n1 2\n', 'path': pid})
        self.assertEqual(self.count_submissions(pid), 0)
        self.assertEqual(self.item(pid)['status'], 'pending')

    def test_compile_errors_are_saved_with_their_verdict(self):
        pid = self.make_path()
        r = self.client.post('/api/problems/two-sum/submit', json={'language': 'Python', 'code': 'def (:\n', 'path': pid})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.count_submissions(pid), 1)
        self.assertNotEqual(query('SELECT verdict FROM submissions WHERE path_id=%s', (pid,), one=True)['verdict'], 'Accepted')

    def test_solving_a_backlog_problem_puts_it_on_today(self):
        pid = self.make_path()
        query('UPDATE path_items SET day_no=NULL WHERE path_id=%s AND problem_id=%s', (pid, self.two_sum), commit=True)
        self.submit(TWO_SUM_OK, pid)
        item = self.item(pid)
        self.assertEqual((item['status'], item['day_no']), ('solved', 1))

    # ---- re-planning

    def test_opening_a_fresh_roadmap_changes_nothing(self):
        pid = self.make_path()
        before = query('SELECT problem_id, day_no FROM path_items WHERE path_id=%s ORDER BY problem_id', (pid,))
        self.client.get(f'/path/{pid}')
        after = query('SELECT problem_id, day_no FROM path_items WHERE path_id=%s ORDER BY problem_id', (pid,))
        self.assertEqual(before, after)

    def test_missed_work_moves_forward_on_a_new_day(self):
        pid = self.make_path(deadline='90')
        start = date.today() - timedelta(days=5)                   # the roadmap is now on day 6
        query('UPDATE paths SET start_date=%s WHERE path_id=%s', (start.isoformat(), pid), commit=True)
        r = self.client.get(f'/path/{pid}')
        self.assertEqual(r.status_code, 200)
        today_no = 6
        rows = query("SELECT day_no, status FROM path_items WHERE path_id=%s", (pid,))
        late = [x for x in rows if x['status'] == 'pending' and x['day_no'] and x['day_no'] < today_no]
        self.assertEqual(late, [], 'unsolved work is still scheduled in the past')
        path = query('SELECT * FROM paths WHERE path_id=%s', (pid,), one=True)
        self.assertEqual(path['last_replan_day'], today_no)
        self.assertIn('missed', path['plan_note'])
        self.assertIn('missed', r.get_data(as_text=True))
        # no day is overfull and no work lands on a review day
        per_day = {}
        for row in query('SELECT i.day_no, p.est_minutes FROM path_items i JOIN problems p ON p.problem_id=i.problem_id '
                         'WHERE i.path_id=%s AND i.day_no IS NOT NULL', (pid,)):
            per_day[row['day_no']] = per_day.get(row['day_no'], 0) + row['est_minutes']
            self.assertFalse(roadmap.is_review_day(row['day_no'], True))
        self.assertTrue(all(v <= 60 for v in per_day.values()), per_day)

    def test_replan_runs_once_per_day(self):
        pid = self.make_path(deadline='90')
        query('UPDATE paths SET start_date=%s WHERE path_id=%s',
              ((date.today() - timedelta(days=3)).isoformat(), pid), commit=True)
        self.client.get(f'/path/{pid}')
        first = query('SELECT problem_id, day_no FROM path_items WHERE path_id=%s ORDER BY problem_id', (pid,))
        note = query('SELECT plan_note FROM paths WHERE path_id=%s', (pid,), one=True)['plan_note']
        self.client.get(f'/path/{pid}')
        self.assertEqual(first, query('SELECT problem_id, day_no FROM path_items WHERE path_id=%s ORDER BY problem_id', (pid,)))
        self.assertEqual(note, query('SELECT plan_note FROM paths WHERE path_id=%s', (pid,), one=True)['plan_note'])

    def test_solving_ahead_of_schedule_does_not_break_the_plan(self):
        pid = self.make_path(deadline='90')
        later = query('SELECT i.problem_id, i.item_id FROM path_items i WHERE i.path_id=%s AND i.day_no >= 8 LIMIT 1', (pid,), one=True)
        if not later:
            self.skipTest('no problem is scheduled after day 7')
        query("UPDATE path_items SET status='solved', solved_at=%s WHERE item_id=%s",
              (date.today().isoformat() + ' 09:00:00', later['item_id']), commit=True)
        self.submit(TWO_SUM_OK, pid)
        rows = query('SELECT day_no, status FROM path_items WHERE path_id=%s', (pid,))
        self.assertEqual(sum(1 for r in rows if r['status'] == 'solved'), 2)
        for r in rows:
            if r['status'] != 'solved' and r['day_no']:
                self.assertGreaterEqual(r['day_no'], 1)
                self.assertLessEqual(r['day_no'], 90)

    # ---- streak

    def test_streak_counts_consecutive_days(self):
        pid = self.make_path()
        ids = [r['item_id'] for r in query('SELECT item_id FROM path_items WHERE path_id=%s ORDER BY item_id LIMIT 3', (pid,))]
        today = date.today()
        for item_id, days_ago in zip(ids, (0, 1, 3)):
            when = (today - timedelta(days=days_ago)).isoformat() + ' 10:00:00'
            query("UPDATE path_items SET status='solved', solved_at=%s WHERE item_id=%s", (when, item_id), commit=True)
        self.assertEqual(progress.streak_for(pid, today), 2)          # today and yesterday, then a gap
        self.assertEqual(progress.streak_for(pid, today + timedelta(days=1)), 3 - 1)
        self.assertEqual(progress.streak_for(pid, today + timedelta(days=5)), 0)


if __name__ == '__main__':
    unittest.main()
