"""Tests for problems_hints.py: the hint texts, applying them to the problem list, and the database update.

Run:  python -m unittest tests.test_hints -v"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import problems_hints
import problems_seed


class HintTexts(unittest.TestCase):
    def test_every_slug_has_exactly_three_distinct_hints(self):
        for slug, hints in problems_hints.HINTS.items():
            with self.subTest(problem=slug):
                self.assertEqual(len(hints), 3)
                self.assertEqual(len(set(hints)), 3)
                for h in hints:
                    self.assertTrue(h.strip())
                    self.assertTrue(h.isascii())
                    self.assertTrue(h.rstrip().endswith(('.', '?')), h)
                    self.assertLessEqual(len(h), 420)

    def test_hints_get_more_concrete(self):
        """The third hint is the longest or close to it: nudge first, steps last."""
        for slug, (a, b, c) in problems_hints.HINTS.items():
            with self.subTest(problem=slug):
                self.assertGreaterEqual(len(c), len(a) - 25)

    def test_no_code_dump_in_a_hint(self):
        for slug, hints in problems_hints.HINTS.items():
            for h in hints:
                with self.subTest(problem=slug):
                    self.assertNotIn('def ', h)
                    self.assertNotIn('return ', h)
                    self.assertNotIn('\n', h)


class ApplyingThem(unittest.TestCase):
    def test_every_hint_set_belongs_to_a_real_problem(self):
        slugs = {p['slug'] for p in problems_seed.PROBLEMS}
        for slug in problems_hints.HINTS:
            self.assertIn(slug, slugs)

    def test_problems_that_have_hints_are_covered_after_loading(self):
        for p in problems_seed.PROBLEMS:
            with self.subTest(problem=p['slug']):
                self.assertGreaterEqual(len(p['hints']), 3)

    def test_apply_fills_thin_problems_and_leaves_full_ones_alone(self):
        thin = {'slug': 'move-zeroes', 'hints': ['only one']}
        full = {'slug': 'move-zeroes', 'hints': ['a', 'b', 'c']}
        other = {'slug': 'not-in-the-list', 'hints': ['x']}
        self.assertEqual(problems_hints.apply([thin, full, other]), 1)
        self.assertEqual(thin['hints'], problems_hints.HINTS['move-zeroes'])
        self.assertEqual(full['hints'], ['a', 'b', 'c'])
        self.assertEqual(other['hints'], ['x'])
        self.assertIsNot(thin['hints'], problems_hints.HINTS['move-zeroes'])

    def test_apply_twice_changes_nothing_more(self):
        p = {'slug': 'rotate-array', 'hints': ['one']}
        problems_hints.apply([p])
        self.assertEqual(problems_hints.apply([p]), 0)


class DatabaseUpdate(unittest.TestCase):
    def fake(self, stored):
        calls = []

        def query(sql, params=(), one=False, commit=False):
            if sql.startswith('SELECT'):
                return [{'slug': s, 'hints_json': json.dumps(h)} for s, h in stored.items()]
            calls.append((sql, params, commit))
            slug = params[1]
            stored[slug] = json.loads(params[0])
            return 0
        return query, calls

    def test_sync_updates_only_thin_rows(self):
        stored = {'move-zeroes': ['one'], 'rotate-array': ['a', 'b', 'c'], 'something-else': ['x']}
        query, calls = self.fake(stored)
        self.assertEqual(problems_hints.sync(query), 1)
        self.assertEqual(stored['move-zeroes'], problems_hints.HINTS['move-zeroes'])
        self.assertEqual(stored['rotate-array'], ['a', 'b', 'c'])
        self.assertEqual(stored['something-else'], ['x'])
        self.assertTrue(all(c[2] for c in calls))                       # every UPDATE was committed

    def test_sync_twice_is_a_no_op(self):
        stored = {'move-zeroes': ['one']}
        query, _ = self.fake(stored)
        problems_hints.sync(query)
        self.assertEqual(problems_hints.sync(query), 0)


if __name__ == '__main__':
    unittest.main()
