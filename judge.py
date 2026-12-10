"""The judge: runs a learner's program against a problem's test cases and builds a verdict.

Built on executor.py. Output is compared line by line after stripping trailing spaces on each
line and trailing blank lines, so leading spaces matter but trailing whitespace does not."""
import executor
import sandbox

MAX_CODE_CHARS = 60000
MAX_STDIN_CHARS = 100000
DISPLAY_CHARS = 1500

VERDICTS = {
    'timeout': 'Time Limit Exceeded',
    'memory': 'Memory Limit Exceeded',
    'output_limit': 'Output Limit Exceeded',
    'runtime_error': 'Runtime Error',
}


class BadRequest(ValueError):
    """The submitted code or input is not acceptable (empty, too large, unknown language)."""


def check_request(language, code, stdin_text=''):
    if language not in executor.available_languages():
        raise BadRequest(f'Unknown language: {language}')
    if not (code or '').strip():
        raise BadRequest('Write some code first.')
    if len(code) > MAX_CODE_CHARS:
        raise BadRequest(f'Your code is too long (limit {MAX_CODE_CHARS} characters).')
    if len(stdin_text or '') > MAX_STDIN_CHARS:
        raise BadRequest(f'Your input is too long (limit {MAX_STDIN_CHARS} characters).')


def normalize(text):
    lines = (text or '').replace('\r\n', '\n').replace('\r', '\n').split('\n')
    lines = [line.rstrip() for line in lines]
    while lines and lines[-1] == '':
        lines.pop()
    return lines


def outputs_match(expected, actual):
    return normalize(expected) == normalize(actual)


def first_difference(expected, actual):
    """The first line where the two outputs differ: {'line', 'expected', 'got'} or None."""
    exp, got = normalize(expected), normalize(actual)
    for i in range(max(len(exp), len(got))):
        e = exp[i] if i < len(exp) else '(no line)'
        g = got[i] if i < len(got) else '(no line)'
        if e != g:
            return {'line': i + 1, 'expected': e[:200], 'got': g[:200]}
    return None


def _clip(text, n=DISPLAY_CHARS):
    return text if len(text) <= n else text[:n] + '\n... (shortened)'


# ---------------------------------------------------------------- custom run

def run_custom(language, code, stdin_text, time_limit_ms=2000, memory_limit_mb=256):
    """Run the program once on the learner's own input. No expected output, no verdict."""
    check_request(language, code, stdin_text)
    if sandbox.isolated():
        return sandbox.run('run_custom', {'language': language, 'code': code, 'stdin_text': stdin_text,
                                          'time_limit_ms': time_limit_ms, 'memory_limit_mb': memory_limit_mb})
    with executor.slot():
        prepared = executor.prepare(language, code)
        try:
            if not prepared.ok:
                return {'status': 'compile_error', 'compile_output': prepared.compile_output,
                        'stdout': '', 'stderr': '', 'time_ms': None, 'memory_mb': None}
            r = executor.run(prepared, stdin_text, time_limit_ms, memory_limit_mb)
        finally:
            executor.cleanup(prepared)
    return {'status': r.status, 'compile_output': '', 'stdout': _clip(r.stdout, 20000),
            'stderr': _clip(r.stderr), 'time_ms': r.time_ms, 'memory_mb': r.memory_mb,
            'exit_code': r.exit_code, 'signal': r.signal}


# ---------------------------------------------------------------- judging

def judge(language, code, tests, time_limit_ms=2000, memory_limit_mb=256, stop_at_first_failure=True):
    """tests: list of {'input_text', 'expected_text', 'is_public'} in the order to run them.
    Returns a verdict dict:
      verdict, passed, total, runtime_ms (slowest case), memory_mb (largest), message,
      compile_output, cases: [{'index', 'public', 'status', 'time_ms', 'memory_mb', ...}]
    Public cases carry input, expected and the program's output. Hidden cases never do."""
    check_request(language, code)
    if sandbox.isolated():
        return sandbox.run('judge', {
            'language': language, 'code': code, 'time_limit_ms': time_limit_ms, 'memory_limit_mb': memory_limit_mb,
            'stop_at_first_failure': stop_at_first_failure,
            'tests': [{'input_text': t['input_text'], 'expected_text': t['expected_text'],
                       'is_public': bool(t['is_public'])} for t in tests]})
    total = len(tests)
    out = {'verdict': 'Accepted', 'passed': 0, 'total': total, 'runtime_ms': None,
           'memory_mb': None, 'message': '', 'compile_output': '', 'cases': []}

    with executor.slot():
        prepared = executor.prepare(language, code)
        try:
            if not prepared.ok:
                out.update(verdict='Compilation Error', compile_output=prepared.compile_output,
                           message='Your code did not compile.')
                return out
            failed = False
            for i, t in enumerate(tests, 1):
                case = {'index': i, 'public': bool(t['is_public']), 'status': 'not run'}
                if failed and stop_at_first_failure:
                    out['cases'].append(case)
                    continue
                r = executor.run(prepared, t['input_text'], time_limit_ms, memory_limit_mb)
                case.update(time_ms=r.time_ms, memory_mb=r.memory_mb)
                if out['runtime_ms'] is None or r.time_ms > out['runtime_ms']:
                    out['runtime_ms'] = r.time_ms
                if r.memory_mb is not None and (out['memory_mb'] is None or r.memory_mb > out['memory_mb']):
                    out['memory_mb'] = r.memory_mb

                verdict = None
                if r.status != 'ok':
                    verdict = VERDICTS[r.status]
                elif not outputs_match(t['expected_text'], r.stdout):
                    verdict = 'Wrong Answer'

                if verdict is None:
                    case['status'] = 'passed'
                    out['passed'] += 1
                else:
                    case['status'] = 'failed'
                    case['verdict'] = verdict
                    case['stderr'] = _clip(r.stderr, 800)
                    if verdict == 'Wrong Answer':
                        case['diff'] = first_difference(t['expected_text'], r.stdout)
                    if case['public']:
                        case.update(input=_clip(t['input_text']), expected=_clip(t['expected_text']),
                                    got=_clip(r.stdout))
                    if not failed:
                        failed = True
                        out['verdict'] = verdict
                        where = f'public case {i}' if case['public'] else f'a hidden case (#{i} of {total})'
                        out['message'] = f'{verdict} on {where}.'
                        if not case['public']:
                            case.pop('diff', None)   # never leak hidden expectations
                out['cases'].append(case)
        finally:
            executor.cleanup(prepared)

    if out['verdict'] == 'Accepted':
        out['message'] = f'All {total} test cases passed.'
    return out