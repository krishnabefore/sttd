"""Tests for the onboarding wizard and the roadmap page (planner.py).

They use the real database, so run `python seed.py` first. If the database cannot be reached or
has no problems, the tests are skipped. Every roadmap the tests create is deleted afterwards.
Run:  python -m unittest tests.test_planner -v"""
import os
import sys
import unittest
from collections import defaultdict
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import planner
import roadmap
from curriculum import DAILY_MINUTES, GOALS, LANGUAGES, LEVELS, ROLES, TIMELINES
from db import query

GOOD = {'name': 'Asha', 'role': ROLES[1], 'level': 'Intermediate', 'goal': 'Technical Interviews',
        'deadline': '30', 'minutes': '60', 'language': 'Python'}


class PureHelpers(unittest.TestCase):
    """No database needed."""

    def test_parse_whole_number(self):
        self.assertEqual(planner.parse_whole_number('45', 7, 365), 45)
        self.assertEqual(planner.parse_whole_number(' 7 ', 7, 365), 7)
        for bad in ('6', '366', '', None, '12abc', '-5', '4.5', '1e2', '²', '٣٠'):
            self.assertIsNone(planner.parse_whole_number(bad, 7, 365), repr(bad))

    def test_read_answers_accepts_a_complete_form(self):
        answers, error = planner.read_answers(GOOD)
        self.assertIsNone(error)
        self.assertEqual((answers['track'], answers['deadline_days'], answers['minutes_per_day']),
                         ('interview', 30, 60))

    def test_read_answers_custom_numbers(self):
        form = dict(GOOD, deadline='custom', deadline_custom='45', minutes='custom', minutes_custom='75')
        answers, error = planner.read_answers(form)
        self.assertIsNone(error)
        self.assertEqual((answers['deadline_days'], answers['minutes_per_day']), (45, 75))

    def test_read_answers_rejects_bad_input(self):
        bad_forms = [
            dict(GOOD, role='Astronaut'), dict(GOOD, level='Expert'), dict(GOOD, goal='Fame'),
            dict(GOOD, deadline='31'), dict(GOOD, deadline='custom', deadline_custom='3'),
            dict(GOOD, deadline='custom', deadline_custom='400'), dict(GOOD, deadline='custom'),
            dict(GOOD, minutes='custom', minutes_custom='5'), dict(GOOD, minutes='45'),
            dict(GOOD, language='Cobol'), {},
        ]
        for form in bad_forms:
            answers, error = planner.read_answers(form)
            self.assertIsNone(answers, form)
            self.assertTrue(error, form)

    def test_name_is_cleaned(self):
        self.assertEqual(planner.read_answers(dict(GOOD, name='  Asha   Rao  '))[0]['name'], 'Asha Rao')
        self.assertEqual(planner.read_answers(dict(GOOD, name='   '))[0]['name'], 'Learner')
        self.assertEqual(len(planner.read_answers(dict(GOOD, name='x' * 500))[0]['name']), 100)

    def test_duration_filter(self):
        self.assertEqual(planner.duration(45), '45 min')
        self.assertEqual(planner.duration(60), '1 h')
        self.assertEqual(planner.duration(90), '1 h 30 min')
        self.assertEqual(planner.duration(0), '0 min')

    def test_describe_mentions_backlog_and_level(self):
        note = planner.describe({'skipped_for_level': 1, 'backlog': [1, 2]}, {'deadline_days': 30, 'minutes_per_day': 30})
        self.assertIn('1 problem that', note)
        self.assertIn('2 problems did not fit in 30 days at 30 minutes', note)
        self.assertEqual(planner.describe({'skipped_for_level': 0, 'backlog': []}, {}), '')


class PlannerPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            row = query('SELECT COUNT(*) AS n FROM problem_tracks', one=True)
            query('SELECT COUNT(*) AS n FROM paths', one=True)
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
        for path_id in cls.created:
            query('DELETE FROM path_items WHERE path_id=%s', (path_id,), commit=True)
            query('DELETE FROM paths WHERE path_id=%s', (path_id,), commit=True)

    def make(self, **overrides):
        """Submit the wizard and return (path_id, response)."""
        r = self.client.post('/start', data=dict(GOOD, **overrides))
        if r.status_code == 302:
            path_id = int(r.headers['Location'].rstrip('/').split('/')[-1])
            self.created.append(path_id)
            return path_id, r
        return None, r

    def count_paths(self):
        return query('SELECT COUNT(*) AS n FROM paths', one=True)['n']

    # ---- the wizard page

    def test_wizard_lists_every_option(self):
        r = self.client.get('/start')
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        for text in ROLES + LEVELS + list(GOALS) + LANGUAGES + [label for _, label in TIMELINES]:
            self.assertIn(text, html)
        for mins, _ in DAILY_MINUTES:
            self.assertIn(f'value="{mins}"', html)
        self.assertIn('STEP 5 OF 5', html)

    def test_roadmap_link_is_in_the_header_of_every_page(self):
        for path in ('/', '/learn', '/problems', '/start'):
            self.assertIn('href="/start"', self.client.get(path).get_data(as_text=True), path)

    # ---- creating a roadmap

    def test_valid_submission_redirects_to_the_roadmap(self):
        path_id, r = self.make()
        self.assertIsNotNone(path_id, r.get_data(as_text=True)[:300])
        self.assertEqual(self.client.get(f'/path/{path_id}').status_code, 200)

    def test_saved_roadmap_matches_the_answers(self):
        path_id, _ = self.make(name='Ravi', deadline='custom', deadline_custom='45',
                               minutes='custom', minutes_custom='75', language='Java',
                               goal='Academic / Exams', level='Absolute Beginner')
        row = query('SELECT * FROM paths WHERE path_id=%s', (path_id,), one=True)
        self.assertEqual((row['name'], row['track'], row['language'], row['deadline_days'], row['minutes_per_day'],
                          row['level']), ('Ravi', 'exam', 'Java', 45, 75, 'Absolute Beginner'))
        self.assertEqual(row['start_date'], date.today().isoformat())

    def test_schedule_respects_days_minutes_and_review_days(self):
        path_id, _ = self.make(deadline='30', minutes='60')
        items = query('SELECT i.day_no, i.problem_id, p.est_minutes FROM path_items i '
                      'JOIN problems p ON p.problem_id = i.problem_id WHERE i.path_id=%s', (path_id,))
        self.assertTrue(items)
        self.assertEqual(len({i['problem_id'] for i in items}), len(items), 'a problem appears twice')
        per_day = defaultdict(int)
        for i in items:
            if i['day_no'] is not None:
                self.assertTrue(1 <= i['day_no'] <= 30)
                self.assertFalse(roadmap.is_review_day(i['day_no'], True), 'work scheduled on a review day')
                per_day[i['day_no']] += i['est_minutes']
        self.assertTrue(per_day)
        self.assertTrue(all(total <= 60 for total in per_day.values()), dict(per_day))

    def test_items_belong_to_the_chosen_track(self):
        path_id, _ = self.make(goal='Personal Interest')
        wrong = query('SELECT COUNT(*) AS n FROM path_items i WHERE i.path_id=%s AND i.problem_id NOT IN '
                      "(SELECT problem_id FROM problem_tracks WHERE track='interest')", (path_id,), one=True)
        self.assertEqual(wrong['n'], 0)

    def test_short_plan_has_no_review_days_and_long_plan_does(self):
        short_id, _ = self.make(deadline='custom', deadline_custom='10')
        self.assertNotIn('review day every 7th day', self.client.get(f'/path/{short_id}').get_data(as_text=True))
        long_id, _ = self.make(deadline='90')
        self.assertIn('review day every 7th day', self.client.get(f'/path/{long_id}').get_data(as_text=True))

    def test_every_scheduled_problem_is_on_the_page_with_a_link(self):
        path_id, _ = self.make()
        html = self.client.get(f'/path/{path_id}').get_data(as_text=True)
        items = query('SELECT p.slug, p.title FROM path_items i JOIN problems p ON p.problem_id = i.problem_id '
                      'WHERE i.path_id=%s', (path_id,))
        for it in items:
            self.assertIn(f'/problems/{it["slug"]}?path={path_id}', html)
        self.assertIn('Day 1', html)
        self.assertIn('Week 1', html)
        self.assertIn('Today', html)

    def test_backlog_shown_exactly_when_something_did_not_fit(self):
        path_id, _ = self.make(deadline='custom', deadline_custom='7', minutes='custom', minutes_custom='15')
        parked = query('SELECT COUNT(*) AS n FROM path_items WHERE path_id=%s AND day_no IS NULL',
                       (path_id,), one=True)['n']
        html = self.client.get(f'/path/{path_id}').get_data(as_text=True)
        self.assertEqual('Backlog' in html, parked > 0)
        if parked:
            self.assertIn('parked in your backlog', html)

    def test_page_shows_progress_and_summary(self):
        path_id, _ = self.make(name='Meera')
        html = self.client.get(f'/path/{path_id}').get_data(as_text=True)
        self.assertIn("Meera's interview track", html)
        self.assertIn('0 of ', html)
        self.assertIn('Python', html)
        self.assertIn('Bookmark this page', html)

    def test_solved_items_show_as_done(self):
        path_id, _ = self.make()
        item = query('SELECT item_id FROM path_items WHERE path_id=%s AND day_no IS NOT NULL LIMIT 1',
                     (path_id,), one=True)
        query("UPDATE path_items SET status='solved' WHERE item_id=%s", (item['item_id'],), commit=True)
        html = self.client.get(f'/path/{path_id}').get_data(as_text=True)
        self.assertIn('task-done', html)
        self.assertIn('1 of ', html)

    # ---- bad input

    def test_bad_input_shows_the_wizard_again_and_saves_nothing(self):
        before = self.count_paths()
        for bad in (dict(role='Astronaut'), dict(deadline='custom', deadline_custom='3'),
                    dict(minutes='custom', minutes_custom='abc'), dict(language='Cobol'), dict(goal='')):
            r = self.client.post('/start', data=dict(GOOD, **bad))
            self.assertEqual(r.status_code, 400, bad)
            self.assertIn('class="notice"', r.get_data(as_text=True), bad)
        self.assertEqual(self.count_paths(), before)

    def test_wizard_keeps_the_answers_after_an_error(self):
        r = self.client.post('/start', data=dict(GOOD, name='Kabir', language='Cobol'))
        html = r.get_data(as_text=True)
        self.assertIn('value="Kabir"', html)
        self.assertRegex(html, r'value="Technical Interviews"\s+checked')

    def test_name_is_escaped(self):
        path_id, _ = self.make(name='<script>alert(1)</script>')
        html = self.client.get(f'/path/{path_id}').get_data(as_text=True)
        self.assertNotIn('<script>alert(1)</script>', html)
        self.assertIn('&lt;script&gt;', html)

    def test_unknown_roadmap_is_404(self):
        self.assertEqual(self.client.get('/path/99999999').status_code, 404)
        self.assertEqual(self.client.get('/path/abc').status_code, 404)

    def test_get_and_post_methods(self):
        self.assertEqual(self.client.put('/start').status_code, 405)
        self.assertEqual(self.client.post('/path/1').status_code, 405)


if __name__ == '__main__':
    unittest.main()