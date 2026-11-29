"""Web Development (9 problems) and Machine Learning (9 problems) coding problems (18 new)."""

PROBLEMS_WEB_ML = [
    # ================================================================ Web Development (9)
    # ---- Topic 14: html-css-dom (3)
    {
        'topic_slug': 'html-css-dom',
        'slug': 'html-tag-validator',
        'title': 'HTML Tag Nesting Validator',
        'difficulty': 'Easy',
        'pattern': 'Tag Stack',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Atlassian', 'Zoho'],
        'placements': {'interest': (2, 1, 3), 'exam': (5, 2, 13)},
        'statement': 'Given a sequence of N simplified HTML tags (one per line, such as `<div>`, `</div>`, `<p>`, `</p>`, or void tag `<br>` / `<img>` / `<hr>`), print `VALID` if all non-void tags open and close in proper nested order, and `INVALID` otherwise. Void tags (`<br>`, `<img>`, `<hr>`) do not need a closing tag.',
        'input_format': 'First line: N. Next N lines: one tag token per line.',
        'output_format': '`VALID` or `INVALID`.',
        'constraints': ['1 <= N <= 10000'],
        'examples': [
            {'input': '5\n<div>\n<p>\n<br>\n</p>\n</div>\n', 'output': 'VALID\n', 'explanation': 'Properly nested; <br> is void.'},
            {'input': '4\n<div>\n<p>\n</div>\n</p>\n', 'output': 'INVALID\n', 'explanation': 'Mismatched closing tag </div> while <p> is open.'},
        ],
        'hints': ['Skip void tags (`br`, `img`, `hr`). Push opening tag names onto a stack and match closing `</name>` against the stack top.'],
        'discussion': ['How do real HTML5 parsers handle unclosed tags like `<p>` differently from strict XML parsers?'],
        'editorial': 'Validate tag nesting with a stack while ignoring void elements.\n\nTime: O(N). Space: O(N).',
        'solution': (
            'import sys\n'
            'lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]\n'
            'n = int(lines[0]); void = {"br", "img", "hr"}; st = []; ok = True\n'
            'for tag in lines[1:1 + n]:\n'
            '    if tag.startswith("</"):\n'
            '        name = tag[2:-1]\n'
            '        if not st or st.pop() != name: ok = False; break\n'
            '    else:\n'
            '        name = tag[1:-1]\n'
            '        if name not in void: st.append(name)\n'
            'print("VALID" if ok and not st else "INVALID")\n'
        ),
        'public_tests': ['5\n<div>\n<p>\n<br>\n</p>\n</div>\n', '4\n<div>\n<p>\n</div>\n</p>\n'],
        'hidden_tests': ['1\n<img>\n', '1\n</div>\n', '2\n<section>\n<article>\n', '4\n<ul>\n<li>\n</li>\n</ul>\n'],
    },
    {
        'topic_slug': 'html-css-dom',
        'slug': 'css-specificity-compare',
        'title': 'CSS Selector Specificity Comparator',
        'difficulty': 'Easy',
        'pattern': 'Token Parsing & Tuples',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Razorpay', 'BrowserStack'],
        'placements': {'interest': (2, 1, 4)},
        'statement': 'Given two space-free CSS selector strings S1 and S2 composed of tag names (`div`), classes (`.btn`), and IDs (`#nav`) concatenated or space-separated on separate lines, compute each selector’s specificity `(ids, classes, tags)` and print `FIRST`, `SECOND`, or `TIE`.',
        'input_format': 'Line 1: selector S1. Line 2: selector S2.',
        'output_format': '`FIRST`, `SECOND`, or `TIE`.',
        'constraints': ['Each token has at most 50 simple parts, no combinators other than spaces.'],
        'examples': [
            {'input': '#header nav a\ndiv.card.active p\n', 'output': 'FIRST\n', 'explanation': '(1,0,2) beats (0,2,2).'},
        ],
        'hints': ['For each whitespace-separated compound selector, split by `#` and `.` (or scan `#name`, `.name`, `tag`) to count IDs, classes, and optional leading tag.'],
        'discussion': ['Why does `10` classes `(0,10,0)` still lose to `1` ID `(1,0,0)`?'],
        'editorial': 'Count (#id, .class, tag) tuples and compare lexicographically.\n\nTime: O(|S1| + |S2|). Space: O(1).',
        'solution': (
            'import re, sys\n'
            'def spec(sel):\n'
            '    ids = classes = tags = 0\n'
            '    for part in sel.split():\n'
            '        if re.match(r"^[a-zA-Z]", part): tags += 1\n'
            '        ids += part.count("#")\n'
            '        classes += part.count(".")\n'
            '    return (ids, classes, tags)\n'
            'lines = sys.stdin.read().splitlines()\n'
            'a, b = spec(lines[0]), spec(lines[1])\n'
            'print("FIRST" if a > b else ("SECOND" if b > a else "TIE"))\n'
        ),
        'public_tests': ['#header nav a\ndiv.card.active p\n', 'div.box\n.box div\n'],
        'hidden_tests': ['p\n#main\n', '.a.b.c\n#x\n', 'ul li a\ndiv p span\n'],
    },
    {
        'topic_slug': 'html-css-dom',
        'slug': 'query-string-parser',
        'title': 'URL Query String Parser',
        'difficulty': 'Easy',
        'pattern': 'String Parsing & Sorting',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Postman', 'Freshworks'],
        'placements': {'interest': (2, 2, 5)},
        'statement': 'Given a URL query string (without `?`) of `key=value` pairs separated by `&`, keep the **last** value seen for each key (if a key appears without `=`, its value is `empty`). Print `key: value` sorted alphabetically by key, or `NONE` if the input is empty.',
        'input_format': 'One line containing the query string.',
        'output_format': 'Sorted `key: value` lines, or `NONE`.',
        'constraints': ['0 <= |S| <= 10000'],
        'examples': [
            {'input': 'page=2&sort=asc&page=3&debug\n', 'output': 'debug: empty\npage: 3\nsort: asc\n', 'explanation': 'Later page=3 overrides page=2.'},
        ],
        'hints': ['Split on `&`, then `split("=", 1)` so `=` inside values is preserved.'],
        'discussion': ['Why use `split("=", 1)` instead of `split("=")`?'],
        'editorial': 'Parse pairs into a dict so later keys overwrite earlier ones, then sort keys.\n\nTime: O(K log K). Space: O(N).',
        'solution': (
            'import sys\n'
            's = sys.stdin.readline().strip()\n'
            'if not s:\n    print("NONE")\nelse:\n'
            '    d = {}\n'
            '    for item in s.split("&"):\n'
            '        if not item: continue\n'
            '        if "=" in item:\n            k, v = item.split("=", 1); d[k] = v\n'
            '        else:\n            d[item] = "empty"\n'
            '    for k in sorted(d): print(f"{k}: {d[k]}")\n'
        ),
        'public_tests': ['page=2&sort=asc&page=3&debug\n', '\n'],
        'hidden_tests': ['token=a=b&x=1\n', 'z=9&a=1&m=5\n'],
    },

    # ---- Topic 15: javascript-async-state (3)
    {
        'topic_slug': 'javascript-async-state',
        'slug': 'rate-limiter-window',
        'title': 'Sliding Window API Rate Limiter',
        'difficulty': 'Medium',
        'pattern': 'Queue / Sliding Window',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Stripe', 'Cloudflare', 'Uber'],
        'placements': {'interest': (3, 1, 1), 'interview': (3, 2, 5)},
        'statement': 'You are building a rate limiter that allows at most K requests in any half-open window `(t - W, t]` (i.e., timestamps `<= t - W` have expired). Given K, W, and N non-decreasing request timestamps, output `ALLOW` or `BLOCK` for each request. Blocked requests are **not** recorded in the window.',
        'input_format': 'First line: N, K, W. Second line: N non-decreasing integer timestamps.',
        'output_format': 'N lines, each `ALLOW` or `BLOCK`.',
        'constraints': ['1 <= N <= 100000', '1 <= K <= N', '1 <= W <= 10^9'],
        'examples': [
            {'input': '5 2 10\n1 3 8 11 12\n', 'output': 'ALLOW\nALLOW\nBLOCK\nALLOW\nBLOCK\n', 'explanation': 'At t=11, t=1 expired (11-10=1), leaving {3} so 11 is allowed; at t=12, {3,11} fills K=2 so 12 is blocked.'},
        ],
        'hints': ['Keep a deque of accepted timestamps; evict from the front while `q[0] <= t - W`.'],
        'discussion': ['Why should blocked requests NOT be pushed into the deque?'],
        'editorial': 'Evict expired timestamps from a FIFO queue and check `len(q) < K`.\n\nTime: O(N). Space: O(K).',
        'solution': (
            'import sys\nfrom collections import deque\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, k, w = data[0], data[1], data[2]\n'
            'q = deque(); out = []\n'
            'for t in data[3:3 + n]:\n'
            '    while q and q[0] <= t - w: q.popleft()\n'
            '    if len(q) < k: q.append(t); out.append("ALLOW")\n'
            '    else: out.append("BLOCK")\n'
            'print("\\n".join(out))\n'
        ),
        'public_tests': ['5 2 10\n1 3 8 11 12\n', '3 1 5\n0 5 6\n'],
        'hidden_tests': ['4 2 1\n10 10 10 11\n', '1 1 100\n50\n'],
    },
    {
        'topic_slug': 'javascript-async-state',
        'slug': 'json-path-lookup',
        'title': 'Nested JSON Dot-Path Lookup',
        'difficulty': 'Easy',
        'pattern': 'JSON & Safe Traversal',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Postman', 'Swiggy'],
        'placements': {'interest': (2, 1, 6)},
        'statement': 'Given a single-line JSON object on line 1 and Q dot-separated key paths (like `user.profile.name`), print the stringified value at each path, or `MISSING` if any key along the path is absent or not inside a JSON object.',
        'input_format': 'Line 1: valid JSON object. Line 2: integer Q. Next Q lines: dot-separated key paths.',
        'output_format': 'Q lines with the found value (`true`/`false`/`null` lowercase for JSON booleans/null) or `MISSING`.',
        'constraints': ['1 <= Q <= 100'],
        'examples': [
            {'input': '{"user":{"name":"Aarav","age":20}}\n2\nuser.name\nuser.email\n', 'output': 'Aarav\nMISSING\n', 'explanation': 'user.name exists; user.email does not.'},
        ],
        'hints': ['Parse with `json.loads`, then walk each segment checking `isinstance(cur, dict) and seg in cur`.'],
        'discussion': ['How does optional chaining (`obj?.user?.name`) simplify this in JavaScript?'],
        'editorial': 'Walk nested dictionaries safely step-by-step.\n\nTime: O(Q * depth). Space: O(|JSON|).',
        'solution': (
            'import json, sys\n'
            'lines = sys.stdin.read().splitlines()\n'
            'obj = json.loads(lines[0])\n'
            'q = int(lines[1])\n'
            'for p in lines[2:2 + q]:\n'
            '    cur = obj; ok = True\n'
            '    for part in p.split("."):\n'
            '        if isinstance(cur, dict) and part in cur: cur = cur[part]\n'
            '        else: ok = False; break\n'
            '    if not ok: print("MISSING")\n'
            '    elif isinstance(cur, str): print(cur)\n'
            '    else: print(json.dumps(cur))\n'
        ),
        'public_tests': ['{"user":{"name":"Aarav","age":20}}\n2\nuser.name\nuser.email\n'],
        'hidden_tests': ['{"a":{"b":{"c":false}}}\n3\na.b.c\na.b.c.d\na.b\n'],
    },
    {
        'topic_slug': 'javascript-async-state',
        'slug': 'semver-compare',
        'title': 'Semantic Version Comparator',
        'difficulty': 'Easy',
        'pattern': 'Version Parsing',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Vercel', 'npm / GitHub'],
        'placements': {'interest': (2, 2, 7)},
        'statement': 'Given two dot-separated version strings `V1` and `V2` (e.g. `1.01` and `1.001.0`, ignoring leading zeroes and missing trailing `.0` parts), print `-1` if `V1 < V2`, `1` if `V1 > V2`, or `0` if equal.',
        'input_format': 'Line 1: V1. Line 2: V2.',
        'output_format': '`-1`, `1`, or `0`.',
        'constraints': ['Each version has 1 to 100 numeric parts.'],
        'examples': [
            {'input': '1.01\n1.001.0\n', 'output': '0\n', 'explanation': 'Both represent [1, 1, 0].'},
            {'input': '1.2\n1.10\n', 'output': '-1\n', 'explanation': '2 < 10.'},
        ],
        'hints': ['Split by `.`, convert parts to `int`, pad the shorter list with `0`s, and compare element-by-element.'],
        'discussion': ['Why does naive string comparison wrongly say `"1.10" < "1.2"`?'],
        'editorial': 'Parse numeric segments, zero-pad shorter version, and compare tuples.\n\nTime: O(N + M). Space: O(N + M).',
        'solution': (
            'import sys\n'
            'lines = sys.stdin.read().splitlines()\n'
            'a = [int(x) for x in lines[0].strip().split(".")]\n'
            'b = [int(x) for x in lines[1].strip().split(".")]\n'
            'm = max(len(a), len(b))\n'
            'a += [0] * (m - len(a)); b += [0] * (m - len(b))\n'
            'print(-1 if a < b else (1 if a > b else 0))\n'
        ),
        'public_tests': ['1.01\n1.001.0\n', '1.2\n1.10\n'],
        'hidden_tests': ['2.0.0\n1.99.99\n', '0.1\n0.0.1\n', '3.0\n3\n'],
    },

    # ---- Topic 16: backend-http-flask (3)
    {
        'topic_slug': 'backend-http-flask',
        'slug': 'http-route-matcher',
        'title': 'REST URL Route Matcher',
        'difficulty': 'Medium',
        'pattern': 'Segment Matching',
        'est_minutes': 25,
        'levels': ['Intermediate'],
        'companies': ['Postman', 'Cloudflare'],
        'placements': {'interest': (3, 1, 2)},
        'statement': 'Given R route templates (each with a handler name and a path pattern like `/users/<id>/posts`) and Q incoming paths, match each incoming path against the first matching route template. Print `<handler> <param1=val1 ...>` (or just `<handler>` if no params), or `404` if no route matches.',
        'input_format': 'Line 1: R. Next R lines: `<handler> <pattern>`. Next line: Q. Next Q lines: incoming paths.',
        'output_format': 'Q lines: matched handler (with `key=val` parameters in pattern order) or `404`.',
        'constraints': ['1 <= R, Q <= 100'],
        'examples': [
            {'input': '2\nuser_detail /users/<id>\nhome /\n2\n/users/42\n/unknown\n', 'output': 'user_detail id=42\n404\n', 'explanation': 'First matches /users/<id> with id=42; second has no route.'},
        ],
        'hints': ['Split both template and request path on `/`, verify equal segment count, and treat `<name>` segments as wildcards capturing `name=seg`.'],
        'discussion': ['Why do web frameworks check exact static routes before parameterized routes?'],
        'editorial': 'Match paths segment-by-segment against registered route patterns.\n\nTime: O(Q * R * segments). Space: O(R).',
        'solution': (
            'import sys\n'
            'lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]\n'
            'r = int(lines[0]); routes = []\n'
            'for i in range(1, 1 + r):\n'
            '    name, pat = lines[i].split()\n'
            '    routes.append((name, pat.strip("/").split("/")))\n'
            'q = int(lines[1 + r])\n'
            'for p in lines[2 + r:2 + r + q]:\n'
            '    segs = p.strip("/").split("/"); matched = None\n'
            '    for name, pat_segs in routes:\n'
            '        if len(segs) != len(pat_segs): continue\n'
            '        params = []; ok = True\n'
            '        for ps, s in zip(pat_segs, segs):\n'
            '            if ps.startswith("<") and ps.endswith(">"):\n'
            '                if not s: ok = False; break\n'
            '                params.append(f"{ps[1:-1]}={s}")\n'
            '            elif ps != s: ok = False; break\n'
            '        if ok:\n'
            '            matched = name + (" " + " ".join(params) if params else ""); break\n'
            '    print(matched or "404")\n'
        ),
        'public_tests': ['2\nuser_detail /users/<id>\nhome /\n2\n/users/42\n/unknown\n'],
        'hidden_tests': ['2\npost /u/<uid>/p/<pid>\nroot /\n3\n/\n/u/7/p/99\n/u/7/p\n'],
    },
    {
        'topic_slug': 'backend-http-flask',
        'slug': 'lru-cache-sim',
        'title': 'LRU Cache Simulator',
        'difficulty': 'Medium',
        'pattern': 'Hash Map + Ordered List',
        'est_minutes': 30,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Meta', 'Google', 'Microsoft'],
        'placements': {'interview': (1, 2, 11), 'interest': (3, 1, 3)},
        'statement': 'Simulate an LRU Cache with capacity C over N operations: `PUT k v` inserts/updates key `k` with value `v` (evicting the least recently used key if full), and `GET k` prints the value of `k` (or `-1` if absent) and marks `k` as most recently used.',
        'input_format': 'First line: C and N. Next N lines: `PUT k v` or `GET k`.',
        'output_format': 'One integer per `GET` operation.',
        'constraints': ['1 <= C <= 5000', '1 <= N <= 50000'],
        'examples': [
            {'input': '2 6\nPUT 1 10\nPUT 2 20\nGET 1\nPUT 3 30\nGET 2\nGET 3\n', 'output': '10\n-1\n30\n', 'explanation': 'GET 1 refreshes 1, so PUT 3 evicts 2.'},
        ],
        'hints': ['Use OrderedDict (`move_to_end` and `popitem(last=False)`) or a Hash Map + Doubly Linked List.'],
        'discussion': ['Why does `PUT` on an existing key also refresh its recency?'],
        'editorial': 'OrderedDict maintains O(1) recency order and eviction.\n\nTime: O(1) per op. Space: O(C).',
        'solution': (
            'import sys\nfrom collections import OrderedDict\n'
            'lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]\n'
            'cap, n = map(int, lines[0].split())\n'
            'cache = OrderedDict()\n'
            'out = []\n'
            'for line in lines[1:1 + n]:\n'
            '    parts = line.split()\n'
            '    if parts[0] == "GET":\n'
            '        k = int(parts[1])\n'
            '        if k not in cache: out.append("-1")\n'
            '        else: cache.move_to_end(k); out.append(str(cache[k]))\n'
            '    else:\n'
            '        k, v = int(parts[1]), int(parts[2])\n'
            '        if k in cache: cache.move_to_end(k)\n'
            '        cache[k] = v\n'
            '        if len(cache) > cap: cache.popitem(last=False)\n'
            'print("\\n".join(out))\n'
        ),
        'public_tests': ['2 6\nPUT 1 10\nPUT 2 20\nGET 1\nPUT 3 30\nGET 2\nGET 3\n'],
        'hidden_tests': ['1 5\nPUT 1 5\nPUT 1 9\nGET 1\nPUT 2 3\nGET 1\n'],
    },
    {
        'topic_slug': 'backend-http-flask',
        'slug': 'token-bucket-limiter',
        'title': 'Token Bucket Request Limiter',
        'difficulty': 'Medium',
        'pattern': 'Stateful Simulation',
        'est_minutes': 25,
        'levels': ['Intermediate'],
        'companies': ['Stripe', 'Razorpay'],
        'placements': {'interest': (3, 2, 4)},
        'statement': 'A backend API protects an endpoint with a Token Bucket of capacity `C` (initially full with `C` tokens at `t = 0`), refilling at `R` tokens per second (capped at `C`). Given N requests at non-decreasing integer timestamps `t_i`, each costing 1 token: print `200` if at least 1 whole token is available (consume 1) or `429` otherwise.',
        'input_format': 'First line: N, C, R. Second line: N non-decreasing integer timestamps.',
        'output_format': 'N lines, each `200` or `429`.',
        'constraints': ['1 <= N <= 50000', '1 <= C, R <= 1000'],
        'examples': [
            {'input': '5 2 1\n0 0 0 1 2\n', 'output': '200\n200\n429\n200\n200\n', 'explanation': 'At t=0 bucket has 2 tokens: 2 allowed, 3rd blocked; at t=1 and t=2, 1 token refills each second.'},
        ],
        'hints': ['Compute `tokens = min(C, tokens + (t - prev_t) * R)` before checking `tokens >= 1`.'],
        'discussion': ['Compare Token Bucket burstiness vs Sliding Window strictness.'],
        'editorial': 'Track elapsed seconds since last timestamp, refill up to cap C, and consume 1 token when available.\n\nTime: O(N). Space: O(1).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, cap, rate = data[0], data[1], data[2]\n'
            'tokens, prev = cap, 0\n'
            'out = []\n'
            'for t in data[3:3 + n]:\n'
            '    tokens = min(cap, tokens + (t - prev) * rate)\n'
            '    prev = t\n'
            '    if tokens >= 1: tokens -= 1; out.append("200")\n'
            '    else: out.append("429")\n'
            'print("\\n".join(out))\n'
        ),
        'public_tests': ['5 2 1\n0 0 0 1 2\n'],
        'hidden_tests': ['4 3 2\n0 0 0 0\n', '3 5 1\n10 10 10\n'],
    },

    # ================================================================ Machine Learning (9)
    # ---- Topic 17: python-data-wrangling (3)
    {
        'topic_slug': 'python-data-wrangling',
        'slug': 'minmax-normalizer',
        'title': 'Min-Max & Z-Score Feature Scaler',
        'difficulty': 'Easy',
        'pattern': 'Numerical Preprocessing',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Fractal', 'Mu Sigma'],
        'placements': {'interest': (2, 1, 8)},
        'statement': 'Given N floating-point values of a feature column, compute the Min-Max scaled values `(x - min) / (max - min)` (or `0.0000` if `max == min`). Print all N scaled values formatted to 4 decimal places.',
        'input_format': 'First line: N. Second line: N numbers.',
        'output_format': 'N space-separated values formatted to 4 decimal places.',
        'constraints': ['1 <= N <= 50000'],
        'examples': [
            {'input': '4\n10 20 30 50\n', 'output': '0.0000 0.2500 0.5000 1.0000\n', 'explanation': 'min=10, max=50, span=40.'},
        ],
        'hints': ['Compute lo = min(xs) and hi = max(xs) first, and handle hi == lo before dividing.'],
        'discussion': ['When would you prefer Z-score standardization over Min-Max scaling?'],
        'editorial': 'Compute min and max in O(N), then normalize each element.\n\nTime: O(N). Space: O(N).',
        'solution': (
            'import sys\n'
            'data = list(map(float, sys.stdin.read().split()))\n'
            'n = int(data[0]); xs = data[1:1 + n]\n'
            'lo, hi = min(xs), max(xs); span = hi - lo\n'
            'print(" ".join(f"{(0.0 if span == 0 else (x - lo) / span):.4f}" for x in xs))\n'
        ),
        'public_tests': ['4\n10 20 30 50\n', '3\n5 5 5\n'],
        'hidden_tests': ['2\n-10 10\n', '5\n1.5 2.5 3.5 4.5 5.5\n'],
    },
    {
        'topic_slug': 'python-data-wrangling',
        'slug': 'missing-value-imputer',
        'title': 'Median Missing-Value Imputer',
        'difficulty': 'Easy',
        'pattern': 'Data Cleaning',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Tiger Analytics', 'Flipkart'],
        'placements': {'interest': (2, 1, 9)},
        'statement': 'Given N tokens representing a numeric column where missing cells are marked `NA`, compute the **median** of all present numeric values and replace every `NA` with that median (print all N values formatted to 2 decimal places). At least one numeric value is always present.',
        'input_format': 'First line: N. Second line: N space-separated tokens (numbers or `NA`).',
        'output_format': 'N space-separated numbers formatted to 2 decimal places.',
        'constraints': ['1 <= N <= 50000'],
        'examples': [
            {'input': '5\n10 NA 20 100 NA\n', 'output': '10.00 20.00 20.00 100.00 20.00\n', 'explanation': 'Present values [10, 20, 100] have median 20.00.'},
        ],
        'hints': ['Filter non-NA values, sort them, compute median (middle value or average of middle two), then map NA -> median.'],
        'discussion': ['Why does median imputation resist the outlier 100 better than mean imputation (43.33)?'],
        'editorial': 'Sort present values to find the median, then fill NA entries.\n\nTime: O(N log N). Space: O(N).',
        'solution': (
            'import sys\n'
            'toks = sys.stdin.read().split()\n'
            'n = int(toks[0]); row = toks[1:1 + n]\n'
            'vals = sorted(float(t) for t in row if t != "NA")\n'
            'm = len(vals)\n'
            'med = vals[m // 2] if m % 2 else 0.5 * (vals[m // 2 - 1] + vals[m // 2])\n'
            'print(" ".join(f"{(med if t == \'NA\' else float(t)):.2f}" for t in row))\n'
        ),
        'public_tests': ['5\n10 NA 20 100 NA\n'],
        'hidden_tests': ['4\n2 4 NA 6\n', '4\n1 2 3 4\n', '3\nNA 7.5 NA\n'],
    },
    {
        'topic_slug': 'python-data-wrangling',
        'slug': 'moving-average-filter',
        'title': 'Rolling Moving Average Smoothing',
        'difficulty': 'Easy',
        'pattern': 'Sliding Window Statistics',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Quantium', 'Uber'],
        'placements': {'interest': (2, 2, 10)},
        'statement': 'Given a time series of N values and a window size K (`1 <= K <= N`), print the `N - K + 1` rolling averages of each contiguous length-K window formatted to 2 decimal places.',
        'input_format': 'First line: N and K. Second line: N numbers.',
        'output_format': 'N - K + 1 space-separated averages formatted to 2 decimal places.',
        'constraints': ['1 <= K <= N <= 100000'],
        'examples': [
            {'input': '5 3\n1 3 5 7 9\n', 'output': '3.00 5.00 7.00\n', 'explanation': 'Window averages: (1+3+5)/3=3, (3+5+7)/3=5, (5+7+9)/3=7.'},
        ],
        'hints': ['Maintain a running window sum in O(1) per step rather than summing K elements each time.'],
        'discussion': ['Why do time-series pipelines smooth noisy sensor signals with rolling averages?'],
        'editorial': 'Slide a fixed window of size K and divide running sum by K.\n\nTime: O(N). Space: O(N).',
        'solution': (
            'import sys\n'
            'data = list(map(float, sys.stdin.read().split()))\n'
            'n, k = int(data[0]), int(data[1]); xs = data[2:2 + n]\n'
            's = sum(xs[:k]); out = [f"{s / k:.2f}"]\n'
            'for i in range(k, n):\n'
            '    s += xs[i] - xs[i - k]\n'
            '    out.append(f"{s / k:.2f}")\n'
            'print(" ".join(out))\n'
        ),
        'public_tests': ['5 3\n1 3 5 7 9\n'],
        'hidden_tests': ['4 1\n2 4 6 8\n', '3 3\n1 2 4\n'],
    },

    # ---- Topic 18: supervised-learning-metrics (3)
    {
        'topic_slug': 'supervised-learning-metrics',
        'slug': 'confusion-matrix-f1',
        'title': 'Confusion Matrix & F1 Score',
        'difficulty': 'Easy',
        'pattern': 'Evaluation Metrics',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Amazon ML', 'Fractal'],
        'placements': {'interest': (3, 1, 5)},
        'statement': 'Given N binary ground-truth labels (`0` or `1`) and N binary predicted labels, print `TP FP FN TN` on line 1, and `Precision Recall F1` formatted to 4 decimal places on line 2 (use `0.0000` if a denominator is 0).',
        'input_format': 'Line 1: N. Line 2: N ground-truth labels. Line 3: N predicted labels.',
        'output_format': 'Line 1: `TP FP FN TN`. Line 2: `Precision Recall F1` (4 decimals).',
        'constraints': ['1 <= N <= 100000'],
        'examples': [
            {'input': '6\n1 1 0 0 1 0\n1 0 1 0 1 0\n', 'output': '2 1 1 2\n0.6667 0.6667 0.6667\n', 'explanation': 'TP=2, FP=1, FN=1, TN=2.'},
        ],
        'hints': ['Count TP (1,1), FP (0,1), FN (1,0), TN (0,0) in one pass, then guard against division by zero.'],
        'discussion': ['When would you optimize F-beta with beta = 2 instead of F1?'],
        'editorial': 'Tabulate confusion counts and compute precision, recall, and harmonic mean.\n\nTime: O(N). Space: O(1) extra.',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n = data[0]; yt = data[1:1 + n]; yp = data[1 + n:1 + 2 * n]\n'
            'tp = fp = fn = tn = 0\n'
            'for t, p in zip(yt, yp):\n'
            '    if t == 1 and p == 1: tp += 1\n'
            '    elif t == 0 and p == 1: fp += 1\n'
            '    elif t == 1 and p == 0: fn += 1\n'
            '    else: tn += 1\n'
            'prec = tp / (tp + fp) if tp + fp else 0.0\n'
            'rec = tp / (tp + fn) if tp + fn else 0.0\n'
            'f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0\n'
            'print(tp, fp, fn, tn)\n'
            'print(f"{prec:.4f} {rec:.4f} {f1:.4f}")\n'
        ),
        'public_tests': ['6\n1 1 0 0 1 0\n1 0 1 0 1 0\n'],
        'hidden_tests': ['4\n0 0 0 0\n0 0 0 0\n', '4\n1 1 1 1\n0 0 0 0\n'],
    },
    {
        'topic_slug': 'supervised-learning-metrics',
        'slug': 'linear-regression-ols',
        'title': '1D Linear Regression (Least Squares)',
        'difficulty': 'Medium',
        'pattern': 'Closed-Form OLS',
        'est_minutes': 25,
        'levels': ['Intermediate'],
        'companies': ['Goldman Sachs', 'Uber'],
        'placements': {'interest': (3, 1, 6)},
        'statement': 'Given N training points `(x_i, y_i)` (not all `x_i` equal) and a query `x_q`, fit the Ordinary Least Squares line `y = m * x + b` and print `m`, `b`, and predicted `y_q`, each formatted to 4 decimal places.',
        'input_format': 'First line: N and x_q. Next N lines: `x_i y_i`.',
        'output_format': '`m b y_q` formatted to 4 decimal places.',
        'constraints': ['2 <= N <= 50000'],
        'examples': [
            {'input': '4 5\n1 2\n2 4\n3 6\n4 8\n', 'output': '2.0000 0.0000 10.0000\n', 'explanation': 'Exact line y = 2x + 0.'},
        ],
        'hints': ['Compute mean_x and mean_y first, then `m = sum((x - mx)*(y - my)) / sum((x - mx)^2)` and `b = my - m * mx`.'],
        'discussion': ['Why is centering by `(x - mx)` numerically more stable than `sum(x*y) - n*mx*my`?'],
        'editorial': 'Centered OLS closed-form slope and intercept.\n\nTime: O(N). Space: O(N).',
        'solution': (
            'import sys\n'
            'data = list(map(float, sys.stdin.read().split()))\n'
            'n = int(data[0]); xq = data[1]\n'
            'xs = [data[2 + 2*i] for i in range(n)]\n'
            'ys = [data[3 + 2*i] for i in range(n)]\n'
            'mx, my = sum(xs) / n, sum(ys) / n\n'
            'num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))\n'
            'den = sum((x - mx) ** 2 for x in xs)\n'
            'm = num / den; b = my - m * mx\n'
            'print(f"{m:.4f} {b:.4f} {(m * xq + b):.4f}")\n'
        ),
        'public_tests': ['4 5\n1 2\n2 4\n3 6\n4 8\n'],
        'hidden_tests': ['3 10\n0 1\n1 3\n2 5\n', '4 0\n1 3\n2 4\n3 7\n4 8\n'],
    },
    {
        'topic_slug': 'supervised-learning-metrics',
        'slug': 'knn-classifier',
        'title': 'K-Nearest Neighbors (2D Classifier)',
        'difficulty': 'Medium',
        'pattern': 'Distance Sorting & Voting',
        'est_minutes': 25,
        'levels': ['Intermediate'],
        'companies': ['Flipkart', 'Swiggy'],
        'placements': {'interest': (3, 2, 7)},
        'statement': 'Given N labeled 2D training points `(x_i, y_i, label_i)`, an integer K, and a query point `(qx, qy)`, find the K nearest training points by squared Euclidean distance `(x - qx)^2 + (y - qy)^2` and predict the majority label. Break ties in distance by smaller original index, and ties in vote count by smaller numeric label.',
        'input_format': 'Line 1: N K qx qy. Next N lines: `x y label`.',
        'output_format': 'One integer: predicted label.',
        'constraints': ['1 <= K <= N <= 10000'],
        'examples': [
            {'input': '5 3 2 2\n0 0 0\n1 1 0\n2 3 1\n3 2 1\n3 3 1\n', 'output': '1\n', 'explanation': '3 closest are (2,3)->1, (3,2)->1, (1,1)->0; majority is 1.'},
        ],
        'hints': ['Sort by `(dist_sq, index)` and take the first K labels, then pick the label maximizing `(count, -label)`.'],
        'discussion': ['Why does squared Euclidean distance preserve the exact same neighbor ranking without needing `sqrt`?'],
        'editorial': 'Sort training points by squared Euclidean distance and vote among top K.\n\nTime: O(N log N). Space: O(N).',
        'solution': (
            'import sys\nfrom collections import Counter\n'
            'data = sys.stdin.read().split()\n'
            'n, k = int(data[0]), int(data[1]); qx, qy = float(data[2]), float(data[3])\n'
            'pts = []\n'
            'for i in range(n):\n'
            '    x, y, lbl = float(data[4 + 3*i]), float(data[5 + 3*i]), int(data[6 + 3*i])\n'
            '    pts.append(((x - qx) ** 2 + (y - qy) ** 2, i, lbl))\n'
            'pts.sort()\n'
            'votes = Counter(lbl for _, _, lbl in pts[:k])\n'
            'print(min(votes.keys(), key=lambda l: (-votes[l], l)))\n'
        ),
        'public_tests': ['5 3 2 2\n0 0 0\n1 1 0\n2 3 1\n3 2 1\n3 3 1\n'],
        'hidden_tests': ['4 2 0 0\n1 0 2\n0 1 1\n5 5 2\n6 6 2\n', '3 1 10 10\n0 0 0\n9 9 7\n12 12 3\n'],
    },

    # ---- Topic 19: neural-networks-optimization (3)
    {
        'topic_slug': 'neural-networks-optimization',
        'slug': 'sigmoid-neuron',
        'title': 'Single Neuron Forward Pass (Sigmoid)',
        'difficulty': 'Easy',
        'pattern': 'Dot Product & Activation',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['NVIDIA', 'Fractal'],
        'placements': {'interest': (3, 1, 8)},
        'statement': 'Given D input features `x_1..x_D`, D weights `w_1..w_D`, and bias `b`, compute the linear score `z = sum(w_i * x_i) + b` and output the sigmoid activation `1 / (1 + exp(-z))` formatted to 6 decimal places.',
        'input_format': 'Line 1: D and b. Line 2: D floats `x_i`. Line 3: D floats `w_i`.',
        'output_format': 'Sigmoid probability formatted to 6 decimal places.',
        'constraints': ['1 <= D <= 10000', '-500 <= z <= 500'],
        'examples': [
            {'input': '2 -1.0\n2.0 3.0\n0.5 0.0\n', 'output': '0.500000\n', 'explanation': 'z = 2*0.5 + 3*0 - 1 = 0 -> sigmoid(0) = 0.5.'},
        ],
        'hints': ['For large negative z (`z < -500`), clamp or compute `exp(z) / (1 + exp(z))` to avoid overflow.'],
        'discussion': ['Why do very large positive or negative z values cause vanishing gradients in sigmoid?'],
        'editorial': 'Compute dot product + bias, then numerically stable sigmoid.\n\nTime: O(D). Space: O(D).',
        'solution': (
            'import math, sys\n'
            'data = list(map(float, sys.stdin.read().split()))\n'
            'd, b = int(data[0]), data[1]\n'
            'xs, ws = data[2:2 + d], data[2 + d:2 + 2 * d]\n'
            'z = sum(x * w for x, w in zip(xs, ws)) + b\n'
            'sig = 1.0 / (1.0 + math.exp(-z)) if z >= 0 else math.exp(z) / (1.0 + math.exp(z))\n'
            'print(f"{sig:.6f}")\n'
        ),
        'public_tests': ['2 -1.0\n2.0 3.0\n0.5 0.0\n'],
        'hidden_tests': ['3 0.5\n1 2 -1\n0.2 0.3 0.1\n', '1 0\n-100\n1\n'],
    },
    {
        'topic_slug': 'neural-networks-optimization',
        'slug': 'gradient-descent-1d',
        'title': '1D Gradient Descent Minimizer',
        'difficulty': 'Medium',
        'pattern': 'Iterative Optimization',
        'est_minutes': 20,
        'levels': ['Intermediate'],
        'companies': ['Google Brain', 'Adobe'],
        'placements': {'interest': (3, 2, 9)},
        'statement': 'Minimize the quadratic loss `L(w) = a * w^2 + b * w + c` starting from `w = w0` for `steps` iterations using learning rate `lr`. Remember the derivative is `dL/dw = 2*a*w + b`. Print the final `w` and `L(w)` formatted to 6 decimal places.',
        'input_format': 'One line: `a b c w0 lr steps`.',
        'output_format': '`w_final L(w_final)` formatted to 6 decimal places.',
        'constraints': ['0 < a <= 100', '1 <= steps <= 10000', '0 < lr <= 0.5 / a'],
        'examples': [
            {'input': '1 -4 5 0 0.1 100\n', 'output': '2.000000 1.000000\n', 'explanation': 'L(w) = (w-2)^2 + 1 has minimum at w=2, L=1.'},
        ],
        'hints': ['Loop `steps` times: `grad = 2 * a * w + b`, then `w -= lr * grad`.'],
        'discussion': ['What happens when `lr > 1 / a` on `a * w^2`?'],
        'editorial': 'Iteratively apply `w = w - lr * (2*a*w + b)`.\n\nTime: O(steps). Space: O(1).',
        'solution': (
            'import sys\n'
            'a, b, c, w, lr, steps = sys.stdin.read().split()\n'
            'a, b, c, w, lr = float(a), float(b), float(c), float(w), float(lr)\n'
            'for _ in range(int(steps)):\n'
            '    w -= lr * (2.0 * a * w + b)\n'
            'loss = a * w * w + b * w + c\n'
            'print(f"{w:.6f} {loss:.6f}")\n'
        ),
        'public_tests': ['1 -4 5 0 0.1 100\n'],
        'hidden_tests': ['2 8 10 5 0.05 200\n', '1 0 0 10 0.5 1\n'],
    },
    {
        'topic_slug': 'neural-networks-optimization',
        'slug': 'softmax-probabilities',
        'title': 'Numerically Stable Softmax & Cross-Entropy',
        'difficulty': 'Medium',
        'pattern': 'Log-Sum-Exp Stability',
        'est_minutes': 20,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['OpenAI / DeepMind style', 'NVIDIA'],
        'placements': {'interest': (3, 2, 10)},
        'statement': 'Given K raw logits `z_0..z_{K-1}` and the true class index `y` (`0 <= y < K`), compute the softmax probability distribution `p` (line 1, 6 decimal places) and the cross-entropy loss `-ln(p[y])` (line 2, 6 decimal places). Use `max(z)` subtraction so huge logits never overflow.',
        'input_format': 'Line 1: K and y. Line 2: K floating-point logits.',
        'output_format': 'Line 1: K probabilities (6 decimals). Line 2: cross-entropy loss (6 decimals).',
        'constraints': ['2 <= K <= 1000', '-10^6 <= z_i <= 10^6'],
        'examples': [
            {'input': '3 0\n2.0 1.0 0.1\n', 'output': '0.659001 0.242433 0.098566\n0.417030\n', 'explanation': 'Class 0 has probability 0.659001 and loss -ln(0.659001) = 0.417030.'},
        ],
        'hints': ['Compute `m = max(z)`, `exps = [exp(v - m) for v in z]`, and for loss use `-(z[y] - m) + log(sum(exps))` to stay accurate even when `p[y]` underflows.'],
        'discussion': ['Why is `-(z[y] - m) + log(sum(exps))` even more accurate than `-log(p[y])`?'],
        'editorial': 'Shift logits by max(z) for overflow-free Softmax and Log-Sum-Exp loss.\n\nTime: O(K). Space: O(K).',
        'solution': (
            'import math, sys\n'
            'data = sys.stdin.read().split()\n'
            'k, y = int(data[0]), int(data[1])\n'
            'z = [float(v) for v in data[2:2 + k]]\n'
            'm = max(z)\n'
            'exps = [math.exp(v - m) for v in z]\n'
            's = sum(exps)\n'
            'probs = [e / s for e in exps]\n'
            'loss = -(z[y] - m) + math.log(s)\n'
            'print(" ".join(f"{p:.6f}" for p in probs))\n'
            'print(f"{loss:.6f}")\n'
        ),
        'public_tests': ['3 0\n2.0 1.0 0.1\n'],
        'hidden_tests': ['3 1\n100000.0 100001.0 99999.0\n', '2 0\n0.0 0.0\n'],
    },
]
