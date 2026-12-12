"""Vercel serves files from public/ on its own network, which is faster than going through Python.
This keeps public/static an exact copy of static/, so the addresses (/static/css/...) stay the same.

  python sync_public.py            copy static/ to public/static/
  python sync_public.py --check    only report differences (the tests run this)

Run it after you change anything in static/, then commit public/ with the rest."""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'static')
DST = os.path.join(HERE, 'public', 'static')


def _files(root):
    found = {}
    for folder, _dirs, names in os.walk(root):
        for name in names:
            path = os.path.join(folder, name)
            found[os.path.relpath(path, root).replace(os.sep, '/')] = path
    return found


def differences():
    """Names that are missing, extra or different in public/static compared with static."""
    a, b = _files(SRC), _files(DST) if os.path.isdir(DST) else {}
    bad = []
    for name in sorted(set(a) | set(b)):
        if name not in b:
            bad.append('missing in public/static: ' + name)
        elif name not in a:
            bad.append('not in static anymore: ' + name)
        else:
            with open(a[name], 'rb') as f1, open(b[name], 'rb') as f2:
                if f1.read() != f2.read():
                    bad.append('changed: ' + name)
    return bad


def sync():
    if os.path.isdir(DST):
        shutil.rmtree(DST)
    shutil.copytree(SRC, DST)


if __name__ == '__main__':
    if '--check' in sys.argv:
        problems = differences()
        for line in problems:
            print(line)
        raise SystemExit(1 if problems else 0)
    sync()
    print('public/static now matches static (%d files)' % len(_files(DST)))
