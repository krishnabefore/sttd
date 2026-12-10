"""Runs inside the judge container (see sandbox.py and Dockerfile.judge). Reads one JSON request on standard
input, judges it with judge.py, and prints one line:  <token> <json answer>.
The token comes from the web app, so only this program's answer is accepted, not anything the learner's code prints."""
import json
import os
import sys

os.environ['STUDYPATH_SANDBOX'] = 'local'          # inside the container the work is done directly

import executor  # noqa: E402
import judge  # noqa: E402


def handle(request):
    op = request.pop('op', '')
    if op == 'judge':
        return judge.judge(**request)
    if op == 'run_custom':
        return judge.run_custom(**request)
    if op == 'ping':
        return {'languages': executor.available_languages(), 'sandbox': executor.sandbox_info()}
    raise ValueError('unknown operation')


def main():
    request = json.loads(sys.stdin.read())
    token = request.pop('token')
    try:
        answer = {'ok': True, 'result': handle(request)}
    except judge.BadRequest as e:
        answer = {'ok': False, 'kind': 'bad_request', 'error': str(e)}
    except executor.LanguageUnavailable as e:
        answer = {'ok': False, 'kind': 'language', 'error': str(e)}
    except Exception as e:
        answer = {'ok': False, 'kind': 'error', 'error': type(e).__name__}
    sys.stdout.write(token + ' ' + json.dumps(answer) + '\n')
    sys.stdout.flush()


if __name__ == '__main__':
    main()
