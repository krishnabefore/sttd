"""DSA coding problems (part 2): Strings, Stacks/Queues, Binary Search, Recursion (14 new)."""
import random


def _sorted_arr(seed, n):
    rng = random.Random(seed)
    a = sorted(rng.randint(-10**6, 10**6) for _ in range(n))
    target = a[rng.randrange(n)] if seed % 2 else rng.randint(-10**6, 10**6)
    return f'{n} {target}\n' + ' '.join(map(str, a)) + '\n'


PROBLEMS_DSA_2 = [
    # ---- Topic 6: strings-text-processing (4 new)
    {
        'topic_slug': 'strings-text-processing',
        'slug': 'reverse-words',
        'title': 'Reverse Words in a String',
        'difficulty': 'Easy',
        'pattern': 'String Splitting',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Microsoft', 'Amazon'],
        'placements': {'exam': (2, 1, 3), 'interest': (2, 1, 1)},
        'statement': 'Given a string S of words separated by one or more spaces, reverse the order of the words and output them separated by a single space (no leading or trailing spaces).',
        'input_format': 'One line containing S.',
        'output_format': 'Reversed words separated by single spaces.',
        'constraints': ['1 <= |S| <= 100000'],
        'examples': [
            {'input': '  hello   world  \n', 'output': 'world hello\n', 'explanation': 'Extra spaces collapsed.'},
        ],
        'hints': ['Split on whitespace into tokens, reverse the token list, and join with a single space.'],
        'discussion': ['How would you do this in-place on a mutable char array in C++ in O(1) extra space?'],
        'editorial': 'Tokenize words ignoring extra spaces, then reverse the word list.\n\nTime: O(N). Space: O(N).',
        'solution': 'import sys\nprint(" ".join(sys.stdin.read().split()[::-1]))\n',
        'public_tests': ['  hello   world  \n', 'the sky is blue\n'],
        'hidden_tests': ['single\n', '   a   b   c   \n', ('word ' * 10000) + '\n'],
    },
    {
        'topic_slug': 'strings-text-processing',
        'slug': 'longest-common-prefix',
        'title': 'Longest Common Prefix',
        'difficulty': 'Easy',
        'pattern': 'Vertical / Lexicographic Scan',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Google', 'Adobe'],
        'placements': {'exam': (2, 2, 4), 'interview': (1, 3, 9)},
        'statement': 'Given N non-empty strings, print their longest common prefix. If there is no common prefix, print `NONE`.',
        'input_format': 'First line: integer N. Next N lines: one string per line.',
        'output_format': 'The longest common prefix, or `NONE`.',
        'constraints': ['1 <= N <= 1000', '1 <= |S_i| <= 200'],
        'examples': [
            {'input': '3\nflower\nflow\nflight\n', 'output': 'fl\n', 'explanation': 'All three start with "fl".'},
            {'input': '3\ndog\nracecar\ncar\n', 'output': 'NONE\n', 'explanation': 'No shared prefix.'},
        ],
        'hints': ['Compare characters at index j across all strings, or sort the array and compare only the first and last strings.'],
        'discussion': ['Compare sorting O(N log N * L) vs vertical scanning O(N * L).'],
        'editorial': 'Find min(strings) and max(strings) lexicographically and match their prefix.\n\nTime: O(N * L). Space: O(1) extra.',
        'solution': (
            'import sys\n'
            'lines = sys.stdin.read().splitlines()\n'
            'n = int(lines[0])\n'
            'words = lines[1:1 + n]\n'
            'a, b = min(words), max(words)\n'
            'i = 0\n'
            'while i < len(a) and i < len(b) and a[i] == b[i]:\n    i += 1\n'
            'print(a[:i] if i else "NONE")\n'
        ),
        'public_tests': ['3\nflower\nflow\nflight\n', '3\ndog\nracecar\ncar\n'],
        'hidden_tests': ['1\nalone\n', '2\nprefix\nprefix\n', '3\nabc\nab\na\n'],
    },
    {
        'topic_slug': 'strings-text-processing',
        'slug': 'run-length-encoding',
        'title': 'String Compression (Run-Length Encoding)',
        'difficulty': 'Easy',
        'pattern': 'Two-Pointer Grouping',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Goldman Sachs', 'Bloomberg'],
        'placements': {'interest': (2, 1, 2), 'exam': (2, 2, 5)},
        'statement': 'Compress a string S by replacing consecutive runs of the same character `c` repeated `k` times with `c` followed by `k` (even when `k = 1`).',
        'input_format': 'One line containing non-empty string S.',
        'output_format': 'The run-length encoded string.',
        'constraints': ['1 <= |S| <= 100000', 'S contains only letters.'],
        'examples': [
            {'input': 'aaabbc\n', 'output': 'a3b2c1\n', 'explanation': '3 a, 2 b, 1 c.'},
        ],
        'hints': ['Scan with an outer index i and inner loop counting how long s[j] == s[i].'],
        'discussion': ['When can RLE make a string longer than the original?'],
        'editorial': 'Group identical consecutive characters in one pass and append char + count to a list.\n\nTime: O(N). Space: O(N).',
        'solution': (
            'import sys\n'
            's = sys.stdin.readline().strip()\n'
            'out = []\n'
            'i = 0\n'
            'while i < len(s):\n'
            '    j = i\n'
            '    while j < len(s) and s[j] == s[i]: j += 1\n'
            '    out.append(s[i] + str(j - i))\n'
            '    i = j\n'
            'print("".join(out))\n'
        ),
        'public_tests': ['aaabbc\n', 'abcd\n'],
        'hidden_tests': ['z\n', 'aaaaa\n', ('a' * 10000 + 'b' * 5000) + '\n'],
    },
    {
        'topic_slug': 'strings-text-processing',
        'slug': 'longest-palindromic-substring',
        'title': 'Longest Palindromic Substring',
        'difficulty': 'Medium',
        'pattern': 'Expand Around Center',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Microsoft', 'Google'],
        'placements': {'interview': (2, 2, 6)},
        'statement': 'Given string S, print the longest palindromic substring. If multiple answers tie for longest length, print the earliest one (smallest starting index).',
        'input_format': 'One line containing non-empty string S.',
        'output_format': 'The longest palindromic substring.',
        'constraints': ['1 <= |S| <= 2000'],
        'examples': [
            {'input': 'babad\n', 'output': 'bab\n', 'explanation': '"bab" and "aba" both have length 3; "bab" appears earlier.'},
        ],
        'hints': ['Expand outward from every odd center (i, i) and even center (i, i+1).'],
        'discussion': ['How does Manacher’s algorithm push this from O(N^2) to O(N)?'],
        'editorial': 'Expand from all 2N - 1 centers keeping the longest (earliest on ties).\n\nTime: O(N^2). Space: O(1) extra.',
        'solution': (
            'import sys\n'
            's = sys.stdin.readline().strip()\n'
            'bl = br = 0\n'
            'n = len(s)\n'
            'for i in range(n):\n'
            '    for l, r in ((i, i), (i, i + 1)):\n'
            '        while l >= 0 and r < n and s[l] == s[r]:\n'
            '            if r - l > br - bl or (r - l == br - bl and l < bl):\n'
            '                bl, br = l, r\n'
            '            l -= 1; r += 1\n'
            'print(s[bl:br + 1])\n'
        ),
        'public_tests': ['babad\n', 'cbbd\n'],
        'hidden_tests': ['a\n', 'ac\n', 'racecar\n', ('ab' * 400 + 'aba' + 'cd' * 400) + '\n'],
    },

    # ---- Topic 7: stacks-queues (3 new + valid-parentheses = 4)
    {
        'topic_slug': 'stacks-queues',
        'slug': 'next-greater-element',
        'title': 'Next Greater Element',
        'difficulty': 'Medium',
        'pattern': 'Monotonic Stack',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Flipkart'],
        'placements': {'interview': (2, 1, 7), 'exam': (5, 2, 11)},
        'statement': 'Given an array of N integers, for each element `a[i]` find the first element to its right (`j > i`) that is strictly greater than `a[i]`. If none exists, output `-1` for that position.',
        'input_format': 'First line: N. Second line: N integers.',
        'output_format': 'N space-separated integers.',
        'constraints': ['1 <= N <= 100000', '-10^9 <= a[i] <= 10^9'],
        'examples': [
            {'input': '4\n4 5 2 25\n', 'output': '5 25 25 -1\n', 'explanation': 'Next greater after 4 is 5; after 5 and 2 is 25.'},
        ],
        'hints': ['Maintain a stack of unresolved indices whose values are decreasing.'],
        'discussion': ['Why is each element pushed and popped at most once?'],
        'editorial': 'Pop stack indices whenever a larger element arrives.\n\nTime: O(N). Space: O(N).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'a = data[1:1 + data[0]]\n'
            'ans = [-1] * len(a)\n'
            'st = []\n'
            'for i, x in enumerate(a):\n'
            '    while st and a[st[-1]] < x:\n'
            '        ans[st.pop()] = x\n'
            '    st.append(i)\n'
            'print(*ans)\n'
        ),
        'public_tests': ['4\n4 5 2 25\n', '4\n13 7 6 12\n'],
        'hidden_tests': ['1\n10\n', '5\n5 4 3 2 1\n', '5\n1 2 3 4 5\n', '6\n2 2 2 3 1 4\n'],
    },
    {
        'topic_slug': 'stacks-queues',
        'slug': 'daily-temperatures',
        'title': 'Daily Temperatures',
        'difficulty': 'Medium',
        'pattern': 'Monotonic Stack',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Meta', 'Amazon', 'Google'],
        'placements': {'interview': (2, 1, 8)},
        'statement': 'Given daily temperatures for N days, for each day `i` print how many days you must wait until a warmer temperature (`T[j] > T[i]`). Print `0` if no warmer day follows.',
        'input_format': 'First line: N. Second line: N integers.',
        'output_format': 'N space-separated integers.',
        'constraints': ['1 <= N <= 100000', '30 <= T[i] <= 100'],
        'examples': [
            {'input': '8\n73 74 75 71 69 72 76 73\n', 'output': '1 1 4 2 1 1 0 0\n', 'explanation': 'Day 0 (73) waits 1 day for 74; day 2 (75) waits 4 days for 76.'},
        ],
        'hints': ['Store day indices on a decreasing monotonic stack and compute `i - idx` when popping `idx`.'],
        'discussion': ['Notice this is identical to Next Greater Element except storing index differences!'],
        'editorial': 'Use a monotonic decreasing stack of day indices.\n\nTime: O(N). Space: O(N).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            't = data[1:1 + data[0]]\n'
            'ans = [0] * len(t)\n'
            'st = []\n'
            'for i, x in enumerate(t):\n'
            '    while st and t[st[-1]] < x:\n'
            '        j = st.pop()\n'
            '        ans[j] = i - j\n'
            '    st.append(i)\n'
            'print(*ans)\n'
        ),
        'public_tests': ['8\n73 74 75 71 69 72 76 73\n', '4\n30 40 50 60\n'],
        'hidden_tests': ['4\n60 50 40 30\n', '1\n70\n', '5\n70 70 70 71 70\n'],
    },
    {
        'topic_slug': 'stacks-queues',
        'slug': 'eval-rpn',
        'title': 'Evaluate Reverse Polish Notation',
        'difficulty': 'Medium',
        'pattern': 'Expression Stack',
        'est_minutes': 25,
        'levels': ['Intermediate'],
        'companies': ['LinkedIn', 'Amazon'],
        'placements': {'interview': (2, 2, 9), 'exam': (5, 2, 12)},
        'statement': 'Evaluate a valid arithmetic expression in Reverse Polish Notation (postfix). Operators are `+`, `-`, `*`, `/`. Division between two integers truncates toward zero.',
        'input_format': 'First line: integer N (token count). Second line: N space-separated tokens.',
        'output_format': 'One integer: the evaluated result.',
        'constraints': ['1 <= N <= 10000', 'Division by zero never occurs.'],
        'examples': [
            {'input': '5\n2 1 + 3 *\n', 'output': '9\n', 'explanation': '((2 + 1) * 3) = 9.'},
            {'input': '5\n4 13 5 / +\n', 'output': '6\n', 'explanation': '4 + (13 / 5) = 6.'},
        ],
        'hints': [
            'Push integers onto a stack. On an operator, pop `b` then `a`, compute `a op b`, and push back.',
            'In Python, `int(a / b)` truncates toward zero (unlike `a // b`, which floors toward -infinity for negatives).',
        ],
        'discussion': ['Why does `int(-3 / 2)` equal `-1` while `-3 // 2` equals `-2` in Python?'],
        'editorial': 'Use a value stack and truncate integer division toward zero (`int(a / b)`).\n\nTime: O(N). Space: O(N).',
        'solution': (
            'import sys\n'
            'tokens = sys.stdin.read().split()[1:]\n'
            'st = []\n'
            'for tok in tokens:\n'
            '    if tok in ("+", "-", "*", "/"):\n'
            '        b, a = st.pop(), st.pop()\n'
            '        if tok == "+": st.append(a + b)\n'
            '        elif tok == "-": st.append(a - b)\n'
            '        elif tok == "*": st.append(a * b)\n'
            '        else: st.append(int(a / b))\n'
            '    else:\n'
            '        st.append(int(tok))\n'
            'print(st[0])\n'
        ),
        'public_tests': ['5\n2 1 + 3 *\n', '5\n4 13 5 / +\n'],
        'hidden_tests': ['1\n42\n', '3\n6 -132 /\n', '5\n10 6 9 3 + -11 * / * 17 + 5 +\n'.replace('5\n', '13\n')],
    },

    # ---- Topic 8: binary-search (4 new)
    {
        'topic_slug': 'binary-search',
        'slug': 'binary-search-basic',
        'title': 'Classic Binary Search',
        'difficulty': 'Easy',
        'pattern': 'Binary Search',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Microsoft', 'TCS'],
        'placements': {'interview': (4, 1, 1), 'exam': (5, 1, 1)},
        'statement': 'Given a sorted array of N distinct integers and a target T, print the 0-based index of T, or `-1` if T is not present.',
        'input_format': 'First line: N and T. Second line: N sorted integers.',
        'output_format': '0-based index of T, or `-1`.',
        'constraints': ['1 <= N <= 100000', '-10^9 <= a[i], T <= 10^9'],
        'examples': [
            {'input': '6 9\n-1 0 3 5 9 12\n', 'output': '4\n', 'explanation': '9 is at index 4.'},
            {'input': '6 2\n-1 0 3 5 9 12\n', 'output': '-1\n', 'explanation': '2 is absent.'},
        ],
        'hints': ['Maintain [lo, hi], check mid = lo + (hi - lo) // 2.'],
        'discussion': ['How many comparisons does binary search make in the worst case for N = 1,000,000?'],
        'editorial': 'Halve the search interval on each comparison.\n\nTime: O(log N). Space: O(1).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, t = data[0], data[1]\n'
            'a = data[2:2 + n]\n'
            'lo, hi, ans = 0, n - 1, -1\n'
            'while lo <= hi:\n'
            '    mid = lo + (hi - lo) // 2\n'
            '    if a[mid] == t: ans = mid; break\n'
            '    if a[mid] < t: lo = mid + 1\n'
            '    else: hi = mid - 1\n'
            'print(ans)\n'
        ),
        'public_tests': ['6 9\n-1 0 3 5 9 12\n', '6 2\n-1 0 3 5 9 12\n'],
        'hidden_tests': ['1 5\n5\n', '1 5\n3\n', _sorted_arr(131, 50000), _sorted_arr(132, 50000)],
    },
    {
        'topic_slug': 'binary-search',
        'slug': 'first-last-position',
        'title': 'First and Last Position in Sorted Array',
        'difficulty': 'Medium',
        'pattern': 'Lower & Upper Bound',
        'est_minutes': 20,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Meta', 'Google'],
        'placements': {'interview': (4, 1, 2)},
        'statement': 'Given a sorted (non-decreasing) array of N integers (duplicates allowed) and a target T, print the first and last 0-based indices of T, or `-1 -1` if T is absent.',
        'input_format': 'First line: N and T. Second line: N sorted integers.',
        'output_format': 'Two integers `first last`, or `-1 -1`.',
        'constraints': ['1 <= N <= 100000'],
        'examples': [
            {'input': '6 8\n5 7 7 8 8 10\n', 'output': '3 4\n', 'explanation': '8 spans indices 3..4.'},
        ],
        'hints': ['Run lower_bound(T) and lower_bound(T + 1) - 1.'],
        'discussion': ['Why does lower_bound(T) >= N or a[lb] != T tell us immediately that T is missing?'],
        'editorial': 'Two binary searches find the leftmost and rightmost occurrence in O(log N).\n\nTime: O(log N). Space: O(1).',
        'solution': (
            'import bisect, sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, t = data[0], data[1]\n'
            'a = data[2:2 + n]\n'
            'l = bisect.bisect_left(a, t)\n'
            'if l == n or a[l] != t:\n    print(-1, -1)\n'
            'else:\n    print(l, bisect.bisect_right(a, t) - 1)\n'
        ),
        'public_tests': ['6 8\n5 7 7 8 8 10\n', '6 6\n5 7 7 8 8 10\n'],
        'hidden_tests': ['1 1\n1\n', '5 2\n2 2 2 2 2\n', '4 5\n1 2 3 4\n'],
    },
    {
        'topic_slug': 'binary-search',
        'slug': 'search-rotated-array',
        'title': 'Search in Rotated Sorted Array',
        'difficulty': 'Medium',
        'pattern': 'Modified Binary Search',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Microsoft', 'Meta'],
        'placements': {'interview': (4, 1, 3)},
        'statement': 'An ascending array of N distinct integers was rotated at some pivot. Given this array and a target T, print the 0-based index of T, or `-1` if absent.',
        'input_format': 'First line: N and T. Second line: N rotated distinct integers.',
        'output_format': '0-based index of T, or `-1`.',
        'constraints': ['1 <= N <= 100000'],
        'examples': [
            {'input': '7 0\n4 5 6 7 0 1 2\n', 'output': '4\n', 'explanation': '0 is at index 4.'},
        ],
        'hints': [
            'At any mid, either [lo..mid] is sorted (`a[lo] <= a[mid]`) or [mid..hi] is sorted.',
            'Check whether T falls strictly inside the sorted half; if so keep that half, else take the other.',
        ],
        'discussion': ['Why do duplicates break O(log N) worst-case guarantees in rotated search?'],
        'editorial': 'Identify which half of mid is sorted and test if target lies within its bounds.\n\nTime: O(log N). Space: O(1).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, t = data[0], data[1]\n'
            'a = data[2:2 + n]\n'
            'lo, hi, ans = 0, n - 1, -1\n'
            'while lo <= hi:\n'
            '    mid = (lo + hi) // 2\n'
            '    if a[mid] == t: ans = mid; break\n'
            '    if a[lo] <= a[mid]:\n'
            '        if a[lo] <= t < a[mid]: hi = mid - 1\n'
            '        else: lo = mid + 1\n'
            '    else:\n'
            '        if a[mid] < t <= a[hi]: lo = mid + 1\n'
            '        else: hi = mid - 1\n'
            'print(ans)\n'
        ),
        'public_tests': ['7 0\n4 5 6 7 0 1 2\n', '7 3\n4 5 6 7 0 1 2\n'],
        'hidden_tests': ['1 5\n5\n', '2 1\n3 1\n', '5 5\n3 4 5 1 2\n'],
    },
    {
        'topic_slug': 'binary-search',
        'slug': 'koko-bananas',
        'title': 'Minimum Eating Speed (Binary Search on Answer)',
        'difficulty': 'Medium',
        'pattern': 'Binary Search on Answer',
        'est_minutes': 30,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Google', 'Amazon'],
        'placements': {'interview': (4, 2, 4)},
        'statement': 'There are N piles of bananas, where pile `i` has `p[i]` bananas. You have H hours (`H >= N`). Each hour you pick one pile and eat up to K bananas from it (no moving to another pile within the same hour). Find the minimum integer K so all piles are finished within H hours.',
        'input_format': 'First line: N and H. Second line: N positive integers.',
        'output_format': 'One integer: minimum speed K.',
        'constraints': ['1 <= N <= 100000', 'N <= H <= 10^9', '1 <= p[i] <= 10^9'],
        'examples': [
            {'input': '4 8\n3 6 7 11\n', 'output': '4\n', 'explanation': 'At K=4: ceil(3/4)+ceil(6/4)+ceil(7/4)+ceil(11/4) = 1+2+2+3 = 8 hours.'},
        ],
        'hints': ['For a candidate speed K, hours needed is sum((p + K - 1) // K). Binary search K in [1, max(piles)].'],
        'discussion': ['Why is `ceil(p / K)` computed safely with `(p + K - 1) // K` in integer arithmetic?'],
        'editorial': 'Binary search over eating speed K in [1, max(piles)] using monotonic feasibility.\n\nTime: O(N log M). Space: O(1).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, h = data[0], data[1]\n'
            'p = data[2:2 + n]\n'
            'lo, hi = 1, max(p)\n'
            'while lo < hi:\n'
            '    mid = (lo + hi) // 2\n'
            '    hours = sum((x + mid - 1) // mid for x in p)\n'
            '    if hours <= h: hi = mid\n'
            '    else: lo = mid + 1\n'
            'print(lo)\n'
        ),
        'public_tests': ['4 8\n3 6 7 11\n', '5 5\n30 11 23 4 20\n'],
        'hidden_tests': ['5 6\n30 11 23 4 20\n', '1 1\n1000000000\n', '3 100\n1 1 1\n'],
    },

    # ---- Topic 9: recursion-backtracking (3 new + factorial-recursive = 4)
    {
        'topic_slug': 'recursion-backtracking',
        'slug': 'climbing-stairs',
        'title': 'Climbing Stairs',
        'difficulty': 'Easy',
        'pattern': 'Recursion / Recurrence',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Amazon', 'Adobe'],
        'placements': {'exam': (4, 1, 2), 'interview': (5, 1, 1)},
        'statement': 'You are climbing a staircase with N steps. Each time you can climb 1 or 2 steps. In how many distinct ways can you reach the top?',
        'input_format': 'One integer N.',
        'output_format': 'One integer: number of distinct ways.',
        'constraints': ['1 <= N <= 45'],
        'examples': [
            {'input': '3\n', 'output': '3\n', 'explanation': '1+1+1, 1+2, 2+1.'},
        ],
        'hints': ['Ways to reach step n is ways(n - 1) + ways(n - 2). Memoize or loop iteratively so it does not time out at N = 45!'],
        'discussion': ['Why does naive un-memoized recursion time out for N = 45?'],
        'editorial': 'Fibonacci recurrence computed iteratively in O(N) time and O(1) space.\n\nTime: O(N). Space: O(1).',
        'solution': (
            'import sys\n'
            'n = int(sys.stdin.readline())\n'
            'a, b = 1, 1\n'
            'for _ in range(n - 1):\n    a, b = b, a + b\n'
            'print(b)\n'
        ),
        'public_tests': ['2\n', '3\n'],
        'hidden_tests': ['1\n', '5\n', '10\n', '30\n', '45\n'],
    },
    {
        'topic_slug': 'recursion-backtracking',
        'slug': 'generate-parentheses',
        'title': 'Generate Balanced Parentheses',
        'difficulty': 'Medium',
        'pattern': 'Backtracking',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Meta', 'Google', 'Amazon'],
        'placements': {'interview': (2, 2, 10), 'exam': (4, 2, 3)},
        'statement': 'Given N pairs of parentheses, generate and print all combinations of well-formed parentheses in lexicographical order (where `(` comes before `)`).',
        'input_format': 'One integer N.',
        'output_format': 'One valid string per line in lexicographical order.',
        'constraints': ['1 <= N <= 8'],
        'examples': [
            {'input': '2\n', 'output': '(())\n()()\n', 'explanation': 'All balanced strings of 2 pairs.'},
        ],
        'hints': ['Track `opened` and `closed` counts. Add `(` if `opened < N`, then add `)` if `closed < opened`.'],
        'discussion': ['Why does trying `(` before `)` naturally produce lexicographical order?'],
        'editorial': 'DFS backtracking maintaining 0 <= closed <= opened <= N.\n\nTime: Catalan(N). Space: O(N) recursion stack.',
        'solution': (
            'import sys\n'
            'n = int(sys.stdin.readline())\n'
            'res, buf = [], []\n'
            'def dfs(o, c):\n'
            '    if len(buf) == 2 * n:\n        res.append("".join(buf)); return\n'
            '    if o < n:\n        buf.append("("); dfs(o + 1, c); buf.pop()\n'
            '    if c < o:\n        buf.append(")"); dfs(o, c + 1); buf.pop()\n'
            'dfs(0, 0)\n'
            'print("\\n".join(res))\n'
        ),
        'public_tests': ['1\n', '2\n', '3\n'],
        'hidden_tests': ['4\n', '5\n', '6\n'],
    },
    {
        'topic_slug': 'recursion-backtracking',
        'slug': 'all-subsets',
        'title': 'Generate All Subsets (Power Set)',
        'difficulty': 'Medium',
        'pattern': 'Backtracking',
        'est_minutes': 25,
        'levels': ['Intermediate'],
        'companies': ['Amazon', 'Meta'],
        'placements': {'exam': (4, 2, 4), 'interview': (5, 2, 2)},
        'statement': 'Given N distinct integers, print all `2^N` subsets. Print each subset as space-separated elements in ascending order, sorted by subset length first and lexicographically on ties. Represent the empty subset as `EMPTY`.',
        'input_format': 'First line: N. Second line: N distinct integers.',
        'output_format': '2^N lines representing every subset.',
        'constraints': ['1 <= N <= 10'],
        'examples': [
            {'input': '2\n2 1\n', 'output': 'EMPTY\n1\n2\n1 2\n', 'explanation': 'Subsets ordered by length then values.'},
        ],
        'hints': ['Sort the input array first, backtrack all subsets, then sort by `(len(sub), sub)`.'],
        'discussion': ['Explain both the include/exclude recursion tree and the bitmask (0 .. 2^N - 1) approach.'],
        'editorial': 'Sort input, enumerate 2^N subsets via backtracking, and format sorted output.\n\nTime: O(N * 2^N). Space: O(N * 2^N).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'a = sorted(data[1:1 + data[0]])\n'
            'subs, path = [], []\n'
            'def dfs(i):\n'
            '    if i == len(a):\n        subs.append(list(path)); return\n'
            '    dfs(i + 1)\n'
            '    path.append(a[i]); dfs(i + 1); path.pop()\n'
            'dfs(0)\n'
            'subs.sort(key=lambda s: (len(s), s))\n'
            'print("\\n".join(" ".join(map(str, s)) if s else "EMPTY" for s in subs))\n'
        ),
        'public_tests': ['2\n2 1\n', '1\n5\n'],
        'hidden_tests': ['3\n1 2 3\n', '4\n-1 0 2 5\n'],
    },
]
