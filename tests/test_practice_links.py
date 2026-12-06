"""Tests for practice_links.py: the old course dashboard opens StudyPath problems where they exist.

The matching rules are tested without a database. The page tests use the real database, so run
`python seed.py` first; they are skipped if it is not reachable or not seeded.
Run:  python -m unittest tests.test_practice_links -v"""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import practice_links
from db import query


class Matching(unittest.TestCase):
    def attach_with(self, questions, existing):
        rows = lambda sql, params=(): [{'slug': s} for s in existing if s in params]
        with mock.patch.object(practice_links, 'query', rows):
            return practice_links.attach(questions)

    def test_a_known_title_is_matched(self):
        q = self.attach_with([{'title': 'Two Sum', 'url': 'https://leetcode.com/problems/two-sum/'}], {'two-sum'})
        self.assertEqual(q[0]['slug'], 'two-sum')

    def test_the_first_existing_slug_wins(self):
        q = self.attach_with([{'title': 'Best Time to Buy and Sell Stock', 'url': None}],
                             {'best-time-to-buy-and-sell-stock', 'best-time-stock'})
        self.assertEqual(q[0]['slug'], 'best-time-stock')

    def test_the_leetcode_address_is_a_fallback(self):
        q = self.attach_with([{'title': 'Some New Question', 'url': 'https://leetcode.com/problems/some-new-question/'}],
                             {'some-new-question'})
        self.assertEqual(q[0]['slug'], 'some-new-question')

    def test_no_problem_means_no_slug_and_the_old_link_stays(self):
        q = self.attach_with([{'title': 'Invert Binary Tree', 'url': 'https://leetcode.com/problems/invert-binary-tree/'}], set())
        self.assertIsNone(q[0]['slug'])

    def test_tasks_without_an_address_are_left_alone(self):
        q = self.attach_with([{'title': 'Build a responsive navbar with flexbox', 'url': None}], {'two-sum'})
        self.assertIsNone(q[0]['slug'])

    def test_an_empty_list_makes_no_query(self):
        with mock.patch.object(practice_links, 'query', side_effect=AssertionError('no query expected')):
            self.assertEqual(practice_links.attach([]), [])

    def test_every_listed_slug_looks_like_a_slug(self):
        for title, slugs in practice_links.QUESTION_SLUGS.items():
            for s in slugs:
                self.assertRegex(s, r'^[a-z0-9]+(-[a-z0-9]+)*$', title)


class DashboardLinks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.subject = query("SELECT s.name FROM subjects s JOIN topics t ON t.subject_id = s.subject_id "
                                "JOIN questions q ON q.topic_id = t.topic_id WHERE q.url LIKE %s LIMIT 1",
                                ('%leetcode.com/problems/%',), one=True)
            cls.have = {r['slug'] for r in query('SELECT slug FROM problems')}
        except Exception as e:
            raise unittest.SkipTest(f'database not available: {e}')
        if not cls.subject or 'two-sum' not in cls.have:
            raise unittest.SkipTest('database is not seeded; run python seed.py first')
        from app import app
        app.testing = True
        cls.client = app.test_client()
        r = cls.client.post('/build-plan', data={'name': 'Links', 'education': 'College', 'subject': cls.subject['name'],
                                                 'level': 'Beginner', 'budget': 'No preference', 'goal': 'Interviews',
                                                 'time': '5 hours'})
        assert r.status_code == 302, r.status_code
        cls.plan_id = int(r.headers['Location'].rstrip('/').split('/')[-1])

    @classmethod
    def tearDownClass(cls):
        row = query('SELECT learner_id FROM study_plans WHERE plan_id=%s', (cls.plan_id,), one=True)
        query('DELETE FROM plan_items WHERE plan_id=%s', (cls.plan_id,), commit=True)
        query('DELETE FROM topic_progress WHERE plan_id=%s', (cls.plan_id,), commit=True)
        query('DELETE FROM study_plans WHERE plan_id=%s', (cls.plan_id,), commit=True)
        if row:
            query('DELETE FROM learners WHERE learner_id=%s', (row['learner_id'],), commit=True)

    def test_each_leetcode_question_opens_our_problem_when_we_have_one(self):
        html = self.client.get(f'/plan/{self.plan_id}').get_data(as_text=True)
        questions = query("SELECT q.title, q.url FROM questions q JOIN topics t ON t.topic_id = q.topic_id "
                          "JOIN subjects s ON s.subject_id = t.subject_id WHERE s.name=%s AND q.url IS NOT NULL",
                          (self.subject['name'],))
        self.assertTrue(questions)
        for q in questions:
            slug = next((s for s in practice_links.candidates(q) if s in self.have), None)
            if slug:
                self.assertIn(f'href="/problems/{slug}"', html, q['title'])
                self.assertNotIn(f'href="{q["url"]}"', html, q['title'])
            else:
                self.assertIn(f'href="{q["url"]}"', html, q['title'])      # no problem yet: old link stays

    def test_two_sum_is_always_ours(self):
        html = self.client.get(f'/plan/{self.plan_id}').get_data(as_text=True)
        self.assertIn('href="/problems/two-sum"', html)
        self.assertNotIn('leetcode.com/problems/two-sum', html)


if __name__ == '__main__':
    unittest.main()
