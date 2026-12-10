"""Safer code execution: run the learner's code inside a locked-down Docker container.

Why this exists
  executor.py is a best-effort local sandbox. The code it runs is the same operating-system user as the web
  server and can read the server's files. That is fine on your own computer and NOT fine on the internet.

How it works
  With STUDYPATH_SANDBOX=docker every run and every submission is judged by a throw-away container made from
  the image `studypath-judge` (see Dockerfile.judge). The container has
    * no network at all (--network none),
    * a read-only filesystem except a small scratch folder in memory (--read-only, --tmpfs /tmp),
    * no Linux capabilities and no way to get more (--cap-drop ALL, no-new-privileges),
    * a normal user instead of root (--user 65534),
    * limits on memory, CPU and number of processes (--memory, --cpus, --pids-limit),
    * none of your project files, secrets or database settings: nothing is mounted and no environment is passed.
  The code and the tests go in through standard input as JSON, and the verdict comes back the same way.
  Inside the container the same judge runs as before (judge_worker.py), so the verdicts do not change.

Settings (environment variables, all optional)
  STUDYPATH_SANDBOX             local (default, as before) or docker
  STUDYPATH_PUBLIC              1 for a public server: running code is switched off unless the docker sandbox is on
  STUDYPATH_ALLOW_UNSAFE_LOCAL  1 to run code locally even though STUDYPATH_PUBLIC is on (not recommended)
  STUDYPATH_JUDGE_IMAGE         the image name, default studypath-judge
  STUDYPATH_DOCKER_BIN          the container command, default docker (podman works too)
  STUDYPATH_SANDBOX_MEMORY      memory for one container, default 768m
  STUDYPATH_SANDBOX_CPUS        CPUs for one container, default 1
  STUDYPATH_SANDBOX_PIDS        processes for one container, default 256

Commands
  python sandbox.py build       build the image
  python sandbox.py selftest    prove on THIS machine that the sandbox really holds (run it after every setup)
  python sandbox.py status      show the settings

Known limits: the person running the web app needs permission to run docker, which is close to full control of
the machine, so run the web app as its own user and keep that user's other powers small. Inside the container the
learner's program and the judge share one user, so a determined learner can fake the verdict of their OWN
submission. They cannot reach anything else."""
import json
import logging
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import time

import executor

log = logging.getLogger(__name__)
HERE = os.path.dirname(os.path.abspath(__file__))
IMAGE_FILES = ['executor.py', 'judge.py', 'judge_worker.py', 'sandbox.py']


class SandboxUnavailable(executor.SlotTimeout):
    """Code cannot be run safely right now. It is a SlotTimeout so the API answers 503 with the message."""


# ---------------------------------------------------------------- settings

def _flag(name):
    return os.environ.get(name, '').strip().lower() in ('1', 'true', 'yes', 'on')


def mode():
    return os.environ.get('STUDYPATH_SANDBOX', 'local').strip().lower() or 'local'


def docker_argv():
    return [os.environ.get('STUDYPATH_DOCKER_BIN', 'docker')]


def image():
    return os.environ.get('STUDYPATH_JUDGE_IMAGE', 'studypath-judge')


def isolated():
    """True when code must be judged in a container. Raises SandboxUnavailable when running it would be unsafe."""
    m = mode()
    if m == 'docker':
        return True
    if m != 'local':
        raise SandboxUnavailable('Running code is switched off: STUDYPATH_SANDBOX must be "local" or "docker".')
    if _flag('STUDYPATH_PUBLIC') and not _flag('STUDYPATH_ALLOW_UNSAFE_LOCAL'):
        raise SandboxUnavailable('Running code is switched off on this server until its safe judge is set up.')
    return False


def docker_command(name):
    memory = os.environ.get('STUDYPATH_SANDBOX_MEMORY', '768m')
    return docker_argv() + [
        'run', '--rm', '-i', '--name', name,
        '--network', 'none',
        '--read-only', '--tmpfs', '/tmp:rw,nosuid,size=256m',
        '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges',
        '--user', '65534:65534',
        '--memory', memory, '--memory-swap', memory,
        '--cpus', os.environ.get('STUDYPATH_SANDBOX_CPUS', '1'),
        '--pids-limit', os.environ.get('STUDYPATH_SANDBOX_PIDS', '256'),
        '--ulimit', 'nofile=512:512', '--ulimit', 'core=0',
        '--init', image(),
    ]


def deadline_s(op, payload):
    """The longest one container may live: compile time plus every test at its limit."""
    per_test = payload.get('time_limit_ms', 2000) / 1000.0 + 1.5
    tests = len(payload.get('tests', [])) if op == 'judge' else 1
    return min(300.0, 40.0 + tests * per_test)


# ---------------------------------------------------------------- running

def _kill(name, proc):
    try:
        subprocess.run(docker_argv() + ['kill', name], capture_output=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        pass
    try:
        proc.kill()
        proc.communicate(timeout=5)
    except (OSError, subprocess.SubprocessError):
        pass


def _parse(out, err, code, token):
    for line in reversed(out.decode('utf-8', 'replace').splitlines()):
        if line.startswith(token + ' '):
            try:
                data = json.loads(line[len(token) + 1:])
            except ValueError:
                break
            if data.get('ok'):
                return data['result']
            import judge
            if data.get('kind') == 'bad_request':
                raise judge.BadRequest(data.get('error', 'Bad request'))
            if data.get('kind') == 'language':
                raise executor.LanguageUnavailable(data.get('error', 'That language is not available.'))
            break
    log.error('the judge container gave no usable answer (exit %s): %s', code, err.decode('utf-8', 'replace')[:400])
    raise SandboxUnavailable('The judge had a problem running your code. Please try again in a moment.')


def run(op, payload):
    """Do `op` ('judge', 'run_custom' or 'ping') in a fresh container and return its result."""
    token = secrets.token_hex(16)
    request = json.dumps(dict(payload, op=op, token=token)).encode('utf-8')
    name = 'sp-' + secrets.token_hex(8)
    with executor.slot():
        try:
            proc = subprocess.Popen(docker_command(name), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE)
        except OSError:
            log.exception('could not start the container command')
            raise SandboxUnavailable('The code judge is not available right now. Please try again later.')
        try:
            out, err = proc.communicate(request, timeout=deadline_s(op, payload))
        except subprocess.TimeoutExpired:
            _kill(name, proc)
            raise SandboxUnavailable('Judging took too long and was stopped. Look for an endless loop and try again.')
        except BaseException:
            _kill(name, proc)
            raise
    return _parse(out, err, proc.returncode, token)


# ---------------------------------------------------------------- commands for the person running the server

def build():
    """Build the judge image from a small temporary folder, so the project folder is never sent to Docker."""
    with tempfile.TemporaryDirectory() as d:
        for name in IMAGE_FILES:
            shutil.copy(os.path.join(HERE, name), os.path.join(d, name))
        shutil.copy(os.path.join(HERE, 'Dockerfile.judge'), os.path.join(d, 'Dockerfile'))
        return subprocess.call(docker_argv() + ['build', '-t', image(), d])


PROBES = [
    ('prints a result', 'Python', 'print("hi")', 'hi', lambda r: r['stdout'].strip() == 'hi'),
    ('runs as a normal user, not root', 'Python', 'import os\nprint(os.getuid())',
     '', lambda r: r['stdout'].strip().isdigit() and r['stdout'].strip() != '0'),
    ('cannot reach the network', 'Python',
     'import socket\nfor host in ("1.1.1.1", "8.8.8.8"):\n    try:\n        socket.create_connection((host, 53), timeout=2)\n'
     '        print("REACHED")\n    except OSError:\n        pass\nprint("blocked")',
     '', lambda r: r['stdout'].split() == ['blocked']),
    ('cannot change the program files', 'Python',
     'for p in ("/app/judge.py", "/etc/pwn", "/pwn"):\n    try:\n        open(p, "w").write("x")\n        print("WROTE", p)\n'
     '    except OSError:\n        pass\nprint("blocked")',
     '', lambda r: r['stdout'].split() == ['blocked']),
    ('has no secrets in its environment', 'Python',
     'import os\nprint(" ".join(k for k in os.environ if any(w in k.upper() for w in ("SECRET", "PASSWORD", "TOKEN", "DB_"))) or "none")',
     '', lambda r: r['stdout'].split() == ['none']),
    ('a fork bomb is contained', 'Python',
     'import os\nwhile True:\n    try:\n        os.fork()\n    except OSError:\n        pass',
     '', lambda r: r['status'] in ('timeout', 'runtime_error', 'memory', 'output_limit')),
    ('too much memory is stopped', 'Python', 'x = bytearray(3 * 1024 ** 3)\nprint(len(x))',
     '', lambda r: r['status'] != 'ok'),
    ('an endless loop times out', 'Python', 'while True:\n    pass', '', lambda r: r['status'] == 'timeout'),
    ('endless output is stopped', 'Python', 'while True:\n    print("x" * 1000)',
     '', lambda r: r['status'] in ('output_limit', 'timeout')),
]
LANGUAGE_PROBES = [
    ('C++', '#include <iostream>\nint main(){ std::cout << "hi" << std::endl; return 0; }\n'),
    ('Java', 'public class Main { public static void main(String[] a) { System.out.println("hi"); } }\n'),
    ('JavaScript', 'console.log("hi");\n'),
]


def selftest():
    """Check on this machine that the sandbox works and really holds. Returns 0 when everything passes."""
    import judge
    os.environ['STUDYPATH_SANDBOX'] = 'docker'
    failures = 0

    def report(ok, text, extra=''):
        nonlocal failures
        failures += 0 if ok else 1
        print(('PASS  ' if ok else 'FAIL  ') + text + (('   ' + extra) if extra and not ok else ''))

    try:
        info = run('ping', {})
    except Exception as e:
        print(f'FAIL  the container could not be started: {e}')
        print('      Is Docker running, is the image built (python sandbox.py build), and may this user run docker?')
        return 1
    report(all(info.get('languages', {}).values()), 'the image has Python, C++, Java and JavaScript', str(info.get('languages')))

    for name, language, code, stdin, check in PROBES:
        started = time.monotonic()
        try:
            r = judge.run_custom(language, code, stdin)
            report(bool(check(r)), name, f'got {r.get("status")}: {r.get("stdout", "")[:80]!r} {r.get("stderr", "")[:80]!r}')
        except Exception as e:
            report(False, name, f'raised {e}')
        if time.monotonic() - started > 60:
            report(False, name + ' (took far too long)')
    for language, code in LANGUAGE_PROBES:
        try:
            v = judge.judge(language, code, [{'input_text': '', 'expected_text': 'hi\n', 'is_public': True}])
            report(v['verdict'] == 'Accepted', f'{language} compiles and runs', v.get('message', '') + v.get('compile_output', ''))
        except Exception as e:
            report(False, f'{language} compiles and runs', f'raised {e}')
    try:
        left = subprocess.run(docker_argv() + ['ps', '-a', '--filter', 'name=sp-', '-q'], capture_output=True,
                              timeout=20).stdout.decode().split()
        report(not left, 'no containers are left behind', f'{len(left)} left')
    except (OSError, subprocess.SubprocessError) as e:
        report(False, 'no containers are left behind', str(e))
    print()
    print('The sandbox holds.' if not failures else f'{failures} check(s) failed. Do NOT open this server to the public yet.')
    return 0 if not failures else 1


def status():
    print(f'STUDYPATH_SANDBOX = {mode()}')
    print(f'STUDYPATH_PUBLIC  = {"on" if _flag("STUDYPATH_PUBLIC") else "off"}')
    print(f'image             = {image()}')
    print(f'container command = {" ".join(docker_argv())}   (found: {bool(shutil.which(docker_argv()[0]))})')
    try:
        print('code can run here = ' + ('yes, in a container' if isolated() else 'yes, locally (not isolated)'))
    except SandboxUnavailable as e:
        print(f'code can run here = no ({e})')
    return 0


def main(argv):
    commands = {'build': build, 'selftest': selftest, 'status': status}
    if len(argv) == 2 and argv[1] in commands:
        return commands[argv[1]]()
    print('Usage:  python sandbox.py build | selftest | status')
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
