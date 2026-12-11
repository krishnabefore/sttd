"""Quality checks for every problem in problems_seed.PROBLEMS.

Two levels of strictness:
  * Problems written for batch modules (problems_batch1.py, problems_batch2.py, and any later
    problems_batch*.py listed in BATCH_MODULES) must follow the full spec: exactly 3 hints, discussion
    notes, 8-14 hidden tests, and so on.
  * Every other problem (starter problems and the files in content/) only has to be usable: complete
    fields, at least one hint, a reference solution that runs and agrees with its examples. Anything
    weaker than the full spec is reported as a warning, not a failure.

These tests need no database: they only read the problem data and run the reference solutions.
Run:  python -m unittest tests.test_problem_bank -v"""
import importlib
import os
import re
import sys
import unittest
import warnings
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import problems_seed
from curriculum import UNIT_NAMES

BATCH_MODULES = ['problems_batch1', 'problems_batch2', 'problems_batch3', 'problems_batch4']     # add 'problems_batch3' etc. here

PROBLEMS = problems_seed.PROBLEMS
STRICT_IDS = {id(p) for name in BATCH_MODULES for p in importlib.import_module(name).PROBLEMS}
STRICT = [p for p in PROBLEMS if id(p) in STRICT_IDS]
KEYS = ('slug title difficulty pattern est_minutes levels companies placements statement input_format '
        'output_format constraints examples hints discussion editorial solution public_tests hidden_tests').split()
SLUG_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')

_outputs_cache = {}


def outputs_for(p):
    """{test input: reference output} for one problem, computed once and in parallel."""
    key = p['slug']
    if key not in _outputs_cache:
        tests = p['public_tests'] + p['hidden_tests']
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(lambda t: problems_seed.expected_output(p['solution'], t), tests))
        _outputs_cache[key] = dict(zip(tests, results))
    return _outputs_cache[key]


class Structure(unittest.TestCase):
    def test_there_are_strictly_checked_problems(self):
        self.assertTrue(STRICT, 'no problems from the batch modules were found in PROBLEMS')

    def test_slugs_are_valid_and_unique(self):
        slugs = [p['slug'] for p in PROBLEMS]
        duplicated = sorted({s for s in slugs if slugs.count(s) > 1})
        self.assertEqual(duplicated, [], 'the same slug is defined twice')
        for s in slugs:
            self.assertRegex(s, SLUG_RE)

    def test_every_problem_is_usable(self):
        for p in PROBLEMS:
            with self.subTest(problem=p['slug']):
                for k in KEYS:
                    self.assertIn(k, p)
                self.assertIn(p['difficulty'], ('Easy', 'Medium', 'Hard'))
                self.assertTrue(set(p['levels']) <= {'Beginner', 'Intermediate', 'Advanced'} and p['levels'])
                self.assertGreaterEqual(len(p['hints']), 1)
                self.assertTrue(p['examples'])
                self.assertTrue(p['public_tests'])
                self.assertTrue(p['hidden_tests'])
                self.assertTrue(p['constraints'])
                for k in ('statement', 'input_format', 'output_format', 'editorial', 'solution'):
                    self.assertTrue(p[k].strip(), k)
                self.assertTrue(p['placements'])
                for track, (unit, priority, seq) in p['placements'].items():
                    self.assertIn(track, UNIT_NAMES)
                    self.assertIn(unit, UNIT_NAMES[track])
                    self.assertIn(priority, (1, 2, 3))

    def test_batch_problems_follow_the_full_spec(self):
        for p in STRICT:
            with self.subTest(problem=p['slug']):
                self.assertTrue(10 <= p['est_minutes'] <= 60)
                self.assertEqual(len(p['hints']), 3)
                self.assertTrue(2 <= len(p['discussion']) <= 3)
                self.assertTrue(1 <= len(p['examples']) <= 3)
                self.assertTrue(2 <= len(p['public_tests']) <= 4)
                self.assertTrue(8 <= len(p['hidden_tests']) <= 14)

    def test_batch_examples_come_first_in_the_public_tests(self):
        for p in STRICT:
            with self.subTest(problem=p['slug']):
                for i, ex in enumerate(p['examples']):
                    self.assertEqual(p['public_tests'][i], ex['input'])

    def test_inputs_end_with_newline_and_stay_small(self):
        for p in PROBLEMS:
            with self.subTest(problem=p['slug']):
                tests = p['public_tests'] + p['hidden_tests']
                self.assertTrue(all(t.endswith('\n') for t in tests))
                self.assertLessEqual(max(len(t) for t in tests), 1_200_000)
                self.assertLessEqual(sum(len(t) for t in tests), 4_000_000)

    def test_tests_are_not_duplicated(self):
        for p in PROBLEMS:
            with self.subTest(problem=p['slug']):
                tests = p['public_tests'] + p['hidden_tests']
                self.assertEqual(len(tests), len(set(tests)))

    def test_report_gaps_in_other_problems(self):
        """Not a failure: lists which older problems are thinner than the batch problems."""
        few_hints, no_discussion, examples_not_first = [], [], []
        for p in PROBLEMS:
            if id(p) in STRICT_IDS:
                continue
            if len(p['hints']) < 3:
                few_hints.append(p['slug'])
            if not p['discussion']:
                no_discussion.append(p['slug'])
            if p['public_tests'][:len(p['examples'])] != [e['input'] for e in p['examples']]:
                examples_not_first.append(p['slug'])
        for label, slugs in (('fewer than 3 hints', few_hints), ('no discussion notes', no_discussion),
                             ('examples are not the first public tests', examples_not_first)):
            if slugs:
                warnings.warn(f'{len(slugs)} older problem(s) have {label}: ' + ', '.join(slugs), stacklevel=1)


class ReferenceSolutions(unittest.TestCase):
    def test_solutions_run_and_match_the_examples(self):
        for p in PROBLEMS:
            with self.subTest(problem=p['slug']):
                outputs = outputs_for(p)
                for out in outputs.values():
                    self.assertTrue(out.strip(), 'empty output for a test')
                for ex in p['examples']:
                    got = outputs.get(ex['input'])
                    if got is None:                      # the example is not one of the tests, so run it directly
                        got = problems_seed.expected_output(p['solution'], ex['input'])
                    self.assertEqual(got, ex['output'])

    def test_batch_hidden_tests_are_not_all_the_same_answer(self):
        for p in STRICT:
            with self.subTest(problem=p['slug']):
                answers = {outputs_for(p)[t] for t in p['hidden_tests']}
                self.assertGreater(len(answers), 1, 'every hidden test has the same answer')

    def test_report_weak_hidden_tests_in_other_problems(self):
        """Not a failure: a problem whose hidden tests all have one answer can be passed by printing it."""
        weak = [p['slug'] for p in PROBLEMS
                if id(p) not in STRICT_IDS and len({outputs_for(p)[t] for t in p['hidden_tests']}) <= 1]
        if weak:
            warnings.warn('hidden tests all have the same answer in: ' + ', '.join(weak), stacklevel=1)


if __name__ == '__main__':
    unittest.main()