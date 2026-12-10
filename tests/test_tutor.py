"""Tests for the rule-based tutor (tutor.py) and how the workspace API uses it.

Run:  python -m unittest tests.test_tutor -v"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tutor

PROB = {'pattern': 'Arrays', 'constraints_text': '1 <= N <= 100000\n-1000 <= A[i] <= 1000', 'hint_count': 3}


def verdict(v, **kw):
    out = {'verdict': v, 'passed': 0, 'total': 10, 'cases': [], 'compile_output': ''}
    out.update(kw)
    return out


def failed_case(**kw):
    c = {'index': 1, 'public': True, 'status': 'failed', 'verdict': 'Wrong Answer', 'stderr': ''}
    c.update(kw)
    return c


def text_of(r):
    return ' '.join([r['headline']] + r['observations'] + r['questions'] + [r['next']]).lower()


class Helpers(unittest.TestCase):
    def test_biggest_limit(self):
        self.assertEqual(tutor.biggest_limit('0 <= N <= 10^9'), 10 ** 9)
        self.assertEqual(tutor.biggest_limit('1 <= N <= 100000\n-1000 <= v <= 1000'), 100000)
        self.assertEqual(tutor.biggest_limit(''), 0)
        self.assertEqual(tutor.biggest_limit(None), 0)

    def test_line_numbers(self):
        self.assertEqual(tutor.line_number('Python', 'File "main.py", line 7\n    x = (\nSyntaxError'), 7)
        self.assertEqual(tutor.line_number('C++', "main.cpp:12:5: error: expected ';'"), 12)
        self.assertEqual(tutor.line_number('Java', 'Main.java:4: error: cannot find symbol'), 4)
        self.assertIsNone(tutor.line_number('Python', 'nothing here'))

    def test_nested_loops_python(self):
        nested = 'for i in range(n):\n    for j in range(n):\n        pass\n'
        flat = 'for i in range(n):\n    pass\nfor j in range(n):\n    pass\n'
        self.assertTrue(tutor.has_nested_loop('Python', nested))
        self.assertFalse(tutor.has_nested_loop('Python', flat))

    def test_nested_loops_braces(self):
        nested = 'int main() {\n  for (int i = 0; i < n; i++) {\n    for (int j = 0; j < n; j++) {\n    }\n  }\n}\n'
        flat = 'int main() {\n  for (int i = 0; i < n; i++) {\n  }\n  for (int j = 0; j < n; j++) {\n  }\n}\n'
        self.assertTrue(tutor.has_nested_loop('C++', nested))
        self.assertFalse(tutor.has_nested_loop('C++', flat))
        self.assertTrue(tutor.has_nested_loop('Java', nested))
        self.assertFalse(tutor.has_nested_loop('JavaScript', flat))


class Verdicts(unittest.TestCase):
    def test_nothing_to_say_after_a_clean_run(self):
        self.assertIsNone(tutor.coach(PROB, 'Python', 'x', {'status': 'ok', 'stdout': '1'}))

    def test_accepted_first_try_and_after_tries(self):
        first = tutor.coach(PROB, 'Python', 'x', verdict('Accepted'), tries=0)
        later = tutor.coach(PROB, 'Python', 'x', verdict('Accepted'), tries=3)
        self.assertEqual(first['tone'], 'good')
        self.assertIn('first try', text_of(first))
        self.assertIn('3 unsuccessful tries', text_of(later))
        self.assertIn('complexity', text_of(first))

    def test_compile_error_points_at_the_line(self):
        r = tutor.coach(PROB, 'Python', 'x', verdict('Compilation Error',
                        compile_output='  File "main.py", line 3\n    if x\n        ^\nSyntaxError: expected \':\''))
        self.assertIn('line 3', text_of(r))
        self.assertIn('colon', text_of(r))

    def test_compile_error_in_every_language_gets_advice(self):
        samples = {'Python': 'NameError: name y is not defined',
                   'C++': "main.cpp:5:3: error: 'vector' was not declared in this scope",
                   'Java': 'Main.java:2: error: cannot find symbol',
                   'JavaScript': 'x.js:1\nReferenceError: q is not defined'}
        for lang, out in samples.items():
            r = tutor.coach(PROB, lang, 'x', verdict('Compilation Error', compile_output=out))
            self.assertTrue(r['questions'], lang)
            self.assertTrue(r['observations'], lang)

    def test_python_syntax_errors_arrive_as_runtime_errors_and_get_compile_help(self):
        err = '  File "main.py", line 2\n    print(\nSyntaxError: \'(\' was never closed'
        r = tutor.coach(PROB, 'Python', 'x', verdict('Runtime Error', cases=[failed_case(stderr=err, verdict='Runtime Error')]))
        self.assertEqual(r['headline'], 'The code did not compile')
        self.assertIn('line 2', text_of(r))

    def test_unknown_compile_error_still_helps(self):
        r = tutor.coach(PROB, 'C++', 'x', verdict('Compilation Error', compile_output='weird'))
        self.assertIn('first error', text_of(r))

    def test_runtime_error_rules(self):
        cases = [('IndexError: list index out of range', 'index'), ('ZeroDivisionError: division by zero', 'zero'),
                 ('RecursionError: maximum recursion depth', 'base case'), ('KeyError: 5', 'key'),
                 ('ValueError: invalid literal for int()', 'input'), ('EOFError', 'more input')]
        for err, word in cases:
            r = tutor.coach(PROB, 'Python', 'x', verdict('Runtime Error', cases=[failed_case(stderr=err, verdict='Runtime Error')]))
            self.assertIn(word, text_of(r), err)

    def test_runtime_error_from_a_plain_run(self):
        r = tutor.coach(PROB, 'Python', 'x', {'status': 'runtime_error', 'stderr': 'File "m.py", line 4\nIndexError: x'})
        self.assertIn('line 4', text_of(r))

    def test_segfault_in_cpp(self):
        r = tutor.coach(PROB, 'C++', 'x', {'status': 'runtime_error', 'stderr': '', 'signal': 11})
        self.assertIn('crashed', text_of(r))

    def test_timeout_with_nested_loops_does_the_arithmetic(self):
        code = 'for i in range(n):\n    for j in range(n):\n        pass\n'
        r = tutor.coach(PROB, 'Python', code, verdict('Time Limit Exceeded'))
        self.assertIn('10,000,000,000', text_of(r))
        self.assertIn('loop inside a loop', text_of(r))

    def test_timeout_without_nested_loops(self):
        r = tutor.coach(PROB, 'Python', 'for i in range(n):\n    pass\n', verdict('Time Limit Exceeded'))
        self.assertNotIn('loop inside a loop', text_of(r))
        self.assertIn('100,000', text_of(r))

    def test_timeout_small_input_suspects_an_endless_loop(self):
        r = tutor.coach({'pattern': 'Arrays', 'constraints_text': '1 <= N <= 10'}, 'Python', 'while True:\n    pass\n',
                        verdict('Time Limit Exceeded'))
        self.assertIn('never ends', text_of(r))

    def test_memory_and_output_limits(self):
        self.assertIn('memory', text_of(tutor.coach(PROB, 'Python', 'x', verdict('Memory Limit Exceeded'))))
        self.assertIn('print', text_of(tutor.coach(PROB, 'Python', 'x', verdict('Output Limit Exceeded'))))


class WrongAnswer(unittest.TestCase):
    def wa(self, expected, got, **kw):
        case = failed_case(expected=expected, got=got, input='1\n')
        case.update(kw)
        return tutor.coach(PROB, 'Python', 'x', verdict('Wrong Answer', cases=[case]))

    def test_empty_output(self):
        self.assertIn('printed nothing', text_of(self.wa('5\n', '')))

    def test_capitals(self):
        self.assertIn('capitals', text_of(self.wa('true\n', 'True\n')))

    def test_layout(self):
        self.assertIn('laid out', text_of(self.wa('1 2 3\n', '1\n2\n3\n')))

    def test_list_printed_directly(self):
        self.assertIn('brackets', text_of(self.wa('1 2 3\n', '[1, 2, 3]\n')))

    def test_off_by_one(self):
        r = self.wa('10\n', '9\n')
        self.assertIn('off-by-one', text_of(r))
        self.assertIn('exactly one away', text_of(r))

    def test_different_line_count(self):
        self.assertIn('line(s)', text_of(self.wa('1\n2\n', '1\n')))

    def test_generic_wrong_answer_asks_for_a_hand_trace(self):
        self.assertIn('by hand', text_of(self.wa('42\n', '17\n')))

    def test_hidden_case_gives_edge_case_questions_without_leaking(self):
        case = failed_case(public=False)             # hidden cases carry no input or expected text
        r = tutor.coach(PROB, 'C++', 'x', verdict('Wrong Answer', passed=4, total=12, cases=[case]))
        t = text_of(r)
        self.assertIn('4 of 12', t)
        self.assertIn('hidden', t)
        self.assertIn('negative', t)
        self.assertIn('smallest', t)

    def test_overflow_question_only_for_cpp_and_java_with_big_numbers(self):
        prob = {'pattern': 'Loops & Math', 'constraints_text': '0 <= N <= 10^9'}
        case = failed_case(public=False)
        cpp = tutor.coach(prob, 'C++', 'x', verdict('Wrong Answer', cases=[case]))
        py = tutor.coach(prob, 'Python', 'x', verdict('Wrong Answer', cases=[case]))
        self.assertIn('int', text_of(cpp))
        self.assertNotIn('`int`', text_of(py))

    def test_questions_are_capped(self):
        for r in (self.wa('10\n', '9\n'), self.wa('4\n', '7\n')):
            self.assertLessEqual(len(r['questions']), tutor.MAX_QUESTIONS)


class Escalation(unittest.TestCase):
    def test_next_step_grows_with_tries(self):
        r = lambda t: tutor.coach(PROB, 'Python', 'x', verdict('Wrong Answer', cases=[failed_case(public=False)]), tries=t)['next']
        self.assertIn('statement', r(0))
        self.assertIn('Hints tab', r(2))
        self.assertIn('Discussion', r(6))

    def test_no_hint_nudge_when_the_problem_has_no_hints(self):
        prob = dict(PROB, hint_count=0)
        r = tutor.coach(prob, 'Python', 'x', verdict('Wrong Answer', cases=[failed_case(public=False)]), tries=2)
        self.assertNotIn('Hints tab', r['next'])

    def test_bad_tries_values_are_safe(self):
        for t in (None, -5, 10 ** 9, '3'):
            self.assertIsNotNone(tutor.coach(PROB, 'Python', 'x', verdict('Accepted'), tries=t))


class Safety(unittest.TestCase):
    def test_never_shows_the_solution_or_hidden_data(self):
        case = failed_case(public=False)
        r = tutor.coach(PROB, 'Python', 'x', verdict('Wrong Answer', cases=[case]))
        t = text_of(r)
        for word in ('expected output', 'solution', 'editorial'):
            self.assertNotIn(word, t)

    def test_every_pattern_idea_is_a_question_or_prompt(self):
        for name, idea in tutor.PATTERN_IDEAS.items():
            self.assertTrue(idea.endswith('?') or idea.endswith('.'), name)
            self.assertLess(len(idea), 200, name)


class WorkspaceApi(unittest.TestCase):
    """The tutor's reply travels with the judge result."""

    @classmethod
    def setUpClass(cls):
        from app import app
        app.testing = True
        cls.client = app.test_client()

    def post(self, action, code, **extra):
        body = dict({'language': 'Python', 'code': code}, **extra)
        r = self.client.post(f'/api/problems/two-sum/{action}', json=body)
        self.assertEqual(r.status_code, 200, r.get_data(as_text=True))
        return r.get_json()

    def test_wrong_answer_on_examples_gets_a_tutor_card(self):
        d = self.post('samples', 'print(0)')
        self.assertEqual(d['verdict'], 'Wrong Answer')
        self.assertEqual(d['tutor']['tone'], 'help')
        self.assertTrue(d['tutor']['questions'])

    def test_syntax_error_gets_compile_help(self):
        d = self.post('submit', 'print(')              # Python reports this when it starts, so it is a "Runtime Error"
        self.assertEqual(d['tutor']['headline'], 'The code did not compile')
        self.assertTrue(d['tutor']['questions'])

    def test_plain_run_with_a_crash_gets_help_and_a_clean_run_does_not(self):
        crash = self.post('run', 'print(1 // 0)', stdin='')
        self.assertEqual(crash['status'], 'runtime_error')
        self.assertIn('zero', ' '.join(crash['tutor']['questions'] + crash['tutor']['observations']).lower())
        clean = self.post('run', 'print(1)', stdin='')
        self.assertIsNone(clean['tutor'])

    def test_tries_changes_the_advice_and_bad_values_are_ignored(self):
        early = self.post('samples', 'print(0)', tries=0)['tutor']['next']
        late = self.post('samples', 'print(0)', tries=5)['tutor']['next']
        self.assertNotEqual(early, late)
        self.assertTrue(self.post('samples', 'print(0)', tries='lots')['tutor'])

    def test_hidden_data_never_appears_in_the_tutor_reply(self):
        d = self.post('submit', 'print(0)')
        self.assertEqual(set(d['tutor']), {'tone', 'headline', 'observations', 'questions', 'next'})


if __name__ == '__main__':
    unittest.main()
