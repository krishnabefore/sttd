"""More hidden tests for the 17 older problems that had only 2 to 4 tests.

Each entry is a list of test INPUTS. The expected output of every input is computed by running the problem's own
reference solution, exactly as for all other tests, so nothing here can disagree with the solution.

How it is used
  * problems_seed.py calls apply(PROBLEMS) when it loads, so a fresh database gets these tests.
  * A database that was filled earlier still holds the old tests. Add the new ones once with:
        python problems_more_tests.py
    It only adds inputs the problem does not have yet, so it is safe to run again."""
import random

_rng = random.Random(2024)


def _lru_big():
    ops = []
    for _ in range(2000):
        k = _rng.randint(0, 120)
        ops.append(f'GET {k}' if _rng.random() < 0.45 else f'PUT {k} {_rng.randint(-50, 50)}')
    ops.append('GET 0')
    return f'50 {len(ops)}\n' + '\n'.join(ops) + '\n'


def _confusion_big():
    n = 1000
    truth = [_rng.randint(0, 1) for _ in range(n)]
    pred = [t if _rng.random() < 0.8 else 1 - t for t in truth]
    return f'{n}\n{" ".join(map(str, truth))}\n{" ".join(map(str, pred))}\n'


def _knn_big():
    pts = [f'{_rng.randint(-50, 50)} {_rng.randint(-50, 50)} {_rng.randint(0, 3)}' for _ in range(300)]
    return '300 7 3 -4\n' + '\n'.join(pts) + '\n'


def _ols_big():
    pts = [f'{x} {2 * x + 3 + _rng.randint(-4, 4)}' for x in range(-100, 101)]
    return f'{len(pts)} 150\n' + '\n'.join(pts) + '\n'


def _moving_big():
    xs = [_rng.randint(-100, 100) for _ in range(1000)]
    return f'1000 7\n{" ".join(map(str, xs))}\n'


def _bucket_big():
    t, times = 0, []
    for _ in range(2000):
        t += _rng.choice([0, 0, 0, 1, 2])
        times.append(t)
    return f'2000 5 2\n{" ".join(map(str, times))}\n'


def _knapsack_big():
    items = [f'{_rng.randint(1, 400)} {_rng.randint(0, 1000)}' for _ in range(200)]
    return '200 5000\n' + '\n'.join(items) + '\n'


def _normalize_big():
    return '1000\n' + ' '.join(str(_rng.randint(-500, 500)) for _ in range(1000)) + '\n'


def _query_big():
    return '&'.join(f'k{_rng.randint(0, 150)}=v{_rng.randint(0, 9)}' for _ in range(500)) + '\n'


def _window_big():
    t, times = 0, []
    for _ in range(3000):
        t += _rng.choice([0, 0, 1, 1, 3])
        times.append(t)
    return f'3000 4 6\n{" ".join(map(str, times))}\n'


EXTRA = {
    'http-route-matcher': [
        '3\nlist /items\nitem /items/<id>\nnested /items/<id>/parts/<pid>\n4\n/items\n/items/5\n/items/5/parts/9\n/items/5/parts\n',
        '1\nhome /\n2\n/\n/x\n',
        '2\nany /a/<x>\nexact /a/b\n2\n/a/b\n/a/c\n',
        '1\nm /<a>/<b>/<c>\n2\n/1/2/3\n/1/2\n',
        '2\nusers /Users/<id>\nlow /users\n3\n/users\n/Users/1\n/USERS\n',
        '1\nx /only\n2\n/\n/only/more\n',
        '1\nslug /blog/<slug>\n2\n/blog/hello-world-2024\n/blog/\n',
    ],
    'json-path-lookup': [
        '{"a":1,"b":"two","c":null,"d":true}\n4\na\nb\nc\nd\n',
        '{"a":{"b":{"c":{"d":"deep"}}}}\n3\na.b.c.d\na.b.c.d.e\na.x.c.d\n',
        '{"n":0,"f":false,"x":-5}\n3\nn\nf\nx\n',
        '{"price":19.99,"qty":3}\n2\nprice\nqty\n',
        '{"a":{"b":1}}\n3\nb\na.b.c\na..b\n',
        '{"k":{"x":null}}\n2\nk.x\nk.y\n',
        '{"one":{"two":{"three":3}}}\n3\none.two.three\none.two.\nthree\n',
    ],
    'lru-cache-sim': [
        '1 6\nPUT 1 1\nPUT 2 2\nGET 1\nGET 2\nPUT 1 3\nGET 2\n',
        '2 7\nPUT 1 1\nPUT 2 2\nGET 1\nPUT 3 3\nGET 1\nGET 2\nGET 3\n',
        '2 6\nPUT 1 1\nPUT 2 2\nPUT 1 10\nPUT 3 3\nGET 1\nGET 2\n',
        '3 3\nGET 1\nGET 2\nGET 3\n',
        '5 6\nPUT 1 1\nPUT 2 2\nPUT 3 3\nGET 1\nGET 2\nGET 3\n',
        '2 4\nPUT 5 0\nGET 5\nPUT 5 -7\nGET 5\n',
        _lru_big(),
    ],
    'confusion-matrix-f1': [
        '5\n1 0 1 0 1\n1 0 1 0 1\n',
        '4\n1 0 1 0\n1 1 1 1\n',
        '5\n0 0 1 1 0\n1 1 0 0 1\n',
        '1\n1\n1\n',
        '1\n0\n1\n',
        '8\n1 0 0 0 0 0 0 0\n1 0 0 0 0 0 0 1\n',
        _confusion_big(),
    ],
    'gradient-descent-1d': [
        '1 -6 9 0 0.1 50\n',
        '3 -12 0 -5 0.1 300\n',
        '0.5 1 2 4 0.5 10\n',
        '2 0 0 1 0.25 1\n',
        '1 2 3 0 0.01 1000\n',
        '10 -5 1 2 0.05 20\n',
        '1 0 0 3 0.1 10000\n',
    ],
    'knn-classifier': [
        '4 4 0 0\n1 0 1\n0 1 2\n-1 0 1\n0 -1 2\n',
        '3 2 0 0\n1 0 5\n-1 0 6\n0 2 7\n',
        '1 1 3 3\n4 4 9\n',
        '6 5 0.5 0.5\n0 0 1\n1 1 2\n0 1 1\n1 0 3\n5 5 2\n-4 -4 3\n',
        '5 1 -2.5 -2.5\n-3 -3 8\n-2 -2 9\n0 0 4\n-5 -5 7\n3 3 6\n',
        '4 3 0 0\n2 0 10\n0 2 20\n-2 0 10\n0 -2 20\n',
        _knn_big(),
    ],
    'linear-regression-ols': [
        '3 4\n1 8\n2 6\n3 4\n',
        '3 7\n1 5\n2 5\n3 5\n',
        '2 3\n0 0\n1 1\n',
        '5 6\n1 2\n2 3\n3 5\n4 4\n5 6\n',
        '4 -1\n-3 -7\n-1 -3\n1 1\n3 5\n',
        '4 2.5\n0 1\n1 2\n2 2\n3 4\n',
        _ols_big(),
    ],
    'moving-average-filter': [
        '3 3\n3 6 9\n',
        '6 4\n-3 3 -3 3 -3 3\n',
        '4 2\n1.5 2.5 3.5 4.5\n',
        '1 1\n7\n',
        '3 2\n1 2 4\n',
        '8 3\n10 20 30 40 50 60 70 80\n',
        _moving_big(),
    ],
    'sigmoid-neuron': [
        '1 0\n50\n1\n',
        '1 0\n-50\n1\n',
        '2 3\n0 0\n5 5\n',
        '5 0.25\n1 -2 3 -4 5\n0.1 0.2 0.3 0.4 0.5\n',
        '1 -0.5\n1\n0.5\n',
        '3 0\n1 1 1\n1 1 1\n',
        '1 0\n500\n1\n',
        '1 0\n-500\n1\n',
    ],
    'softmax-probabilities': [
        '2 1\n1.0 3.0\n',
        '4 2\n5 5 5 5\n',
        '3 0\n-1 -2 -3\n',
        '3 2\n1000000 -1000000 0\n',
        '3 1\n10 0 5\n',
        '5 3\n0.5 1.5 -0.5 2.5 0\n',
        '2 0\n20 0\n',
    ],
    'token-bucket-limiter': [
        '6 3 1\n0 0 0 0 10 10\n',
        '5 1 1000\n0 1 2 3 4\n',
        '6 2 1\n5 5 5 5 5 5\n',
        '5 1 1\n0 1 2 3 4\n',
        '3 2 1\n0 0 1000000000\n',
        '7 3 1\n0 0 0 5 5 5 5\n',
        _bucket_big(),
    ],
    'all-subsets': [
        '5\n3 1 2 5 4\n',
        '3\n-3 -1 -2\n',
        '1\n-7\n',
        '6\n10 -5 3 0 8 2\n',
        '10\n1 2 3 4 5 6 7 8 9 10\n',
        '10\n-5 4 -3 2 -1 0 1 -2 3 -4\n',
        '3\n10 2 1\n',
    ],
    'knapsack-01': [
        '1 5\n5 0\n',
        '3 10\n5 10\n4 40\n6 30\n',
        '4 8\n2 3\n3 4\n4 5\n5 6\n',
        '3 100\n10 1\n20 2\n30 3\n',
        '2 5\n5 7\n5 7\n',
        '3 6\n4 5\n3 3\n3 3\n',
        _knapsack_big(),
        '5 1\n1 0\n1 5\n1 3\n1 9\n1 9\n',
    ],
    'minmax-normalizer': [
        '1\n42\n',
        '5\n-3 -1 -2 -5 -4\n',
        '3\n-1000000 0 1000000\n',
        '4\n0.25 0.5 0.75 1.0\n',
        '3\n2 2 3\n',
        '6\n9 1 8 2 7 3\n',
        _normalize_big(),
    ],
    'missing-value-imputer': [
        '4\nNA NA 5 NA\n',
        '6\nNA 1 2 3 4 NA\n',
        '5\n-3 NA -1 NA 7\n',
        '1\n9\n',
        '3\nNA NA 1.25\n',
        '7\n9 NA 1 NA 5 3 NA\n',
        '4\n1 NA 2 NA\n',
    ],
    'query-string-parser': [
        'a=1&a=2&a=3\n',
        'flag&k=v&flag2\n',
        'a=1&&b=2\n',
        'k=v=w=z\n',
        'B=1&a=2&b=3\n',
        'q=hello%20world&lang=en\n',
        _query_big(),
    ],
    'rate-limiter-window': [
        '6 2 5\n0 0 0 5 5 10\n',
        '4 1 3\n0 3 3 6\n',
        '5 5 1\n7 7 7 7 7\n',
        '5 2 1000000000\n1 2 3 4 5\n',
        '6 3 4\n1 2 3 4 5 6\n',
        _window_big(),
    ],
}


def apply(problems):
    """Append these inputs to the hidden tests of the matching problems. Returns how many tests were added."""
    added = 0
    for p in problems:
        extra = EXTRA.get(p.get('slug'))
        if not extra:
            continue
        known = set(p['public_tests']) | set(p['hidden_tests'])
        for text in extra:
            if text not in known:
                p['hidden_tests'].append(text)
                known.add(text)
                added += 1
    return added


def sync(query=None):
    """Add the new tests to a database that was filled earlier. Returns how many tests were added."""
    if query is None:
        from db import query
    from problems_seed import expected_output
    added = 0
    for slug, inputs in EXTRA.items():
        row = query('SELECT problem_id, solution_code FROM problems WHERE slug=%s', (slug,), one=True)
        if not row:
            continue
        have = {r['input_text'] for r in query('SELECT input_text FROM test_cases WHERE problem_id=%s', (row['problem_id'],))}
        top = query('SELECT MAX(ordinal) AS m FROM test_cases WHERE problem_id=%s', (row['problem_id'],), one=True)
        ordinal = (top['m'] or 0) if top else 0
        for text in inputs:
            if text in have:
                continue
            ordinal += 1
            query('INSERT INTO test_cases (problem_id, ordinal, is_public, input_text, expected_text) '
                  'VALUES (%s,%s,%s,%s,%s)',
                  (row['problem_id'], ordinal, 0, text, expected_output(row['solution_code'], text)), commit=True)
            added += 1
    return added


if __name__ == '__main__':
    print(f'Tests added: {sync()}')
