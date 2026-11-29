"""Problem bank, batch 2: ten interview-pattern problems (arrays, two pointers, sliding window,
stack, hashing, dynamic programming, grids, sorting).

Same format as problems_seed.PROBLEMS. problems_seed.py appends this list to its own."""
import random

_rng = random.Random(4242)


def _line(values):
    return ' '.join(map(str, values))


# ---------------------------------------------------------------- generated test inputs

_KADANE_RANDOM = [_rng.randint(-10000, 10000) for _ in range(20000)]
_KADANE_NEG = [-_rng.randint(1, 10000) for _ in range(20000)]

_WATER_RANDOM = [_rng.randint(0, 10000) for _ in range(20000)]
_WATER_RAMP = [i % 10001 for i in range(20000)]

_CHARS = 'abcdefghijklmnopqrstuvwxyz0123456789'
_UNIQUE_RANDOM = ''.join(_rng.choice(_CHARS) for _ in range(100000))
_UNIQUE_REPEAT = 'abc' * 33333

_WINDOW_RANDOM = [_rng.randint(-10000, 10000) for _ in range(20000)]

_TEMPS_FALLING = sorted((_rng.randint(30, 100) for _ in range(20000)), reverse=True)
_TEMPS_RANDOM = [_rng.randint(30, 100) for _ in range(20000)]

_FREQ_SKEWED = [int(_rng.triangular(-1000, 1000, 0)) for _ in range(20000)]
_FREQ_TIES = [(i % 50) - 25 for i in range(20000)]

_ROBBER_RANDOM = [_rng.randint(0, 1000) for _ in range(20000)]
_ROBBER_ONES = [1000] * 20000


def _grid(rows, cols, p):
    return '\n'.join(''.join('1' if _rng.random() < p else '0' for _ in range(cols)) for _ in range(rows))


def _grid_input(text):
    lines = text.split('\n')
    return f'{len(lines)} {len(lines[0])}\n{text}\n'


_GRID_HALF = _grid_input(_grid(300, 300, 0.5))
_GRID_SPARSE = _grid_input(_grid(300, 300, 0.3))
_GRID_DENSE = _grid_input(_grid(300, 300, 0.62))
_GRID_CHECKER = _grid_input('\n'.join(''.join('1' if (r + c) % 2 == 0 else '0' for c in range(300)) for r in range(300)))
_GRID_LAND = _grid_input('\n'.join('1' * 300 for _ in range(300)))
_GRID_SNAKE = _grid_input('\n'.join(('1' * 300) if r % 2 == 0 else ('0' * 299 + '1' if r % 4 == 1 else '1' + '0' * 299)
                                    for r in range(299)))


def _intervals_input(pairs):
    return f'{len(pairs)}\n' + '\n'.join(f'{a} {b}' for a, b in pairs) + '\n'


def _random_intervals(count, span, max_len):
    out = []
    for _ in range(count):
        a = _rng.randint(0, span)
        out.append((a, min(span, a + _rng.randint(0, max_len))))
    return out


_MERGE_SPARSE = _random_intervals(20000, 1000000, 20)
_MERGE_DENSE = _random_intervals(20000, 1000000, 400)


PROBLEMS = [
    # ------------------------------------------------------------ 1
    {
        'slug': 'best-streak',
        'title': 'Best Streak (Maximum Subarray)',
        'difficulty': 'Medium',
        'pattern': 'Kadane / DP',
        'est_minutes': 30,
        'levels': ['Beginner', 'Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (5, 1, 10), 'exam': (3, 2, 20)},
        'statement': (
            'A shop records its profit or loss for each of N days. A streak is a run of one or more days in a '
            'row. Print the largest total profit that any single streak can have.\n\n'
            'For example, for the daily results `2 -5 3 4 -1 2` the best streak is the last four days, '
            '3 + 4 - 1 + 2 = 8. The streak must contain at least one day, so if every day is a loss, the answer is '
            'the smallest loss.'),
        'input_format': 'The first line contains N.\nThe second line contains N integers, the daily results.',
        'output_format': 'One integer: the largest sum of a block of consecutive days.',
        'constraints': ['1 <= N <= 20000', '-10^4 <= each value <= 10^4'],
        'examples': [
            {'input': '6\n2 -5 3 4 -1 2\n', 'output': '8\n', 'explanation': 'Days 3 to 6 give 3 + 4 - 1 + 2 = 8.'},
            {'input': '3\n-4 -2 -7\n', 'output': '-2\n', 'explanation': 'Every streak loses money; the best is the single day with -2.'},
        ],
        'hints': [
            'Trying every start and every end works, but how many pairs is that when N = 20000?',
            'Think about the best streak that ends exactly at day i. It either continues the best streak that '
            'ended at day i - 1, or starts fresh at day i.',
            'Keep `current`, the best sum of a streak ending at the current day, and `best`, the largest value seen. '
            'For each x: current = max(x, current + x), then best = max(best, current).',
        ],
        'discussion': [
            'Why is it correct to throw away a running total as soon as it becomes negative?',
            'Follow-up: how would you also report the first and last day of the best streak?',
        ],
        'editorial': (
            'Let cur(i) be the best sum of a streak that ends at day i. Then cur(i) = max(a[i], cur(i - 1) + a[i]): '
            'either the streak was already running and we extend it, or the old part only hurts and we start again '
            'at i. The answer is the maximum of cur(i) over all i.\n\n'
            'Time: O(n). Space: O(1). Checking all pairs of ends is O(n^2), about 2 x 10^8 pairs at the largest size.'),
        'solution': (
            'import sys\n\n'
            'data = sys.stdin.read().split()\n'
            'n = int(data[0])\n'
            'a = list(map(int, data[1:1 + n]))\n'
            'best = cur = a[0]\n'
            'for x in a[1:]:\n'
            '    cur = max(x, cur + x)     # extend the streak, or start a new one here\n'
            '    best = max(best, cur)\n'
            'print(best)\n'),
        'public_tests': ['6\n2 -5 3 4 -1 2\n', '3\n-4 -2 -7\n', '1\n5\n'],
        'hidden_tests': ['1\n-3\n', '2\n-1 -1\n', '5\n1 2 3 4 5\n', '5\n5 -9 6 -2 3\n', '7\n-2 1 -3 4 -1 2 1\n',
                         '4\n0 0 0 0\n', '6\n10000 -10000 10000 -10000 10000 -10000\n',
                         f'20000\n{_line(_KADANE_RANDOM)}\n', f'20000\n{_line(_KADANE_NEG)}\n'],
        'time_limit_ms': 3000,
    },

    # ------------------------------------------------------------ 2
    {
        'slug': 'widest-container',
        'title': 'Widest Water Container',
        'difficulty': 'Medium',
        'pattern': 'Two Pointers',
        'est_minutes': 30,
        'levels': ['Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (2, 1, 10)},
        'statement': (
            'N vertical walls stand in a row. Wall i has height h[i] and sits at position i. Pick any two different '
            'walls and use them as the sides of a water tank. The tank is as wide as the distance between the walls '
            'and as tall as the shorter of the two walls.\n\n'
            'Print the largest amount of area, that is (distance) x (shorter height), that any pair of walls can hold.'),
        'input_format': 'The first line contains N.\nThe second line contains N integers, the heights.',
        'output_format': 'One integer: the largest area.',
        'constraints': ['2 <= N <= 20000', '0 <= each height <= 10^4'],
        'examples': [
            {'input': '6\n1 8 6 2 5 4\n', 'output': '16\n',
             'explanation': 'Walls at positions 1 and 5 (heights 8 and 4): distance 4, shorter height 4, area 16.'},
            {'input': '2\n3 3\n', 'output': '3\n', 'explanation': 'Only one pair exists: distance 1, height 3.'},
        ],
        'hints': [
            'Checking every pair costs O(N^2). Can you start with the widest pair and decide which wall to give up?',
            'Start with the two outermost walls. The shorter wall limits the area, so moving the taller wall inward '
            'can never help, because the width shrinks and the height stays limited by the short wall.',
            'Keep i = 0 and j = N - 1. Record min(h[i], h[j]) x (j - i). Then move the pointer that points at the '
            'shorter wall one step inward. Repeat until the pointers meet.',
        ],
        'discussion': [
            'Why can the pointer at the taller wall never lead to a better answer while the shorter wall stays?',
            'What happens when both walls have the same height?',
        ],
        'editorial': (
            'Begin with the widest pair. Whatever wall is shorter caps the height, so keeping it and moving the '
            'other wall inward only reduces the width. Therefore the shorter wall can be discarded safely. '
            'Each step removes one wall, so there are at most N - 1 steps.\n\n'
            'Time: O(n). Space: O(1).'),
        'solution': (
            'import sys\n\n'
            'data = sys.stdin.read().split()\n'
            'n = int(data[0])\n'
            'h = list(map(int, data[1:1 + n]))\n'
            'i, j, best = 0, n - 1, 0\n'
            'while i < j:\n'
            '    best = max(best, min(h[i], h[j]) * (j - i))\n'
            '    if h[i] < h[j]:               # the shorter wall cannot do better, drop it\n'
            '        i += 1\n'
            '    else:\n'
            '        j -= 1\n'
            'print(best)\n'),
        'public_tests': ['6\n1 8 6 2 5 4\n', '2\n3 3\n', '5\n4 3 2 1 4\n'],
        'hidden_tests': ['2\n0 0\n', '2\n1 10000\n', '3\n5 1 5\n', '4\n1 2 4 3\n', '9\n1 8 6 2 5 4 8 3 7\n',
                         '5\n1 1 1 1 1\n', '6\n9 1 1 1 1 9\n', f'20000\n{_line(_WATER_RANDOM)}\n',
                         f'20000\n{_line(_WATER_RAMP)}\n'],
        'time_limit_ms': 3000,
    },

    # ------------------------------------------------------------ 3
    {
        'slug': 'longest-unique-run',
        'title': 'Longest Run Without Repeats',
        'difficulty': 'Medium',
        'pattern': 'Sliding Window',
        'est_minutes': 30,
        'levels': ['Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (3, 1, 10)},
        'statement': (
            'Given a string, find the length of the longest block of consecutive characters in which no character '
            'appears twice.\n\n'
            'For example, in `abcabcbb` the block `abc` has length 3 and no longer block avoids repeats.'),
        'input_format': 'One line containing the string S.',
        'output_format': 'One integer: the length of the longest block with all distinct characters.',
        'constraints': ['1 <= length of S <= 10^5', 'S contains only lowercase letters and digits'],
        'examples': [
            {'input': 'abcabcbb\n', 'output': '3\n', 'explanation': 'The longest repeat-free block is abc.'},
            {'input': 'bbbb\n', 'output': '1\n', 'explanation': 'Every block longer than 1 repeats b.'},
        ],
        'hints': [
            'How would you check one block for repeats? Then think about reusing that work for the next block.',
            'Keep a window [start, i] with no repeated character. When the next character is already inside the '
            'window, the start must move right.',
            'Store the last position of every character in a map. For each i: if S[i] was last seen at a position '
            '>= start, set start = last[S[i]] + 1. Then record last[S[i]] = i and update the best length i - start + 1.',
        ],
        'discussion': [
            'Why do we need the check "last position >= start" before moving the start?',
            'Follow-up: how would you print the block itself, not only its length?',
        ],
        'editorial': (
            'Slide a window over the string. The right end moves one step at a time. If the new character already '
            'sits inside the window, the left end jumps to just after its previous position. The window never '
            'contains a repeat, and the left end never moves backward.\n\n'
            'Time: O(n). Space: O(alphabet size).'),
        'solution': (
            'import sys\n\n'
            's = sys.stdin.readline().strip()\n'
            'last = {}\n'
            'start = best = 0\n'
            'for i, ch in enumerate(s):\n'
            '    if ch in last and last[ch] >= start:   # repeat inside the window\n'
            '        start = last[ch] + 1\n'
            '    last[ch] = i\n'
            '    best = max(best, i - start + 1)\n'
            'print(best)\n'),
        'public_tests': ['abcabcbb\n', 'bbbb\n', 'pwwkew\n'],
        'hidden_tests': ['a\n', 'ab\n', 'aa\n', 'abba\n', 'dvdf\n', 'abcdefghij\n', 'tmmzuxt\n', 'a1b2c3a1\n',
                         _UNIQUE_RANDOM + '\n', _UNIQUE_REPEAT + '\n'],
    },

    # ------------------------------------------------------------ 4
    {
        'slug': 'best-window-sum',
        'title': 'Best Window of K Days',
        'difficulty': 'Easy',
        'pattern': 'Sliding Window',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (3, 1, 5), 'exam': (3, 2, 21)},
        'statement': (
            'A website records its number of visitors (which can be adjusted by a correction, so values may be '
            'negative) for N days. Find the largest total over any K consecutive days.'),
        'input_format': 'The first line contains N and K.\nThe second line contains N integers.',
        'output_format': 'One integer: the largest sum of K consecutive values.',
        'constraints': ['1 <= K <= N <= 20000', '-10^4 <= each value <= 10^4'],
        'examples': [
            {'input': '6 3\n1 4 2 10 2 3\n', 'output': '16\n', 'explanation': 'The days 4 2 10 add up to 16.'},
            {'input': '4 2\n-1 -2 -3 -4\n', 'output': '-3\n', 'explanation': 'The best pair is -1 and -2.'},
        ],
        'hints': [
            'Adding K numbers for every start position repeats a lot of work. What changes when the window moves '
            'by one day?',
            'When the window slides one step, one value leaves on the left and one new value enters on the right. '
            'You can update the sum instead of recomputing it.',
            'Compute the sum of the first K values. Then for i from K to N - 1 add a[i] and subtract a[i - K]. '
            'Keep the largest sum you see.',
        ],
        'discussion': [
            'How many additions does the sliding method do, compared with recomputing every window?',
            'Follow-up: how would you find the smallest window sum instead?',
        ],
        'editorial': (
            'Maintain the sum of the current window. Moving the window right by one adds the new element and '
            'removes the oldest one. That makes each step O(1).\n\n'
            'Time: O(n). Space: O(1). Recomputing every window costs O(n x k).'),
        'solution': (
            'import sys\n\n'
            'data = sys.stdin.read().split()\n'
            'n, k = int(data[0]), int(data[1])\n'
            'a = list(map(int, data[2:2 + n]))\n'
            'window = sum(a[:k])\n'
            'best = window\n'
            'for i in range(k, n):\n'
            '    window += a[i] - a[i - k]     # one value enters, one leaves\n'
            '    best = max(best, window)\n'
            'print(best)\n'),
        'public_tests': ['6 3\n1 4 2 10 2 3\n', '4 2\n-1 -2 -3 -4\n', '1 1\n7\n'],
        'hidden_tests': ['3 3\n1 2 3\n', '3 1\n5 -1 9\n', '5 2\n0 0 0 0 0\n', '6 2\n10000 10000 -10000 -10000 5 5\n',
                         '7 4\n-5 8 -2 1 9 -3 4\n', '5 5\n-1 -1 -1 -1 -1\n', '8 3\n1 2 3 4 5 6 7 8\n',
                         f'20000 1000\n{_line(_WINDOW_RANDOM)}\n', f'20000 19999\n{_line(_WINDOW_RANDOM)}\n'],
        'time_limit_ms': 3000,
    },

    # ------------------------------------------------------------ 5
    {
        'slug': 'warmer-days',
        'title': 'Days Until a Warmer Day',
        'difficulty': 'Medium',
        'pattern': 'Monotonic Stack',
        'est_minutes': 35,
        'levels': ['Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (2, 1, 11), 'exam': (5, 2, 20)},
        'statement': (
            'You are given the temperature for each of N days. For every day, print how many days you have to '
            'wait until a strictly warmer day arrives. If no later day is warmer, print 0 for that day.\n\n'
            'For example, for the temperatures `73 74 75 71 69 72 76 73` the answers are `1 1 4 2 1 1 0 0`.'),
        'input_format': 'The first line contains N.\nThe second line contains N integers, the temperatures.',
        'output_format': 'One line with N integers separated by single spaces.',
        'constraints': ['1 <= N <= 20000', '30 <= each temperature <= 100'],
        'examples': [
            {'input': '8\n73 74 75 71 69 72 76 73\n', 'output': '1 1 4 2 1 1 0 0\n',
             'explanation': 'Day 3 (75) waits until day 7 (76), which is 4 days later.'},
            {'input': '3\n50 40 30\n', 'output': '0 0 0\n', 'explanation': 'It only gets colder.'},
        ],
        'hints': [
            'For each day you could scan forward until you find a warmer one. When is that very slow?',
            'Days that are still waiting for a warmer day have temperatures that never increase, if you read them '
            'in the order they arrived. Keep those waiting days in a stack.',
            'Go through the days in order, keeping a stack of day numbers whose answer is not known yet. For day i: '
            'while the stack is not empty and the temperature on top is lower than today, pop that day j and set '
            'its answer to i - j. Then push i.',
        ],
        'discussion': [
            'Each day is pushed once and popped at most once. What does that tell you about the total running time?',
            'Follow-up: how would you find the next day that is warmer or equal?',
        ],
        'editorial': (
            'The stack holds the days that are still waiting. Their temperatures never go up from bottom to top, '
            'because any day that is lower than a newer day would already have been answered. A warmer day answers '
            'all the colder waiting days at once.\n\n'
            'Time: O(n), since every day enters and leaves the stack at most once. Space: O(n). Scanning '
            'forward for each day is O(n^2) when the temperatures fall.'),
        'solution': (
            'import sys\n\n'
            'data = sys.stdin.read().split()\n'
            'n = int(data[0])\n'
            't = list(map(int, data[1:1 + n]))\n'
            'answer = [0] * n\n'
            'waiting = []                      # days that have not found a warmer day yet\n'
            'for i, temp in enumerate(t):\n'
            '    while waiting and t[waiting[-1]] < temp:\n'
            '        j = waiting.pop()\n'
            '        answer[j] = i - j\n'
            '    waiting.append(i)\n'
            "print(' '.join(map(str, answer)))\n"),
        'public_tests': ['8\n73 74 75 71 69 72 76 73\n', '3\n50 40 30\n', '1\n60\n'],
        'hidden_tests': ['2\n30 31\n', '2\n31 30\n', '4\n70 70 70 70\n', '5\n30 40 50 60 70\n', '5\n70 60 50 40 30\n',
                         '6\n55 38 53 81 61 93\n', '7\n89 62 70 58 47 47 46\n', f'20000\n{_line(_TEMPS_FALLING)}\n',
                         f'20000\n{_line(_TEMPS_RANDOM)}\n'],
        'time_limit_ms': 3000,
    },

    # ------------------------------------------------------------ 6
    {
        'slug': 'most-frequent-values',
        'title': 'Most Frequent Values',
        'difficulty': 'Medium',
        'pattern': 'Hash Map + Sorting',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (1, 1, 12), 'interest': (2, 2, 12)},
        'statement': (
            'Given a list of integers and a number K, print the K values that occur most often.\n\n'
            'Print them in order from the most frequent to the least frequent. When two values occur the same '
            'number of times, the smaller value comes first. K is never larger than the number of distinct values.'),
        'input_format': 'The first line contains N and K.\nThe second line contains N integers.',
        'output_format': 'One line with K integers separated by single spaces.',
        'constraints': ['1 <= N <= 20000', '1 <= K <= number of distinct values', '-1000 <= each value <= 1000'],
        'examples': [
            {'input': '8 2\n1 1 1 2 2 3 3 3\n', 'output': '1 3\n', 'explanation': '1 and 3 both occur 3 times, and 1 is smaller.'},
            {'input': '5 3\n4 4 5 6 6\n', 'output': '4 6 5\n', 'explanation': '4 and 6 occur twice (4 first), then 5 once.'},
        ],
        'hints': [
            'What do you need to know about each value before you can compare them?',
            'Count how many times each value appears, using a map from value to count.',
            'Build a list of (value, count) pairs and sort it by count descending, then by value ascending. Print '
            'the values of the first K pairs.',
        ],
        'discussion': [
            'How does your program decide between two values with equal counts?',
            'Follow-up: if there were millions of distinct values and a small K, could a heap beat sorting everything?',
        ],
        'editorial': (
            'First pass: count occurrences in a hash map. Second step: sort the distinct values by (-count, value) '
            'and take the first K.\n\n'
            'Time: O(n + d log d) for d distinct values. Space: O(d).'),
        'solution': (
            'import sys\n'
            'from collections import Counter\n\n'
            'data = sys.stdin.read().split()\n'
            'n, k = int(data[0]), int(data[1])\n'
            'counts = Counter(map(int, data[2:2 + n]))\n'
            'ranked = sorted(counts, key=lambda v: (-counts[v], v))   # most frequent first, ties by value\n'
            "print(' '.join(map(str, ranked[:k])))\n"),
        'public_tests': ['8 2\n1 1 1 2 2 3 3 3\n', '5 3\n4 4 5 6 6\n', '1 1\n9\n'],
        'hidden_tests': ['4 1\n7 7 7 7\n', '4 4\n1 2 3 4\n', '6 2\n-1 -1 -2 -2 -3 -3\n', '7 3\n5 5 5 5 1 1 1\n',
                         '10 2\n1 2 3 4 5 6 7 8 9 10\n', '9 3\n3 3 2 2 1 1 0 0 0\n', '5 2\n-1000 1000 1000 -1000 0\n',
                         f'20000 10\n{_line(_FREQ_SKEWED)}\n', f'20000 7\n{_line(_FREQ_TIES)}\n'],
        'time_limit_ms': 3000,
    },

    # ------------------------------------------------------------ 7
    {
        'slug': 'fewest-coins',
        'title': 'Fewest Coins',
        'difficulty': 'Medium',
        'pattern': 'Dynamic Programming',
        'est_minutes': 40,
        'levels': ['Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (5, 1, 11)},
        'statement': (
            'A shop has coins of N different values and an unlimited number of each. You must pay exactly A rupees. '
            'Print the smallest number of coins that add up to A, or -1 if the amount cannot be paid exactly.\n\n'
            'Always taking the biggest coin that fits does not always work. With coins 1, 3 and 4, the amount 6 '
            'needs two coins (3 + 3), not three (4 + 1 + 1).'),
        'input_format': 'The first line contains N and A.\nThe second line contains the N coin values.',
        'output_format': 'One integer: the minimum number of coins, or -1.',
        'constraints': ['1 <= N <= 20', '0 <= A <= 10^4', '1 <= each coin value <= 10^4'],
        'examples': [
            {'input': '3 6\n1 3 4\n', 'output': '2\n', 'explanation': '3 + 3 = 6 uses two coins.'},
            {'input': '2 7\n2 4\n', 'output': '-1\n', 'explanation': 'Every amount made from 2 and 4 is even.'},
        ],
        'hints': [
            'Trying every combination of coins grows very fast. Can you reuse the answer for smaller amounts?',
            'Let best[x] be the fewest coins that make exactly x. The last coin used must be one of the coin values.',
            'Set best[0] = 0 and every other best[x] to "impossible". For each amount x from 1 to A and each coin c '
            'with c <= x: best[x] = min(best[x], best[x - c] + 1). The answer is best[A], or -1 if it stayed impossible.',
        ],
        'discussion': [
            'Why does the greedy rule "always take the largest coin" fail for the coins 1, 3, 4 and amount 6?',
            'What should your program print for A = 0?',
        ],
        'editorial': (
            'This is a classic dynamic programming problem. The fewest coins for amount x is one more than the '
            'fewest coins for x - c, minimised over the coins c. Building the table from 0 up to A solves each '
            'sub-amount once.\n\n'
            'Time: O(A x N). Space: O(A). Plain recursion without remembering results takes exponential time.'),
        'solution': (
            'import sys\n\n'
            'data = sys.stdin.read().split()\n'
            'n, amount = int(data[0]), int(data[1])\n'
            'coins = list(map(int, data[2:2 + n]))\n'
            'INF = float("inf")\n'
            'best = [0] + [INF] * amount        # best[x] = fewest coins that make exactly x\n'
            'for x in range(1, amount + 1):\n'
            '    for c in coins:\n'
            '        if c <= x and best[x - c] + 1 < best[x]:\n'
            '            best[x] = best[x - c] + 1\n'
            'print(-1 if best[amount] == INF else best[amount])\n'),
        'public_tests': ['3 6\n1 3 4\n', '2 7\n2 4\n', '1 0\n5\n'],
        'hidden_tests': ['1 3\n2\n', '1 10\n5\n', '3 11\n1 2 5\n', '2 3\n2 4\n', '4 100\n1 5 10 25\n',
                         '3 10000\n1 7 9973\n', '2 9999\n2 10000\n', '5 6249\n83 186 408 419 1\n',
                         '20 9991\n3 7 11 13 17 19 23 29 31 37 41 43 47 53 59 61 67 71 73 79\n'],
        'time_limit_ms': 3000,
    },

    # ------------------------------------------------------------ 8
    {
        'slug': 'no-neighbours-sum',
        'title': 'Largest Sum With No Neighbours',
        'difficulty': 'Medium',
        'pattern': 'Dynamic Programming',
        'est_minutes': 30,
        'levels': ['Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (5, 1, 10)},
        'statement': (
            'A street has N houses in a row, and house i holds v[i] rupees. You may collect the money from any set '
            'of houses, but you may not take two houses that are next to each other.\n\n'
            'Print the largest total you can collect.'),
        'input_format': 'The first line contains N.\nThe second line contains N integers, the amounts.',
        'output_format': 'One integer: the largest total.',
        'constraints': ['1 <= N <= 20000', '0 <= each amount <= 1000'],
        'examples': [
            {'input': '4\n1 2 3 1\n', 'output': '4\n', 'explanation': 'Take houses 1 and 3: 1 + 3 = 4.'},
            {'input': '5\n2 7 9 3 1\n', 'output': '12\n', 'explanation': 'Take houses 1, 3 and 5: 2 + 9 + 1 = 12.'},
        ],
        'hints': [
            'For the last house you have just two choices. What does each choice leave you with?',
            'Let best(i) be the answer for the first i houses. Either you skip house i, or you take it and must '
            'skip house i - 1.',
            'best(i) = max(best(i - 1), best(i - 2) + v[i]). You only need the last two values, so keep two '
            'variables and update them as you walk along the street.',
        ],
        'discussion': [
            'Why does the answer for house i only depend on the two previous answers?',
            'Follow-up: what changes if the houses are arranged in a circle, so the first and last are neighbours?',
        ],
        'editorial': (
            'Define best(i) as the maximum for the first i houses. If house i is skipped, the result is best(i - 1). '
            'If it is taken, house i - 1 is forbidden, so the result is best(i - 2) + v[i]. Take the larger. '
            'Rolling two variables keeps the memory constant.\n\n'
            'Time: O(n). Space: O(1). Trying every subset is 2^n.'),
        'solution': (
            'import sys\n\n'
            'data = sys.stdin.read().split()\n'
            'n = int(data[0])\n'
            'v = list(map(int, data[1:1 + n]))\n'
            'prev = cur = 0                    # best for the first i - 1 and the first i houses\n'
            'for x in v:\n'
            '    prev, cur = cur, max(cur, prev + x)\n'
            'print(cur)\n'),
        'public_tests': ['4\n1 2 3 1\n', '5\n2 7 9 3 1\n', '1\n8\n'],
        'hidden_tests': ['2\n5 9\n', '2\n9 5\n', '3\n0 0 0\n', '3\n5 1 5\n', '6\n10 1 1 10 1 1\n', '4\n1000 1 1 1000\n',
                         '7\n6 7 1 30 8 2 4\n', f'20000\n{_line(_ROBBER_RANDOM)}\n', f'20000\n{_line(_ROBBER_ONES)}\n'],
        'time_limit_ms': 3000,
    },

    # ------------------------------------------------------------ 9
    {
        'slug': 'count-islands',
        'title': 'Count the Islands',
        'difficulty': 'Medium',
        'pattern': 'Graph Traversal (BFS/DFS)',
        'est_minutes': 40,
        'levels': ['Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (6, 1, 10)},
        'statement': (
            'A map is a grid of R rows and C columns. Each cell is `1` (land) or `0` (water). An island is a group '
            'of land cells connected through shared edges: up, down, left or right. Diagonal cells are not '
            'connected.\n\n'
            'Print the number of islands.'),
        'input_format': 'The first line contains R and C.\nThen R lines follow, each a string of C characters (0 or 1) with no spaces.',
        'output_format': 'One integer: the number of islands.',
        'constraints': ['1 <= R, C <= 300'],
        'examples': [
            {'input': '4 5\n11000\n11000\n00100\n00011\n', 'output': '3\n', 'explanation': 'Top-left block, the single cell in the middle, and the bottom-right pair.'},
            {'input': '2 2\n10\n01\n', 'output': '2\n', 'explanation': 'The two land cells touch only at a corner.'},
        ],
        'hints': [
            'Pick any land cell. Which other cells belong to the same island?',
            'Start from an unvisited land cell, visit every land cell reachable from it, and mark them all as '
            'visited. Each time you have to start a new search, you found a new island.',
            'Use a queue (BFS) or an explicit stack. Scan the grid. At each unvisited 1, add 1 to the island count '
            'and flood-fill its four neighbours repeatedly. Avoid deep recursion: a single island can have 90,000 cells.',
        ],
        'discussion': [
            'Why is a visited marker needed, and where can you store it without a second grid?',
            'Follow-up: how would you find the size of the biggest island? What if diagonals also connected cells?',
        ],
        'editorial': (
            'Every land cell belongs to exactly one island. Scan the grid; when you meet a land cell that has not '
            'been visited, you have found a new island, and a flood fill (BFS or DFS) marks all of its cells so '
            'they are not counted again.\n\n'
            'Time: O(R x C), since each cell is visited a constant number of times. Space: O(R x C) in the worst case '
            'for the queue. A recursive DFS can overflow the call stack on large islands, so iterate.'),
        'solution': (
            'import sys\n'
            'from collections import deque\n\n'
            'lines = sys.stdin.read().split()\n'
            'rows, cols = int(lines[0]), int(lines[1])\n'
            'grid = [list(lines[2 + r]) for r in range(rows)]\n'
            'islands = 0\n'
            'for r in range(rows):\n'
            '    for c in range(cols):\n'
            "        if grid[r][c] != '1':\n"
            '            continue\n'
            '        islands += 1                  # a new island starts here\n'
            "        grid[r][c] = '0'              # mark as visited\n"
            '        queue = deque([(r, c)])\n'
            '        while queue:\n'
            '            y, x = queue.popleft()\n'
            '            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):\n'
            "                if 0 <= ny < rows and 0 <= nx < cols and grid[ny][nx] == '1':\n"
            "                    grid[ny][nx] = '0'\n"
            '                    queue.append((ny, nx))\n'
            'print(islands)\n'),
        'public_tests': ['4 5\n11000\n11000\n00100\n00011\n', '2 2\n10\n01\n', '1 1\n1\n'],
        'hidden_tests': ['1 1\n0\n', '1 5\n10101\n', '5 1\n1\n0\n1\n1\n0\n', '3 3\n111\n101\n111\n',
                         '3 3\n101\n010\n101\n', '4 4\n1111\n0000\n1111\n0000\n', _GRID_HALF, _GRID_SPARSE, _GRID_DENSE,
                         _GRID_CHECKER, _GRID_LAND, _GRID_SNAKE],
        'time_limit_ms': 3000,
    },

    # ------------------------------------------------------------ 10
    {
        'slug': 'merge-intervals',
        'title': 'Merge Overlapping Intervals',
        'difficulty': 'Medium',
        'pattern': 'Sorting',
        'est_minutes': 30,
        'levels': ['Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (1, 1, 13), 'exam': (5, 2, 21)},
        'statement': (
            'You are given N intervals, each written as a start and an end (start <= end). Two intervals overlap if '
            'they share at least one point, so `[1, 3]` and `[3, 5]` overlap because both contain 3.\n\n'
            'Merge all overlapping intervals and print the result: the smallest set of intervals that covers the '
            'same points, with no two of them overlapping. Print them in increasing order of start.'),
        'input_format': 'The first line contains N.\nThen N lines follow, each with two integers: the start and the end.',
        'output_format': 'One line per merged interval, written as `start end`, in increasing order of start.',
        'constraints': ['1 <= N <= 20000', '0 <= start <= end <= 10^6'],
        'examples': [
            {'input': '4\n1 3\n2 6\n8 10\n15 18\n', 'output': '1 6\n8 10\n15 18\n', 'explanation': '[1, 3] and [2, 6] overlap and become [1, 6].'},
            {'input': '2\n1 4\n4 5\n', 'output': '1 5\n', 'explanation': 'They touch at 4, which counts as overlapping.'},
        ],
        'hints': [
            'If the intervals were in a random order, which intervals would you have to compare with each other?',
            'Sort the intervals by start. After sorting, an interval can only overlap the group that comes right '
            'before it.',
            'Keep a current merged interval. For each next interval in sorted order: if its start is <= the current '
            'end, extend the current end to the larger of the two ends. Otherwise print the current interval and '
            'start a new one.',
        ],
        'discussion': [
            'Why is it enough to compare each interval with only the last merged one?',
            'Follow-up: given the merged intervals, how would you test whether a single point is covered?',
        ],
        'editorial': (
            'Sorting by start puts overlapping intervals next to each other. A single sweep then either extends '
            'the current group (the next start is not past its end) or closes it and begins another.\n\n'
            'Time: O(n log n) for the sort, O(n) for the sweep. Space: O(n). Comparing every pair first is O(n^2).'),
        'solution': (
            'import sys\n\n'
            'data = sys.stdin.read().split()\n'
            'n = int(data[0])\n'
            'pairs = sorted((int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(n))\n'
            'merged = []\n'
            'for start, end in pairs:\n'
            '    if merged and start <= merged[-1][1]:     # overlaps the last group, so extend it\n'
            '        merged[-1][1] = max(merged[-1][1], end)\n'
            '    else:\n'
            '        merged.append([start, end])\n'
            "print('\\n'.join(f'{a} {b}' for a, b in merged))\n"),
        'public_tests': ['4\n1 3\n2 6\n8 10\n15 18\n', '2\n1 4\n4 5\n', '1\n5 5\n'],
        'hidden_tests': ['2\n1 2\n3 4\n', '2\n3 4\n1 2\n', '3\n1 10\n2 3\n4 5\n', '3\n0 0\n0 0\n0 0\n',
                         '5\n5 6\n1 2\n3 4\n2 3\n4 5\n', '4\n1000000 1000000\n0 0\n0 1000000\n7 8\n',
                         '6\n10 12\n1 5\n6 9\n5 6\n20 25\n24 30\n', _intervals_input(_MERGE_SPARSE),
                         _intervals_input(_MERGE_DENSE)],
        'time_limit_ms': 3000,
    },
]