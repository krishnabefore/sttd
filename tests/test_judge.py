"""Tests for executor.py and judge.py. They run real programs, so each language is skipped
if its compiler is not installed.  Run:  python -m unittest tests.test_judge -v"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import executor
import judge

LANGS = executor.available_languages()

# "Read N, print the sum of its digits" in every language.
DIGITS = {
    'Python': 'n = int(input())\nprint(sum(int(c) for c in str(n)))\n',
    'C++': '#include <iostream>\nint main(){long long n;std::cin>>n;int s=0;while(n){s+=n%10;n/=10;}std::cout<<s<<"\\n";}\n',
    'Java': 'import java.util.*;\npublic class Main{public static void main(String[] a){Scanner s=new Scanner(System.in);long n=s.nextLong();int t=0;while(n>0){t+=n%10;n/=10;}System.out.println(t);}}\n',
    'JavaScript': 'const n=require("fs").readFileSync(0,"utf8").trim();console.log([...n].reduce((a,c)=>a+Number(c),0));\n',
}
TESTS = [{'input_text': '1234\n', 'expected_text': '10\n', 'is_public': True},
         {'input_text': '0\n', 'expected_text': '0\n', 'is_public': True},
         {'input_text': '999999999\n', 'expected_text': '81\n', 'is_public': False}]


def need(lang):
    return unittest.skipUnless(LANGS.get(lang), f'{lang} not installed')


class Compare(unittest.TestCase):
    def test_trailing_whitespace_ignored(self):
        self.assertTrue(judge.outputs_match('1\n2\n', '1  \n2\n\n\n'))
        self.assertTrue(judge.outputs_match('1\r\n2\r\n', '1\n2'))

    def test_leading_whitespace_matters(self):
        self.assertFalse(judge.outputs_match('  *\n', '*\n'))

    def test_first_difference(self):
        d = judge.first_difference('a\nb\nc\n', 'a\nx\nc\n')
        self.assertEqual((d['line'], d['expected'], d['got']), (2, 'b', 'x'))
        self.assertEqual(judge.first_difference('a\n', 'a\nb\n')['expected'], '(no line)')

    def test_bad_requests(self):
        with self.assertRaises(judge.BadRequest):
            judge.check_request('Python', '   ')
        with self.assertRaises(judge.BadRequest):
            judge.check_request('Cobol', 'x')
        with self.assertRaises(judge.BadRequest):
            judge.check_request('Python', 'x' * (judge.MAX_CODE_CHARS + 1))


class Accepted(unittest.TestCase):
    def check(self, lang):
        v = judge.judge(lang, DIGITS[lang], TESTS)
        self.assertEqual((v['verdict'], v['passed'], v['total']), ('Accepted', 3, 3), v)
        self.assertIsNotNone(v['runtime_ms'])

    @need('Python')
    def test_python(self): self.check('Python')

    @need('C++')
    def test_cpp(self): self.check('C++')

    @need('Java')
    def test_java(self): self.check('Java')

    @need('JavaScript')
    def test_javascript(self): self.check('JavaScript')


@need('Python')
class Failures(unittest.TestCase):
    def verdict(self, code, tests=TESTS, **kw):
        return judge.judge('Python', code, tests, **kw)

    def test_wrong_answer_shows_diff_on_public_case(self):
        v = self.verdict('print(1)\n')
        self.assertEqual(v['verdict'], 'Wrong Answer')
        c = v['cases'][0]
        self.assertEqual((c['status'], c['diff']['expected'], c['diff']['got']), ('failed', '10', '1'))
        self.assertEqual(c['input'], '1234\n')

    def test_hidden_failure_leaks_nothing(self):
        code = 'n=input()\nprint(10 if n=="1234" else 0)\n'
        v = self.verdict(code, TESTS[:1] + [TESTS[2]])
        self.assertEqual(v['verdict'], 'Wrong Answer')
        hidden = v['cases'][1]
        for key in ('input', 'expected', 'got', 'diff'):
            self.assertNotIn(key, hidden)
        self.assertIn('hidden', v['message'])

    def test_runtime_error(self):
        v = self.verdict('raise ValueError("boom")\n')
        self.assertEqual(v['verdict'], 'Runtime Error')
        self.assertIn('boom', v['cases'][0]['stderr'])

    def test_infinite_loop_is_timed_out_quickly(self):
        v = self.verdict('while True: pass\n', TESTS[:1], time_limit_ms=500)
        self.assertEqual(v['verdict'], 'Time Limit Exceeded')
        self.assertLess(v['runtime_ms'], 3000)

    def test_sleeping_program_is_timed_out(self):
        v = self.verdict('import time\ntime.sleep(30)\n', TESTS[:1], time_limit_ms=500)
        self.assertEqual(v['verdict'], 'Time Limit Exceeded')

    @unittest.skipUnless(executor.LINUX, 'memory limits need Linux')
    def test_memory_hog_is_stopped(self):
        v = self.verdict('x = bytearray(900 * 1024 * 1024)\nprint(len(x))\n', TESTS[:1], memory_limit_mb=128)
        self.assertEqual(v['verdict'], 'Memory Limit Exceeded')

    def test_endless_output_is_stopped(self):
        v = self.verdict('while True: print("x" * 1000)\n', TESTS[:1], time_limit_ms=3000)
        self.assertIn(v['verdict'], ('Output Limit Exceeded', 'Time Limit Exceeded'))

    def test_stops_after_first_failure(self):
        v = self.verdict('print(1)\n')
        self.assertEqual([c['status'] for c in v['cases']], ['failed', 'not run', 'not run'])

    def test_empty_output_is_wrong_not_crash(self):
        self.assertEqual(self.verdict('pass\n')['verdict'], 'Wrong Answer')

    def test_unicode_output(self):
        t = [{'input_text': '\n', 'expected_text': 'héllo ✓\n', 'is_public': True}]
        self.assertEqual(self.verdict('print("héllo ✓")\n', t)['verdict'], 'Accepted')

    def test_program_cannot_see_server_secrets(self):
        os.environ['SECRET_TEST_TOKEN'] = 'hunter2'
        v = self.verdict('import os\nprint(os.environ.get("SECRET_TEST_TOKEN", "none"))\n',
                         [{'input_text': '', 'expected_text': 'none\n', 'is_public': True}])
        self.assertEqual(v['verdict'], 'Accepted')

    @unittest.skipUnless(executor.NETWORK_ISOLATED, 'network isolation not available here')
    def test_no_network(self):
        code = ('import socket\ntry:\n    socket.create_connection(("1.1.1.1", 80), timeout=2)\n'
                '    print("online")\nexcept OSError:\n    print("offline")\n')
        t = [{'input_text': '', 'expected_text': 'offline\n', 'is_public': True}]
        self.assertEqual(self.verdict(code, t)['verdict'], 'Accepted')


class Compile(unittest.TestCase):
    @need('C++')
    def test_cpp_compile_error(self):
        v = judge.judge('C++', 'int main( { return 0 }', TESTS)
        self.assertEqual(v['verdict'], 'Compilation Error')
        self.assertTrue(v['compile_output'])
        self.assertNotIn('sp_run_', v['compile_output'])   # temp paths are scrubbed

    @need('Java')
    def test_java_compile_error(self):
        self.assertEqual(judge.judge('Java', 'public class Main { oops }', TESTS)['verdict'], 'Compilation Error')

    @need('Java')
    def test_java_class_need_not_be_called_main(self):
        code = DIGITS['Java'].replace('Main', 'Solution')
        self.assertEqual(judge.judge('Java', code, TESTS)['verdict'], 'Accepted')

    @need('C++')
    def test_cpp_runtime_crash(self):
        code = '#include <vector>\nint main(){std::vector<int> v; return v.at(5);}\n'
        self.assertEqual(judge.judge('C++', code, TESTS[:1])['verdict'], 'Runtime Error')

    @need('JavaScript')
    def test_js_throws(self):
        self.assertEqual(judge.judge('JavaScript', 'throw new Error("x")', TESTS[:1])['verdict'], 'Runtime Error')


@need('Python')
class Custom(unittest.TestCase):
    def test_echo_input(self):
        r = judge.run_custom('Python', 'print(input()[::-1])\n', 'abc\n')
        self.assertEqual((r['status'], r['stdout']), ('ok', 'cba\n'))

    def test_error_is_reported(self):
        r = judge.run_custom('Python', '1/0\n', '')
        self.assertEqual(r['status'], 'runtime_error')
        self.assertIn('ZeroDivisionError', r['stderr'])


class Cleanup(unittest.TestCase):
    @need('Python')
    def test_no_temp_dirs_left_behind(self):
        import glob, tempfile
        before = set(glob.glob(os.path.join(tempfile.gettempdir(), 'sp_run_*')))
        judge.judge('Python', DIGITS['Python'], TESTS)
        judge.judge('Python', 'while True: pass', TESTS[:1], time_limit_ms=300)
        after = set(glob.glob(os.path.join(tempfile.gettempdir(), 'sp_run_*')))
        self.assertEqual(after - before, set())


if __name__ == '__main__':
    unittest.main()