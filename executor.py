"""Code execution engine: compiles (when needed) and runs one program with limits.

Supported languages: Python, C++, Java, JavaScript (each needs its toolchain on PATH). inside a container or
a dedicated judge service (Docker with a locked-down user, gVisor, nsjail, Judge0, ...)."""
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass

LINUX = sys.platform.startswith('linux')
WINDOWS = os.name == 'nt'

MAX_OUTPUT_BYTES = 4 * 1024 * 1024      # more stdout than this is an "Output Limit Exceeded"
MAX_STDERR_CHARS = 4000
COMPILE_TIMEOUT_S = 25
POLL_INTERVAL_S = 0.003
MAX_PARALLEL_RUNS = max(1, int(os.getenv('MAX_CONCURRENT_RUNS', '4')))
SLOT_WAIT_S = 45

_slots = threading.BoundedSemaphore(MAX_PARALLEL_RUNS)


class LanguageUnavailable(Exception):
    """The compiler or interpreter for this language is not installed on the server."""


class SlotTimeout(Exception):
    """Too many runs are already in progress."""


@dataclass
class RunResult:
    status: str                 # ok | runtime_error | timeout | memory | output_limit
    stdout: str = ''
    stderr: str = ''
    exit_code: int = None
    signal: int = None
    time_ms: int = 0
    memory_mb: float = None     # None when the platform cannot measure it


@dataclass
class Prepared:
    language: str
    workdir: str
    ok: bool
    compile_output: str = ''
    run_cmd: list = None
    startup_allowance_s: float = 0.0


# ---------------------------------------------------------------- toolchains

def _tools_present(*names):
    return all(shutil.which(n) for n in names)


def available_languages():
    """{language: bool} for every language the app offers."""
    if os.environ.get('STUDYPATH_SANDBOX', '').strip().lower() == 'docker':
        return {'Python': True, 'C++': True, 'Java': True, 'JavaScript': True}   # the judge image has them all
    return {
        'Python': True,
        'C++': _tools_present('g++'),
        'Java': _tools_present('java', 'javac'),
        'JavaScript': _tools_present('node'),
    }


def _probe_network_isolation():
    """True if `unshare --net` works for an unprivileged user on this host."""
    if not LINUX or not shutil.which('unshare'):
        return False
    try:
        r = subprocess.run(['unshare', '--map-root-user', '--net', '--', 'true'],
                           capture_output=True, timeout=5)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


NETWORK_ISOLATED = _probe_network_isolation()

# Windows only: a crashing program (a C++ abort, an access violation) must not open an error
# dialog and wait for a click, or the judge would see it as an endless run. Child processes
# inherit this error mode.
EXTRA_STARTUP_S = 0.0
if WINDOWS:
    EXTRA_STARTUP_S = 0.8     # cold starts of node / java / freshly compiled programs can be slow
    try:
        import ctypes
        ctypes.windll.kernel32.SetErrorMode(0x0001 | 0x0002 | 0x8000)
    except Exception:
        pass


def sandbox_info():
    if os.environ.get('STUDYPATH_SANDBOX', '').strip().lower() == 'docker':
        return {'platform': 'docker', 'limits_enforced': True, 'memory_measured': True, 'network_isolated': True,
                'max_parallel_runs': MAX_PARALLEL_RUNS, 'mode': 'docker'}
    return {'platform': sys.platform, 'limits_enforced': LINUX,
            'memory_measured': LINUX, 'network_isolated': NETWORK_ISOLATED,
            'max_parallel_runs': MAX_PARALLEL_RUNS}


def _clean_env(workdir):
    env = {'PATH': os.environ.get('PATH', ''), 'HOME': workdir, 'TMPDIR': workdir,
           'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}
    if WINDOWS:
        for key in ('SYSTEMROOT', 'COMSPEC', 'PATHEXT', 'TEMP', 'TMP', 'WINDIR'):
            if key in os.environ:
                env[key] = os.environ[key]
    return env


def _scrub(text, workdir):
    text = (text or '').replace(workdir + os.sep, '').replace(workdir, '.')
    return text[:MAX_STDERR_CHARS * 2]


# ---------------------------------------------------------------- slots

class slot:
    """Context manager: at most MAX_PARALLEL_RUNS submissions execute at once."""

    def __enter__(self):
        if not _slots.acquire(timeout=SLOT_WAIT_S):
            raise SlotTimeout('The judge is busy right now. Please try again in a moment.')
        return self

    def __exit__(self, *exc):
        _slots.release()
        return False


# ---------------------------------------------------------------- preparing (compile)

def _java_class_name(code):
    m = re.search(r'public\s+(?:final\s+|abstract\s+)*class\s+([A-Za-z_]\w*)', code)
    return m.group(1) if m else 'Main'


def prepare(language, code):
    """Write the source into a fresh directory and compile it if the language needs that.
    Always call cleanup() on the result."""
    if not available_languages().get(language):
        raise LanguageUnavailable(f'{language} is not installed on this server.')
    workdir = tempfile.mkdtemp(prefix='sp_run_')
    env = _clean_env(workdir)
    exe = 'prog.exe' if WINDOWS else 'prog'

    if language == 'Python':
        src = os.path.join(workdir, 'main.py')
        _write(src, code)
        return Prepared(language, workdir, True, run_cmd=[sys.executable, '-I', '-X', 'utf8', src],
                        startup_allowance_s=0.15)
    if language == 'JavaScript':
        src = os.path.join(workdir, 'main.js')
        _write(src, code)
        return Prepared(language, workdir, True, run_cmd=['node', src], startup_allowance_s=0.25)

    if language == 'C++':
        src = os.path.join(workdir, 'main.cpp')
        _write(src, code)
        compile_cmd = ['g++', '-O2', '-std=c++17', '-pipe', '-o', os.path.join(workdir, exe), src]
        run_cmd = [os.path.join(workdir, exe)]
        allowance = 0.0
    else:  # Java
        cls = _java_class_name(code)
        src = os.path.join(workdir, cls + '.java')
        _write(src, code)
        compile_cmd = ['javac', '-encoding', 'UTF-8', '-d', workdir, src]
        run_cmd = ['java', '-XX:+UseSerialGC', '-Xshare:auto', '-Xss64m',
                   '-cp', workdir, cls]   # -Xmx is added per run, from the problem's limit
        allowance = 0.6

    try:
        cp = subprocess.run(compile_cmd, cwd=workdir, env=env, capture_output=True,
                            timeout=COMPILE_TIMEOUT_S, start_new_session=not WINDOWS)
    except subprocess.TimeoutExpired:
        return Prepared(language, workdir, False, 'Compilation took too long and was stopped.')
    out = (cp.stderr + cp.stdout).decode('utf-8', 'replace')
    if cp.returncode != 0:
        return Prepared(language, workdir, False, _scrub(out, workdir))
    return Prepared(language, workdir, True, _scrub(out, workdir), run_cmd, allowance)


def _write(path, text):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def cleanup(prepared):
    """Delete the run directory. On Windows a just-killed program can hold a file open for a
    moment, so try a few times."""
    for attempt in range(6):
        shutil.rmtree(prepared.workdir, ignore_errors=True)
        if not os.path.exists(prepared.workdir):
            return
        time.sleep(0.1 * (attempt + 1))


# ---------------------------------------------------------------- running

def run(prepared, stdin_text, time_limit_ms=2000, memory_limit_mb=256):
    """Run an already prepared program once. Never raises for a misbehaving program."""
    workdir = prepared.workdir
    in_path = os.path.join(workdir, '.stdin')
    out_path = os.path.join(workdir, '.stdout')
    err_path = os.path.join(workdir, '.stderr')
    with open(in_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(stdin_text)

    cmd = list(prepared.run_cmd)
    if prepared.language == 'Java':
        cmd.insert(1, f'-Xmx{int(memory_limit_mb)}m')
    elif prepared.language == 'JavaScript':
        cmd.insert(1, f'--max-old-space-size={int(memory_limit_mb)}')
    if LINUX and NETWORK_ISOLATED:
        cmd = ['unshare', '--map-root-user', '--net', '--'] + cmd

    wall_limit = time_limit_ms / 1000.0 + prepared.startup_allowance_s + EXTRA_STARTUP_S
    env = _clean_env(workdir)
    if LINUX:
        result = _run_linux(cmd, workdir, in_path, out_path, err_path, env, wall_limit,
                            prepared.language, memory_limit_mb)
    else:
        result = _run_portable(cmd, workdir, in_path, out_path, err_path, env, wall_limit)
    for p in (in_path, out_path, err_path):
        try:
            os.remove(p)
        except OSError:
            pass
    return result


def _read_capped(path, cap):
    try:
        with open(path, 'rb') as f:
            data = f.read(cap + 1)
    except OSError:
        return '', False
    return data[:cap].decode('utf-8', 'replace'), len(data) > cap


def _read_mem_kb(pid):
    """(current resident, peak resident) in kB from /proc, or (0, 0)."""
    rss = hwm = 0
    try:
        with open(f'/proc/{pid}/status') as f:
            for line in f:
                if line.startswith('VmRSS:'):
                    rss = int(line.split()[1])
                elif line.startswith('VmHWM:'):
                    hwm = int(line.split()[1])
    except (OSError, ValueError, IndexError):
        pass
    return rss, hwm


def _apply_limits(pid, language, memory_limit_mb, wall_limit):
    import resource
    cpu = int(math.ceil(wall_limit)) + 1
    plans = [(resource.RLIMIT_CPU, (cpu, cpu + 1)),
             (resource.RLIMIT_FSIZE, (MAX_OUTPUT_BYTES * 2, MAX_OUTPUT_BYTES * 2)),
             (resource.RLIMIT_CORE, (0, 0))]
    if language in ('Python', 'C++'):
        cap = (int(memory_limit_mb) * 2 + 256) * 1024 * 1024
        plans.append((resource.RLIMIT_AS, (cap, cap)))
    if language == 'C++':
        stack = 128 * 1024 * 1024
        plans.append((resource.RLIMIT_STACK, (stack, stack)))
    for res, lim in plans:
        try:
            resource.prlimit(pid, res, lim)
        except (OSError, ValueError, AttributeError):
            pass


def _kill_group(pid):
    try:
        os.killpg(pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError):
        pass


def _run_linux(cmd, workdir, in_path, out_path, err_path, env, wall_limit, language, memory_limit_mb):
    with open(in_path, 'rb') as fin, open(out_path, 'wb') as fout, open(err_path, 'wb') as ferr:
        try:
            proc = subprocess.Popen(cmd, stdin=fin, stdout=fout, stderr=ferr, cwd=workdir, env=env,
                                    start_new_session=True, close_fds=True)
        except OSError as e:
            return RunResult('runtime_error', stderr=f'Could not start the program: {e}')
    pid = proc.pid
    _apply_limits(pid, language, memory_limit_mb, wall_limit)

    start = time.monotonic()
    peak_kb, killed = 0, None
    status = None
    while True:
        try:
            done_pid, status, _ = os.wait4(pid, os.WNOHANG)
        except ChildProcessError:
            done_pid, status = pid, 0
        if done_pid:
            break
        rss, hwm = _read_mem_kb(pid)
        peak_kb = max(peak_kb, hwm, rss)
        if peak_kb / 1024.0 > memory_limit_mb:
            killed = 'memory'
        elif time.monotonic() - start > wall_limit:
            killed = 'timeout'
        if killed:
            _kill_group(pid)
            try:
                _, status, _ = os.wait4(pid, 0)
            except ChildProcessError:
                status = 0
            break
        time.sleep(POLL_INTERVAL_S)
    elapsed_ms = int((time.monotonic() - start) * 1000)
    proc.returncode = 0           # we reaped it ourselves; keeps subprocess quiet
    _kill_group(pid)              # stragglers the program may have left behind

    stdout, too_big = _read_capped(out_path, MAX_OUTPUT_BYTES)
    stderr, _ = _read_capped(err_path, MAX_STDERR_CHARS)
    memory_mb = round(peak_kb / 1024.0, 1) if peak_kb else None
    base = dict(stdout=stdout, stderr=stderr, time_ms=elapsed_ms, memory_mb=memory_mb)

    if killed:
        return RunResult(killed, **base)
    if os.WIFSIGNALED(status):
        sig = os.WTERMSIG(status)
        if sig == signal.SIGXCPU:
            return RunResult('timeout', signal=sig, **base)
        if sig == signal.SIGXFSZ:
            return RunResult('output_limit', signal=sig, **base)
        return RunResult('runtime_error', signal=sig, **base)
    code = os.WEXITSTATUS(status)
    if too_big:
        return RunResult('output_limit', exit_code=code, **base)
    if code != 0:
        if re.search(r'MemoryError|bad_alloc|OutOfMemoryError|heap out of memory', stderr):
            return RunResult('memory', exit_code=code, **base)
        return RunResult('runtime_error', exit_code=code, **base)
    return RunResult('ok', exit_code=0, **base)


def _run_portable(cmd, workdir, in_path, out_path, err_path, env, wall_limit):
    """Windows / macOS: time limit and output cap only (memory is not measured)."""
    start = time.monotonic()
    killed = None
    code = None
    with open(in_path, 'rb') as fin, open(out_path, 'wb') as fout, open(err_path, 'wb') as ferr:
        try:
                        proc = subprocess.Popen(cmd, stdin=fin, stdout=fout, stderr=ferr, cwd=workdir, env=env,
                                    creationflags=0x08000000 if WINDOWS else 0)   # CREATE_NO_WINDOW
        except OSError as e:
            return RunResult('runtime_error', stderr=f'Could not start the program: {e}')
        while True:
            try:
                code = proc.wait(timeout=0.05)
                break
            except subprocess.TimeoutExpired:
                pass
            if time.monotonic() - start > wall_limit:
                killed = 'timeout'
            else:
                try:
                    if os.path.getsize(out_path) > MAX_OUTPUT_BYTES * 2:
                        killed = 'output_limit'
                except OSError:
                    pass
            if killed:
                proc.kill()
                proc.wait()
                break
    elapsed_ms = int((time.monotonic() - start) * 1000)
    stdout, too_big = _read_capped(out_path, MAX_OUTPUT_BYTES)
    stderr, _ = _read_capped(err_path, MAX_STDERR_CHARS)
    stdout, stderr = stdout.replace('\r\n', '\n'), stderr.replace('\r\n', '\n')
    base = dict(stdout=stdout, stderr=stderr, time_ms=elapsed_ms, memory_mb=None)
    if killed:
        return RunResult(killed, **base)
    if too_big:
        return RunResult('output_limit', exit_code=code, **base)
    if code != 0:
        return RunResult('runtime_error', exit_code=code, **base)
    return RunResult('ok', exit_code=0, **base)