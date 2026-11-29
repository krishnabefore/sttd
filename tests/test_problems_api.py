"""Tests for the coding workspace pages and API (problems.py).

They use the real database, so run `python seed.py` first. If the database cannot be reached
or has no problems, the tests are skipped.   Run:  python -m unittest tests.test_problems_api -v"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import executor
import problems
from db import query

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
TWO_SUM_SLOW = (
    'import sys\n'
    'data = sys.stdin.read().split()\n'
    'n, t = int(data[0]), int(data[1])\n'
    'a = list(map(int, data[2:2 + n]))\n'
    'for i in range(n):\n'
    '    for j in range(i + 1, n):\n'
    '        if a[i] + a[j] == t:\n'
    '            print(i, j)\n'
    '            raise SystemExit\n')
CPP_ECHO = '#include <iostream>\nint main(){ std::cout << "hi\\n"; }\n'


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            row = query("SELECT COUNT(*) AS n FROM problems WHERE slug='two-sum'", one=True)
        except Exception as e:                       # database down, tables missing, ...
            raise unittest.SkipTest(f'database not available: {e}')
        if not row or not row['n']:
            raise unittest.SkipTest('no problems loaded: run python seed.py')
        from app import app
        app.testing = True
        cls.client = app.test_client()

    def setUp(self):
        problems._hits.clear()                       # a fresh rate-limit window for every test

    def post(self, action, **body):
        return self.client.post(f'/api/problems/two-sum/{action}', json=body)


class Pages(ApiTest):
    def test_list_shows_problems_and_filters(self):
        r = self.client.get('/problems')
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        for title in ('Two Sum', 'Sum of Digits', 'Balanced Brackets'):
            self.assertIn(title, html)
        self.assertIn('Commonly reported', html)     # company tags are labelled as unverified

    def test_workspace_page(self):
        r = self.client.get('/problems/two-sum')
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        self.assertIn('Two Sum', html)
        self.assertIn('Run examples', html)
        self.assertIn('2 &lt;= N &lt;= 100000', html)          # constraints are escaped, not raw HTML

    def test_page_never_contains_hidden_data_or_answers(self):
        html = self.client.get('/problems/two-sum').get_data(as_text=True)
        self.assertNotIn('seen[target - x]', html)           # reference solution stays on the server
        self.assertNotIn('Walk through the list once', html)  # hint 3 is only sent on request
        self.assertNotIn('Brute force checks every pair', html)  # editorial is only sent on request

    def test_unknown_problem_is_404(self):
        self.assertEqual(self.client.get('/problems/nope').status_code, 404)
        self.assertEqual(self.client.post('/api/problems/nope/run', json={'language': 'Python', 'code': 'x'}).status_code, 404)

    def test_rich_filter_escapes_html(self):
        out = str(problems.rich('Use <script>alert(1)</script> and `a < b`\n\nsecond'))
        self.assertNotIn('<script>', out)
        self.assertIn('<code>a &lt; b</code>', out)
        self.assertEqual(out.count('<p>'), 2)


class HintsAndEditorial(ApiTest):
    def test_hints_come_one_at_a_time(self):
        for n in (1, 2, 3):
            d = self.client.get(f'/api/problems/two-sum/hint/{n}').get_json()
            self.assertEqual((d['n'], d['total']), (n, 3))
            self.assertTrue(d['hint'])
        self.assertEqual(self.client.get('/api/problems/two-sum/hint/4').status_code, 404)
        self.assertEqual(self.client.get('/api/problems/two-sum/hint/0').status_code, 404)

    def test_editorial_on_request(self):
        d = self.client.get('/api/problems/two-sum/editorial').get_json()
        self.assertIn('Brute force', d['editorial'])
        self.assertIn('def main', d['solution'])


class Running(ApiTest):
    def test_run_custom_input(self):
        r = self.post('run', language='Python', code='print(input()[::-1])\n', stdin='abc\n')
        d = r.get_json()
        self.assertEqual((r.status_code, d['status'], d['stdout']), (200, 'ok', 'cba\n'))

    def test_run_reports_runtime_error(self):
        d = self.post('run', language='Python', code='1/0\n', stdin='').get_json()
        self.assertEqual(d['status'], 'runtime_error')
        self.assertIn('ZeroDivisionError', d['stderr'])

    def test_samples_accept_a_correct_solution(self):
        d = self.post('samples', language='Python', code=TWO_SUM_OK).get_json()
        self.assertEqual((d['verdict'], d['passed'], d['total']), ('Accepted', 3, 3))
        self.assertTrue(all(c['public'] for c in d['cases']))     # only the public examples ran

    def test_samples_show_all_failures_with_diffs(self):
        d = self.post('samples', language='Python', code='print(9, 9)\n').get_json()
        self.assertEqual(d['verdict'], 'Wrong Answer')
        self.assertEqual([c['status'] for c in d['cases']], ['failed'] * 3)
        self.assertEqual(d['cases'][0]['expected'], '0 1\n')

    def test_submit_accepts_a_correct_solution(self):
        d = self.post('submit', language='Python', code=TWO_SUM_OK).get_json()
        self.assertEqual((d['verdict'], d['passed'], d['total']), ('Accepted', 12, 12))
        self.assertIsNotNone(d['runtime_ms'])

    def test_submit_rejects_a_slow_solution_on_the_big_hidden_test(self):
        d = self.post('submit', language='Python', code=TWO_SUM_SLOW).get_json()
        self.assertEqual(d['verdict'], 'Time Limit Exceeded')
        self.assertIn('hidden', d['message'])
        self.assertEqual(d['passed'], 11)

    def test_hidden_failure_reveals_nothing_about_the_hidden_case(self):
        # passes the three public examples by hard-coding them, fails the hidden ones
        code = ('import sys\nd = sys.stdin.read()\n'
                'print({"4 9\\n2 7 11 15\\n": "0 1", "3 6\\n3 2 4\\n": "1 2", "2 6\\n3 3\\n": "0 1"}.get(d, "0 0"))\n')
        r = self.post('submit', language='Python', code=code)
        d = r.get_json()
        self.assertEqual(d['verdict'], 'Wrong Answer')
        hidden = [c for c in d['cases'] if not c['public'] and c['status'] == 'failed'][0]
        for key in ('input', 'expected', 'got', 'diff'):
            self.assertNotIn(key, hidden)
        self.assertNotIn('-5 5', r.get_data(as_text=True))        # a hidden input must not appear

    @unittest.skipUnless(executor.available_languages()['C++'], 'g++ not installed')
    def test_cpp_compile_error_is_reported(self):
        d = self.post('submit', language='C++', code='int main( {').get_json()
        self.assertEqual(d['verdict'], 'Compilation Error')
        self.assertTrue(d['compile_output'])

    @unittest.skipUnless(executor.available_languages()['C++'], 'g++ not installed')
    def test_cpp_runs(self):
        d = self.post('run', language='C++', code=CPP_ECHO, stdin='').get_json()
        self.assertEqual((d['status'], d['stdout']), ('ok', 'hi\n'))


class BadRequests(ApiTest):
    def test_unknown_language(self):
        r = self.post('run', language='Cobol', code='x', stdin='')
        self.assertEqual(r.status_code, 400)
        self.assertIn('Unknown language', r.get_json()['error'])

    def test_empty_code(self):
        r = self.post('submit', language='Python', code='   ')
        self.assertEqual((r.status_code, r.get_json()['error']), (400, 'Write some code first.'))

    def test_wrong_types_and_missing_body(self):
        self.assertEqual(self.post('run', language=5, code='x').status_code, 400)
        self.assertEqual(self.post('run', language='Python', code=['x']).status_code, 400)
        self.assertEqual(self.post('run', language='Python', code='print(1)', stdin=7).status_code, 400)
        r = self.client.post('/api/problems/two-sum/run', data='not json', content_type='text/plain')
        self.assertEqual(r.status_code, 400)

    def test_oversized_code(self):
        r = self.post('run', language='Python', code='#' * 70000, stdin='')
        self.assertEqual(r.status_code, 400)

    def test_rate_limit(self):
        codes = [self.post('run', language='Python', code='print(1)\n', stdin='').status_code
                 for _ in range(problems.RATE_LIMIT_PER_MINUTE + 2)]
        self.assertEqual(codes[:problems.RATE_LIMIT_PER_MINUTE], [200] * problems.RATE_LIMIT_PER_MINUTE)
        self.assertEqual(codes[-2:], [429, 429])


if __name__ == '__main__':
    unittest.main()