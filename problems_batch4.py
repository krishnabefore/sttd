"""Problem bank, batch 4: six Hard problems (two pointers, stacks, sliding window, dynamic programming, graphs, recursion).

Same format as problems_seed.PROBLEMS. problems_seed.py appends this list to its own.
Every problem reads plain text from standard input. Expected outputs are computed by running the reference
`solution` on every test input, and tests/test_problem_bank.py checks each solution against its examples."""
import heapq
import random

_rng = random.Random(4242)


# ---------------------------------------------------------------- test builders

def _rain(heights):
    return f'{len(heights)}\n{" ".join(map(str, heights))}\n'


def _two_lines(a, b):
    return f'{a}\n{b}\n'


def _graph(n, edges):
    return f'{n} {len(edges)}\n' + ''.join(f'{u} {v} {w}\n' for u, v, w in edges)


def _random_graph(n, m, max_w, connected=True):
    edges = []
    if connected:
        for v in range(2, n + 1):
            edges.append((_rng.randint(1, v - 1), v, _rng.randint(1, max_w)))
    while len(edges) < m:
        u, v = _rng.randint(1, n), _rng.randint(1, n)
        edges.append((u, v, _rng.randint(1, max_w)))
    _rng.shuffle(edges)
    return _graph(n, edges)


def _queens(n, blocked):
    return f'{n} {len(blocked)}\n' + ''.join(f'{r} {c}\n' for r, c in blocked)


def _random_text(n, alphabet):
    return ''.join(_rng.choice(alphabet) for _ in range(n))


_HIST_BIG = _rain([_rng.randint(0, 10 ** 4) for _ in range(100000)])
_HIST_UP = _rain([1 + i // 10 for i in range(100000)])
_RAIN_BIG = _rain([_rng.randint(0, 10 ** 4) for _ in range(100000)])
_RAIN_VALLEY = _rain([10000 - i // 5 for i in range(50000)] + [1 + i // 5 for i in range(50000)])
_EDIT_A = _random_text(1000, 'abc')
_EDIT_B = _random_text(1000, 'abc')
_WINDOW_S = _random_text(100000, 'abcde')
_DIJKSTRA_BIG = _random_graph(20000, 40000, 10 ** 6)
_DIJKSTRA_PATH = _graph(20000, [(i, i + 1, 10 ** 6) for i in range(1, 20000)])


PROBLEMS = [
    # ------------------------------------------------------------------ edit distance
    {
        'topic_slug': 'dynamic-programming',
        'slug': 'edit-distance',
        'title': 'Edit Distance',
        'difficulty': 'Hard',
        'pattern': '2D Dynamic Programming',
        'est_minutes': 40,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Google', 'Microsoft', 'Amazon'],
        'placements': {'interview': (5, 3, 12)},
        'statement': ('You are given two words `A` and `B`. In one step you may insert one letter, delete one letter, '
                      'or replace one letter with another. Find the smallest number of steps that turns `A` into `B`.'),
        'input_format': 'Line 1: the word A. Line 2: the word B. Both use only lowercase letters.',
        'output_format': 'One integer: the minimum number of steps.',
        'constraints': ['1 <= |A|, |B| <= 1000', 'A and B contain only the letters a to z'],
        'examples': [
            {'input': 'horse\nros\n', 'output': '3\n',
             'explanation': 'horse -> rorse (replace h with r) -> rose (delete r) -> ros (delete e).'},
            {'input': 'abc\nabc\n', 'output': '0\n', 'explanation': 'The words are already equal.'},
        ],
        'hints': [
            'Look only at the last letters of A and B. If they are equal, what can you say about the rest? If not, which three steps could fix the last letter?',
            'Let dp[i][j] be the fewest steps to turn the first i letters of A into the first j letters of B. Then dp[i][0] = i and dp[0][j] = j.',
            'If A[i-1] == B[j-1] then dp[i][j] = dp[i-1][j-1]. Otherwise dp[i][j] = 1 + min(dp[i-1][j] (delete), dp[i][j-1] (insert), dp[i-1][j-1] (replace)). Only the previous row is needed, so two rows are enough.',
        ],
        'discussion': [
            'Which of the three neighbouring cells matches "delete", which matches "insert" and which matches "replace"?',
            'How would the table change if replacing a letter cost 2 instead of 1?',
        ],
        'editorial': ('Fill a table where dp[i][j] is the cost of turning the first i letters of A into the first j letters of B. '
                      'A matching last letter costs nothing extra; otherwise take one step plus the best of delete, insert and replace. '
                      'Keeping only two rows makes the memory O(|B|).\n\nTime: O(|A| * |B|). Space: O(|B|).'),
        'solution': (
            'import sys\n'
            'a, b = sys.stdin.read().split()\n'
            'prev = list(range(len(b) + 1))\n'
            'for i in range(1, len(a) + 1):\n'
            '    cur = [i] + [0] * len(b)\n'
            '    for j in range(1, len(b) + 1):\n'
            '        if a[i - 1] == b[j - 1]:\n'
            '            cur[j] = prev[j - 1]\n'
            '        else:\n'
            '            cur[j] = 1 + min(prev[j], cur[j - 1], prev[j - 1])\n'
            '    prev = cur\n'
            'print(prev[len(b)])\n'),
        'time_limit_ms': 3000,
        'public_tests': [_two_lines('horse', 'ros'), _two_lines('abc', 'abc')],
        'hidden_tests': [
            _two_lines('a', 'b'),
            _two_lines('intention', 'execution'),
            _two_lines('abc', 'xyzabc'),
            _two_lines('kitten', 'sitting'),
            _two_lines('a', 'aaaaaaaaaa'),
            _two_lines('sunday', 'saturday'),
            _two_lines('abcdef', 'fedcba'),
            _two_lines('zzzzzz', 'z'),
            _two_lines(_EDIT_A, _EDIT_B),
            _two_lines('ab' * 500, 'ba' * 500),
        ],
    },

    # ------------------------------------------------------------------ trapping rain water
    {
        'topic_slug': 'two-pointers',
        'slug': 'trapping-rain-water',
        'title': 'Trapping Rain Water',
        'difficulty': 'Hard',
        'pattern': 'Two Pointers',
        'est_minutes': 35,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Google', 'Goldman Sachs'],
        'placements': {'interview': (2, 3, 21)},
        'statement': ('A row of N walls stands side by side, each 1 unit wide. The i-th wall is `h[i]` units tall. '
                      'After heavy rain, water collects in the gaps between walls. How many square units of water '
                      'are trapped in total? Water over a position can rise only as high as the shorter of the tallest '
                      'wall to its left and the tallest wall to its right (both counted with the wall itself).'),
        'input_format': 'Line 1: N. Line 2: N integers, the heights.',
        'output_format': 'One integer: the total trapped water.',
        'constraints': ['1 <= N <= 100000', '0 <= h[i] <= 10^4'],
        'examples': [
            {'input': '12\n0 1 0 2 1 0 1 3 2 1 2 1\n', 'output': '6\n',
             'explanation': 'The valleys between the walls hold 6 units of water.'},
            {'input': '6\n4 2 0 3 2 5\n', 'output': '9\n', 'explanation': 'A deep basin between the 4 and the 5.'},
        ],
        'hints': [
            'Look at one position. What decides how high the water can stand above it?',
            'The water level above position i is min(tallest wall at or left of i, tallest wall at or right of i), and the water there is that level minus h[i]. How could you get both maximums for every i without rescanning?',
            'Use two pointers, left and right, and the running maximums left_max and right_max. Always move the side with the smaller maximum, because that side\'s level is already decided by its own maximum. Add left_max - h[i] (or right_max - h[i]) as you move. One pass, O(1) extra space.',
        ],
        'discussion': [
            'Why is it safe to decide the water above the left pointer when left_max is smaller than right_max?',
            'How would you solve it with prefix and suffix maximum arrays, and what does that cost in memory?',
        ],
        'editorial': ('Water above a wall is bounded by the shorter of the tallest walls on its two sides. Walk two pointers '
                      'inward and always advance the side whose running maximum is smaller: that side\'s water level is fixed by '
                      'its own maximum no matter what lies in the middle.\n\nTime: O(N). Space: O(1).'),
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, h = data[0], data[1:1 + data[0]]\n'
            'left, right = 0, n - 1\n'
            'left_max = right_max = total = 0\n'
            'while left <= right:\n'
            '    if left_max <= right_max:\n'
            '        left_max = max(left_max, h[left])\n'
            '        total += left_max - h[left]\n'
            '        left += 1\n'
            '    else:\n'
            '        right_max = max(right_max, h[right])\n'
            '        total += right_max - h[right]\n'
            '        right -= 1\n'
            'print(total)\n'),
        'public_tests': [_rain([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]), _rain([4, 2, 0, 3, 2, 5])],
        'hidden_tests': [
            _rain([5]),
            _rain([1, 2, 3, 4, 5]),
            _rain([5, 4, 3, 2, 1]),
            _rain([3, 0, 3]),
            _rain([0, 0, 0, 0]),
            _rain([2, 0, 2, 0, 2, 0, 2]),
            _rain([5, 1, 1, 1, 5, 1, 1, 1, 4]),
            _rain([10, 0, 0, 0, 0, 0, 0, 0, 0, 1]),
            _RAIN_BIG,
            _RAIN_VALLEY,
        ],
    },

    # ------------------------------------------------------------------ largest rectangle in histogram
    {
        'topic_slug': 'stacks-queues',
        'slug': 'largest-rectangle-histogram',
        'title': 'Largest Rectangle in a Histogram',
        'difficulty': 'Hard',
        'pattern': 'Monotonic Stack',
        'est_minutes': 40,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Microsoft', 'Flipkart'],
        'placements': {'interview': (2, 3, 22)},
        'statement': ('A histogram has N bars side by side, each 1 unit wide, and the i-th bar is `h[i]` units tall. '
                      'Find the area of the largest rectangle that fits completely inside the histogram. '
                      'The rectangle must cover whole bars next to each other.'),
        'input_format': 'Line 1: N. Line 2: N integers, the bar heights.',
        'output_format': 'One integer: the largest rectangle area.',
        'constraints': ['1 <= N <= 100000', '0 <= h[i] <= 10^4'],
        'examples': [
            {'input': '6\n2 1 5 6 2 3\n', 'output': '10\n', 'explanation': 'The bars of height 5 and 6 give 5 * 2 = 10.'},
            {'input': '2\n2 4\n', 'output': '4\n', 'explanation': 'Either the bar of height 4 alone, or both bars at height 2.'},
        ],
        'hints': [
            'Fix one bar as the shortest bar in the rectangle. How far can the rectangle stretch to the left and to the right?',
            'For each bar you need the nearest smaller bar on its left and on its right. A stack that keeps the heights increasing finds both in one pass.',
            'Keep a stack of indices with increasing heights. When the next bar is lower than the top, pop the top: its right limit is the current index and its left limit is the new top of the stack. Area = height * (right - left - 1). Add a bar of height 0 at the end to flush the stack.',
        ],
        'discussion': [
            'Why does each index get pushed and popped at most once, and what does that say about the running time?',
            'What changes if two neighbouring bars have the same height?',
        ],
        'editorial': ('Every maximal rectangle has a shortest bar. A stack of increasing heights tells, for each bar, '
                      'how far it can stretch before meeting a lower bar on either side. When a lower bar arrives, the bars on the stack '
                      'that are taller can no longer extend, so they are popped and their areas are checked.\n\n'
                      'Time: O(N). Space: O(N).'),
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, h = data[0], data[1:1 + data[0]] + [0]\n'
            'stack, best = [], 0\n'
            'for i, x in enumerate(h):\n'
            '    while stack and h[stack[-1]] >= x:\n'
            '        height = h[stack.pop()]\n'
            '        left = stack[-1] if stack else -1\n'
            '        best = max(best, height * (i - left - 1))\n'
            '    stack.append(i)\n'
            'print(best)\n'),
        'public_tests': [_rain([2, 1, 5, 6, 2, 3]), _rain([2, 4])],
        'hidden_tests': [
            _rain([7]),
            _rain([0]),
            _rain([1, 1, 1, 1, 1]),
            _rain([5, 4, 3, 2, 1]),
            _rain([1, 2, 3, 4, 5]),
            _rain([2, 0, 2]),
            _rain([6, 2, 5, 4, 5, 1, 6]),
            _rain([3, 3, 1, 3, 3]),
            _HIST_BIG,
            _HIST_UP,
        ],
    },

    # ------------------------------------------------------------------ minimum window substring
    {
        'topic_slug': 'sliding-window',
        'slug': 'minimum-window-substring',
        'title': 'Minimum Window Substring',
        'difficulty': 'Hard',
        'pattern': 'Sliding Window with Counts',
        'est_minutes': 40,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Facebook', 'Amazon', 'Uber'],
        'placements': {'interview': (3, 3, 21)},
        'statement': ('Given a text `S` and a pattern `T`, find the shortest part of `S` (a run of neighbouring letters) that '
                      'contains every letter of `T`, counting repeats: if `T` has two `a` letters, the part needs at least two `a` letters. '
                      'If several parts have the same shortest length, print the one that starts first. '
                      'Print `NONE` if no part works.'),
        'input_format': 'Line 1: the text S. Line 2: the pattern T. Both use only lowercase letters.',
        'output_format': 'The shortest window, or `NONE`.',
        'constraints': ['1 <= |S|, |T| <= 100000', 'S and T contain only the letters a to z'],
        'examples': [
            {'input': 'adobecodebanc\nabc\n', 'output': 'banc\n', 'explanation': '"banc" is the shortest part of S that holds a, b and c.'},
            {'input': 'a\naa\n', 'output': 'NONE\n', 'explanation': 'S has only one a but T needs two.'},
        ],
        'hints': [
            'Checking every part of S is far too slow for 100000 letters. If a window already works, can you drop letters from its left end?',
            'Count how many of each letter T needs. Grow the window to the right until it covers all of T, then shrink it from the left for as long as it still covers T.',
            'Keep `need[c]` for the letters of T, a counter `missing` of how many letter slots are still uncovered, and two indices left and right. Moving right: if need[S[right]] > 0 then missing decreases; then decrease need[S[right]]. While missing == 0, record the window if shorter, then move left (increase need[S[left]]; if it becomes positive, missing increases).',
        ],
        'discussion': [
            'Why does the window never need to move its left end backwards, and what does that say about the running time?',
            'What goes wrong if you only check that every letter of T appears, without counting repeats?',
        ],
        'editorial': ('Two pointers over S. The right end grows until the window covers T (checked with a count of missing '
                      'letters, so each step is O(1)); then the left end shrinks while the window still covers T, '
                      'recording the shortest window seen. Each end moves at most |S| times.\n\n'
                      'Time: O(|S| + |T|). Space: O(1) for 26 letters.'),
        'solution': (
            'import sys\n'
            's, t = sys.stdin.read().split()\n'
            'need = [0] * 26\n'
            'for ch in t:\n'
            '    need[ord(ch) - 97] += 1\n'
            'missing = len(t)\n'
            'best_len, best_start, left = len(s) + 1, 0, 0\n'
            'for right, ch in enumerate(s):\n'
            '    c = ord(ch) - 97\n'
            '    if need[c] > 0:\n'
            '        missing -= 1\n'
            '    need[c] -= 1\n'
            '    while missing == 0:\n'
            '        if right - left + 1 < best_len:\n'
            '            best_len, best_start = right - left + 1, left\n'
            '        lc = ord(s[left]) - 97\n'
            '        need[lc] += 1\n'
            '        if need[lc] > 0:\n'
            '            missing += 1\n'
            '        left += 1\n'
            'print("NONE" if best_len > len(s) else s[best_start:best_start + best_len])\n'),
        'public_tests': [_two_lines('adobecodebanc', 'abc'), _two_lines('a', 'aa')],
        'hidden_tests': [
            _two_lines('a', 'a'),
            _two_lines('ab', 'b'),
            _two_lines('abc', 'cba'),
            _two_lines('aaflslflsldkalskaaa', 'aaa'),
            _two_lines('bba', 'ab'),
            _two_lines('xyz', 'abc'),
            _two_lines('abcabcabc', 'cab'),
            _two_lines('zzzzzzzzza', 'az'),
            _two_lines(_WINDOW_S, 'abcdeabcde'),
            _two_lines('a' * 50000 + 'b' + 'a' * 49999, 'ab'),
        ],
    },

    # ------------------------------------------------------------------ N-Queens with blocked squares
    {
        'topic_slug': 'recursion-backtracking',
        'slug': 'queens-with-blocked-squares',
        'title': 'Queens with Blocked Squares',
        'difficulty': 'Hard',
        'pattern': 'Backtracking',
        'est_minutes': 45,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Google', 'Adobe', 'Oracle'],
        'placements': {'exam': (4, 3, 30), 'interview': (5, 3, 13)},
        'statement': ('Place N queens on an N x N chessboard so that no two queens attack each other: no two share a row, '
                      'a column or a diagonal. Some squares are blocked, and a queen may not be placed on a blocked square '
                      '(a blocked square does not stop queens from attacking through it). Count the different ways to place the N queens.'),
        'input_format': 'Line 1: N and K. Then K lines, each with the row and column (both starting at 1) of a blocked square.',
        'output_format': 'One integer: the number of valid placements.',
        'constraints': ['1 <= N <= 10', '0 <= K <= N * N', 'The blocked squares are all different'],
        'examples': [
            {'input': '4 0\n', 'output': '2\n', 'explanation': 'The classic 4-queens puzzle has two solutions.'},
            {'input': '4 1\n1 2\n', 'output': '1\n', 'explanation': 'Blocking (1,2) removes one of the two solutions.'},
        ],
        'hints': [
            'There is exactly one queen in every row. Try to place them one row at a time.',
            'For the current row, try every column that is not blocked and not attacked. Remember which columns and which two kinds of diagonals are already used.',
            'Row r and column c use column c, the diagonal r + c and the diagonal r - c. Keep three sets (or bit masks). Recurse to the next row after placing a queen and undo the choice afterwards. When r == N the placement is complete, so add one to the count.',
        ],
        'discussion': [
            'How does using bit masks for the columns and diagonals make each check O(1)?',
            'Why does a placement that fails early save so much work compared with trying all arrangements?',
        ],
        'editorial': ('Backtracking row by row. For each row try every free column; a column and the two diagonals a queen '
                      'uses are marked and unmarked as the recursion goes down and back. Blocked squares are simply skipped. '
                      'The search prunes almost everything, so N up to 10 runs quickly.\n\n'
                      'Time: far below N^N thanks to pruning (a few hundred thousand steps for N = 10). Space: O(N).'),
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, k = data[0], data[1]\n'
            'blocked = {(data[2 + 2 * i] - 1, data[3 + 2 * i] - 1) for i in range(k)}\n'
            'def place(r, cols, d1, d2):\n'
            '    if r == n:\n'
            '        return 1\n'
            '    total = 0\n'
            '    for c in range(n):\n'
            '        if (r, c) in blocked or c in cols or (r + c) in d1 or (r - c) in d2:\n'
            '            continue\n'
            '        cols.add(c); d1.add(r + c); d2.add(r - c)\n'
            '        total += place(r + 1, cols, d1, d2)\n'
            '        cols.discard(c); d1.discard(r + c); d2.discard(r - c)\n'
            '    return total\n'
            'print(place(0, set(), set(), set()))\n'),
        'public_tests': [_queens(4, []), _queens(4, [(1, 2)])],
        'hidden_tests': [
            _queens(1, []),
            _queens(1, [(1, 1)]),
            _queens(2, []),
            _queens(5, []),
            _queens(6, []),
            _queens(8, []),
            _queens(6, [(1, 2), (2, 4), (3, 6), (4, 1), (5, 3), (6, 5)]),
            _queens(8, [(1, 1), (2, 3), (3, 5), (4, 7), (5, 2), (6, 4), (7, 6), (8, 8)]),
            _queens(9, [(5, 5)]),
            _queens(10, []),
        ],
    },

    # ------------------------------------------------------------------ Dijkstra
    {
        'topic_slug': 'graphs-bfs-dfs',
        'slug': 'dijkstra-shortest-paths',
        'title': 'Cheapest Routes (Dijkstra)',
        'difficulty': 'Hard',
        'pattern': 'Shortest Path with a Priority Queue',
        'est_minutes': 45,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Google', 'Uber', 'Amazon'],
        'placements': {'interview': (6, 3, 21)},
        'statement': ('A country has N cities numbered 1 to N and M two-way roads. Each road joins two cities and has a '
                      'positive length. Find the shortest travel distance from city 1 to every city. '
                      'Print `-1` for a city that cannot be reached. Several roads may join the same pair of cities, and a road may even start and end in the same city.'),
        'input_format': 'Line 1: N and M. Then M lines, each with `u v w`: a road between cities u and v of length w.',
        'output_format': 'One line with N integers: the distance from city 1 to cities 1, 2, ..., N (`-1` if unreachable).',
        'constraints': ['1 <= N <= 20000', '0 <= M <= 40000', '1 <= w <= 10^6',
                        'Distances can reach about 2 * 10^10, so use 64-bit integers in C++ and Java'],
        'examples': [
            {'input': '5 6\n1 2 4\n1 3 1\n3 2 2\n2 4 5\n3 4 8\n4 5 3\n', 'output': '0 3 1 8 11\n',
             'explanation': 'City 2 is reached through city 3 (1 + 2 = 3). City 4 through city 2 (3 + 5 = 8).'},
            {'input': '4 2\n1 2 7\n3 4 1\n', 'output': '0 7 -1 -1\n', 'explanation': 'Cities 3 and 4 are not connected to city 1.'},
        ],
        'hints': [
            'Breadth-first search finds the fewest roads, but the roads here have different lengths. What do you need to compare instead?',
            'Keep the best known distance to every city. Repeatedly take the unfinished city with the smallest distance, and try to improve the distances of its neighbours.',
            'Use a min-heap of (distance, city). Pop the smallest; if it is older than the stored distance, skip it. Otherwise for every road (city, next, w) check dist[city] + w < dist[next] and, if so, update it and push it. Roads must have positive length for this to be correct.',
        ],
        'discussion': [
            'Why does the first time a city leaves the heap give its final shortest distance?',
            'What happens to the algorithm if a road has a negative length?',
        ],
        'editorial': ('Dijkstra\'s algorithm. Store the best distance found for each city and a min-heap of candidates. '
                      'The city with the smallest candidate distance is final, because every other route to it would have to pass '
                      'through a city that is at least as far. Relax its roads and continue; stale heap entries are skipped.\n\n'
                      'Time: O((N + M) log N). Space: O(N + M).'),
        'solution': (
            'import sys, heapq\n'
            'data = sys.stdin.buffer.read().split()\n'
            'n, m = int(data[0]), int(data[1])\n'
            'adj = [[] for _ in range(n + 1)]\n'
            'for i in range(m):\n'
            '    u, v, w = int(data[2 + 3 * i]), int(data[3 + 3 * i]), int(data[4 + 3 * i])\n'
            '    adj[u].append((v, w))\n'
            '    adj[v].append((u, w))\n'
            'INF = float("inf")\n'
            'dist = [INF] * (n + 1)\n'
            'dist[1] = 0\n'
            'heap = [(0, 1)]\n'
            'while heap:\n'
            '    d, u = heapq.heappop(heap)\n'
            '    if d > dist[u]:\n'
            '        continue\n'
            '    for v, w in adj[u]:\n'
            '        nd = d + w\n'
            '        if nd < dist[v]:\n'
            '            dist[v] = nd\n'
            '            heapq.heappush(heap, (nd, v))\n'
            'print(" ".join(str(-1 if dist[v] == INF else dist[v]) for v in range(1, n + 1)))\n'),
        'time_limit_ms': 3000,
        'public_tests': [
            _graph(5, [(1, 2, 4), (1, 3, 1), (3, 2, 2), (2, 4, 5), (3, 4, 8), (4, 5, 3)]),
            _graph(4, [(1, 2, 7), (3, 4, 1)]),
        ],
        'hidden_tests': [
            _graph(1, []),
            _graph(2, [(1, 2, 5), (1, 2, 3), (2, 1, 9)]),
            _graph(3, [(1, 1, 4), (1, 2, 2), (2, 3, 2)]),
            _graph(4, [(1, 2, 1), (2, 3, 1), (3, 4, 1), (1, 4, 10)]),
            _graph(5, [(2, 3, 1), (3, 4, 1), (4, 5, 1)]),
            _graph(6, [(1, 2, 7), (1, 3, 9), (1, 6, 14), (2, 3, 10), (2, 4, 15), (3, 4, 11), (3, 6, 2), (4, 5, 6), (5, 6, 9)]),
            _random_graph(50, 120, 20),
            _random_graph(2000, 6000, 1000, connected=False),
            _DIJKSTRA_BIG,
            _DIJKSTRA_PATH,
        ],
    },
]
