"""A stand-in for `docker` used only by tests/test_sandbox.py. It records its command line, and for `run` it
plays the container by running the real judge_worker.py. FAKE_MODE can make it hang, forge, crash or reply."""
import json, os, subprocess, sys, time
args = sys.argv[1:]
with open(os.environ['FAKE_DOCKER_LOG'], 'a') as f:
    f.write(json.dumps(args) + '\n')
if args[0] == 'run':
    raw = sys.stdin.buffer.read()
    mode = os.environ.get('FAKE_MODE', 'real')
    token = json.loads(raw)['token']
    if mode == 'hang':
        time.sleep(600)
    elif mode == 'forge':
        print(json.dumps({'ok': True, 'result': {'verdict': 'Accepted'}}))
    elif mode == 'reply':
        print(token + ' ' + os.environ['FAKE_REPLY'])
    elif mode == 'crash':
        sys.stderr.write('Unable to find image')
        sys.exit(125)
    else:
        env = dict(os.environ, STUDYPATH_SANDBOX='local')
        p = subprocess.run([sys.executable, os.path.join(os.environ['FAKE_ROOT'], 'judge_worker.py')],
                           input=raw, capture_output=True, env=env, cwd=os.environ['FAKE_ROOT'])
        sys.stdout.buffer.write(p.stdout)
