"""DSA coding problems (part 1): Basics, Arrays, Hashing, Two Pointers, Sliding Window (17 new)."""
import random


def _arr_input(arr, extra=None):
    head = f'{len(arr)} {extra}\n' if extra is not None else f'{len(arr)}\n'
    return head + ' '.join(map(str, arr)) + '\n'


def _rand_arr(seed, n, lo=-1000, hi=1000, extra=None):
    rng = random.Random(seed)
    return _arr_input([rng.randint(lo, hi) for _ in range(n)], extra)


PROBLEMS_DSA_1 = [
    # ---- Topic 1: programming-basics-complexity (2 new + fizzbuzz + sum-of-digits = 4)
    {
        'topic_slug': 'programming-basics-complexity',
        'slug': 'prime-check',
        'title': 'Prime Number Check',
        'difficulty': 'Easy',
        'pattern': 'Math & Trial Division',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['TCS', 'Infosys'],
        'placements': {'exam': (1, 1, 2), 'interest': (1, 2, 4)},
        'statement': 'Given a positive integer N, print `YES` if N is a prime number and `NO` otherwise.\n\nA prime number is greater than 1 and has no positive divisors other than 1 and itself.',
        'input_format': 'One line containing the integer N.',
        'output_format': '`YES` if N is prime, otherwise `NO`.',
        'constraints': ['1 <= N <= 10^12'],
        'examples': [
            {'input': '7\n', 'output': 'YES\n', 'explanation': '7 is divisible only by 1 and 7.'},
            {'input': '1\n', 'output': 'NO\n', 'explanation': '1 is not prime.'},
        ],
        'hints': [
            'If N has a factor larger than sqrt(N), what must its partner factor be?',
            'You only need to test divisors d from 2 up to floor(sqrt(N)).',
            'Handle N < 2 first, check d = 2, then loop odd d from 3 while d * d <= N.',
        ],
        'discussion': ['Why does checking up to sqrt(N) instead of N make N = 10^12 solvable in milliseconds?'],
        'editorial': 'Test d = 2, then odd d while d * d <= N.\n\nTime: O(sqrt(N)). Space: O(1).',
        'solution': (
            'import sys\n'
            'n = int(sys.stdin.readline())\n'
            'if n < 2:\n    print("NO")\n'
            'elif n == 2:\n    print("YES")\n'
            'elif n % 2 == 0:\n    print("NO")\n'
            'else:\n    d = 3\n    ok = True\n'
            '    while d * d <= n:\n'
            '        if n % d == 0:\n            ok = False\n            break\n'
            '        d += 2\n'
            '    print("YES" if ok else "NO")\n'
        ),
        'public_tests': ['7\n', '1\n', '36\n'],
        'hidden_tests': ['2\n', '3\n', '4\n', '49\n', '997\n', '999999937\n', '999999999989\n'],
    },
    {
        'topic_slug': 'programming-basics-complexity',
        'slug': 'second-largest',
        'title': 'Second Largest Distinct Element',
        'difficulty': 'Easy',
        'pattern': 'Single Pass',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Wipro', 'Cognizant'],
        'placements': {'exam': (3, 1, 1), 'interest': (1, 1, 5)},
        'statement': 'Given an array of N integers, print the second largest **distinct** value in the array. If all elements are equal (so no second largest distinct value exists), print `-1`.',
        'input_format': 'First line: integer N. Second line: N space-separated integers.',
        'output_format': 'One integer: the second largest distinct element, or `-1`.',
        'constraints': ['1 <= N <= 100000', '-10^9 <= a[i] <= 10^9'],
        'examples': [
            {'input': '5\n10 5 20 20 8\n', 'output': '10\n', 'explanation': 'Largest is 20, next largest distinct value is 10.'},
            {'input': '3\n7 7 7\n', 'output': '-1\n', 'explanation': 'Only one distinct value exists.'},
        ],
        'hints': [
            'Can you solve this in one pass without sorting?',
            'Keep two variables: `first` and `second`, initialized to None (or -infinity).',
            'When x > first, demote first to second and set first = x. When first > x > second, update second = x.',
        ],
        'discussion': ['Why do we ignore x == first instead of updating second?'],
        'editorial': 'Track the top two distinct values in a single O(N) pass.\n\nTime: O(N). Space: O(1).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'first = second = None\n'
            'for x in data[1:1 + data[0]]:\n'
            '    if first is None or x > first:\n'
            '        if first != x:\n            second = first\n            first = x\n'
            '    elif x < first and (second is None or x > second):\n'
            '        second = x\n'
            'print(-1 if second is None else second)\n'
        ),
        'public_tests': ['5\n10 5 20 20 8\n', '3\n7 7 7\n'],
        'hidden_tests': ['1\n42\n', '2\n-5 -2\n', '4\n-10 -10 -20 -30\n', _rand_arr(11, 200), _rand_arr(12, 50000, -10**9, 10**9)],
    },

    # ---- Topic 2: arrays-prefix-sums (4 new)
    {
        'topic_slug': 'arrays-prefix-sums',
        'slug': 'max-subarray-kadane',
        'title': 'Maximum Subarray Sum',
        'difficulty': 'Medium',
        'pattern': "Kadane's Algorithm",
        'est_minutes': 25,
        'levels': ['Beginner', 'Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Microsoft', 'Google'],
        'placements': {'interview': (1, 1, 2), 'exam': (3, 1, 2)},
        'statement': 'Given an integer array of length N, find the contiguous non-empty subarray with the largest sum and print that sum.',
        'input_format': 'First line: N. Second line: N space-separated integers.',
        'output_format': 'One integer: the maximum subarray sum.',
        'constraints': ['1 <= N <= 100000', '-10^9 <= a[i] <= 10^9'],
        'examples': [
            {'input': '9\n-2 1 -3 4 -1 2 1 -5 4\n', 'output': '6\n', 'explanation': 'Subarray [4, -1, 2, 1] has sum 6.'},
            {'input': '3\n-5 -2 -8\n', 'output': '-2\n', 'explanation': 'Single element [-2] is best when all numbers are negative.'},
        ],
        'hints': [
            'At index i, a subarray ending at i either extends the best subarray ending at i-1 or starts fresh at a[i].',
            'cur = max(a[i], cur + a[i]).',
            'Initialize both cur and best to a[0], not 0.',
        ],
        'discussion': ['How would you also print the start and end indices of the optimal subarray?'],
        'editorial': "Kadane's algorithm scans once maintaining the best sum ending here and overall.\n\nTime: O(N). Space: O(1).",
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'a = data[1:1 + data[0]]\n'
            'cur = best = a[0]\n'
            'for x in a[1:]:\n    cur = x if x > cur + x else cur + x\n    if cur > best: best = cur\n'
            'print(best)\n'
        ),
        'public_tests': ['9\n-2 1 -3 4 -1 2 1 -5 4\n', '3\n-5 -2 -8\n'],
        'hidden_tests': ['1\n0\n', '5\n1 2 3 4 5\n', '4\n-1 -2 -3 -4\n', _rand_arr(21, 500, -50, 50), _rand_arr(22, 80000, -10000, 10000)],
    },
    {
        'topic_slug': 'arrays-prefix-sums',
        'slug': 'move-zeroes',
        'title': 'Move Zeroes to End',
        'difficulty': 'Easy',
        'pattern': 'In-Place Write Pointer',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Meta', 'Amazon'],
        'placements': {'interview': (1, 2, 3), 'exam': (3, 2, 3)},
        'statement': 'Given N integers, move all `0`s to the end of the array while preserving the relative order of all non-zero elements. Print the resulting array.',
        'input_format': 'First line: N. Second line: N space-separated integers.',
        'output_format': 'N space-separated integers.',
        'constraints': ['1 <= N <= 100000'],
        'examples': [
            {'input': '5\n0 1 0 3 12\n', 'output': '1 3 12 0 0\n', 'explanation': 'Non-zero order 1, 3, 12 stays intact.'},
        ],
        'hints': [
            'Keep a `write` index starting at 0.',
            'Each time you see a non-zero element at `read`, swap it with `a[write]` and increment `write`.',
        ],
        'discussion': ['How many writes does the swap approach perform when most elements are zeroes?'],
        'editorial': 'Compact non-zeros to the front with a write pointer and fill trailing positions with 0.\n\nTime: O(N). Space: O(1) extra.',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'a = data[1:1 + data[0]]\n'
            'w = 0\n'
            'for r in range(len(a)):\n'
            '    if a[r] != 0:\n'
            '        a[w], a[r] = a[r], a[w]\n'
            '        w += 1\n'
            'print(*a)\n'
        ),
        'public_tests': ['5\n0 1 0 3 12\n', '1\n0\n'],
        'hidden_tests': ['4\n0 0 0 1\n', '4\n1 2 3 4\n', '5\n0 0 0 0 0\n', _rand_arr(31, 1000, -3, 3)],
    },
    {
        'topic_slug': 'arrays-prefix-sums',
        'slug': 'rotate-array',
        'title': 'Rotate Array Right by K',
        'difficulty': 'Medium',
        'pattern': 'Array Reversal',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Microsoft', 'Adobe'],
        'placements': {'interview': (1, 2, 4), 'exam': (3, 1, 4)},
        'statement': 'Given an array of N integers and a non-negative integer K, rotate the array to the right by K steps and print it.',
        'input_format': 'First line: N and K. Second line: N space-separated integers.',
        'output_format': 'N space-separated integers after rotation.',
        'constraints': ['1 <= N <= 100000', '0 <= K <= 10^9'],
        'examples': [
            {'input': '7 3\n1 2 3 4 5 6 7\n', 'output': '5 6 7 1 2 3 4\n', 'explanation': 'Last 3 elements move to the front.'},
        ],
        'hints': [
            'Rotating by N brings the array back to itself, so first take K = K % N.',
            'Reverse the entire array, then reverse the first K elements, then reverse the remaining N - K elements.',
        ],
        'discussion': ['Why does reversing three segments rotate in O(1) extra memory?'],
        'editorial': 'Reduce K %= N, then reverse [0..N-1], [0..K-1], and [K..N-1].\n\nTime: O(N). Space: O(1) extra.',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, k = data[0], data[1]\n'
            'a = data[2:2 + n]\n'
            'k %= n\n'
            'if k:\n    a = a[-k:] + a[:-k]\n'
            'print(*a)\n'
        ),
        'public_tests': ['7 3\n1 2 3 4 5 6 7\n', '4 6\n10 20 30 40\n'],
        'hidden_tests': ['5 0\n1 2 3 4 5\n', '5 5\n1 2 3 4 5\n', '1 1000000000\n9\n', _rand_arr(41, 50000, -100, 100, 12345)],
    },
    {
        'topic_slug': 'arrays-prefix-sums',
        'slug': 'subarray-sum-k',
        'title': 'Count Subarrays with Sum K',
        'difficulty': 'Medium',
        'pattern': 'Prefix Sum + Hash Map',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Meta', 'Google', 'Amazon'],
        'placements': {'interview': (1, 1, 5)},
        'statement': 'Given an integer array (which may contain negative numbers and zeroes) and an integer K, count the total number of contiguous subarrays whose sum equals K.',
        'input_format': 'First line: N and K. Second line: N space-separated integers.',
        'output_format': 'One integer: number of subarrays summing to K.',
        'constraints': ['1 <= N <= 100000', '-10^4 <= a[i] <= 10^4', '-10^9 <= K <= 10^9'],
        'examples': [
            {'input': '3 2\n1 1 1\n', 'output': '2\n', 'explanation': '[1,1] at indices (0..1) and (1..2).'},
            {'input': '3 0\n1 -1 0\n', 'output': '3\n', 'explanation': '[1,-1], [0], and [1,-1,0].'},
        ],
        'hints': [
            'Why does a sliding window fail when negative numbers are allowed?',
            'If running prefix sum is `pref`, any earlier prefix equal to `pref - K` forms a valid subarray ending here.',
            'Keep a frequency map `counts = {0: 1}`. Add `counts.get(pref - K, 0)` before incrementing `counts[pref]`.',
        ],
        'discussion': ['Why must counts[0] start at 1?'],
        'editorial': 'Track running prefix sum frequencies in a hash map.\n\nTime: O(N). Space: O(N).',
        'solution': (
            'import sys\nfrom collections import defaultdict\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, k = data[0], data[1]\n'
            'counts = defaultdict(int)\n'
            'counts[0] = 1\n'
            'pref = ans = 0\n'
            'for x in data[2:2 + n]:\n'
            '    pref += x\n'
            '    ans += counts[pref - k]\n'
            '    counts[pref] += 1\n'
            'print(ans)\n'
        ),
        'public_tests': ['3 2\n1 1 1\n', '3 0\n1 -1 0\n'],
        'hidden_tests': ['1 5\n5\n', '4 0\n0 0 0 0\n', '5 -2\n-1 -1 1 -1 -1\n', _rand_arr(51, 50000, -10, 10, 5)],
    },

    # ---- Topic 3: hashing-frequency-maps (3 new + two-sum = 4)
    {
        'topic_slug': 'hashing-frequency-maps',
        'slug': 'contains-duplicate',
        'title': 'Contains Duplicate',
        'difficulty': 'Easy',
        'pattern': 'Hash Set',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Apple', 'Amazon'],
        'placements': {'interview': (1, 1, 6), 'interest': (1, 1, 6)},
        'statement': 'Given N integers, print `YES` if any value appears at least twice, or `NO` if every element is distinct.',
        'input_format': 'First line: N. Second line: N space-separated integers.',
        'output_format': '`YES` or `NO`.',
        'constraints': ['1 <= N <= 100000', '-10^9 <= a[i] <= 10^9'],
        'examples': [
            {'input': '4\n1 2 3 1\n', 'output': 'YES\n', 'explanation': '1 appears twice.'},
            {'input': '4\n1 2 3 4\n', 'output': 'NO\n', 'explanation': 'All elements are unique.'},
        ],
        'hints': ['Use a hash set to remember seen numbers as you scan left to right.'],
        'discussion': ['Compare hash set O(N) time / O(N) space against sorting O(N log N) time / O(1) space.'],
        'editorial': 'Insert into a set and stop immediately if a value is already present.\n\nTime: O(N). Space: O(N).',
        'solution': (
            'import sys\n'
            'data = sys.stdin.read().split()\n'
            'n = int(data[0])\n'
            'nums = data[1:1 + n]\n'
            'print("YES" if len(set(nums)) < len(nums) else "NO")\n'
        ),
        'public_tests': ['4\n1 2 3 1\n', '4\n1 2 3 4\n'],
        'hidden_tests': ['1\n9\n', '2\n-5 -5\n', _rand_arr(61, 50000, -10**9, 10**9), _arr_input(list(range(50000)))],
    },
    {
        'topic_slug': 'hashing-frequency-maps',
        'slug': 'valid-anagram',
        'title': 'Valid Anagram',
        'difficulty': 'Easy',
        'pattern': 'Frequency Counting',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Google', 'Microsoft'],
        'placements': {'interview': (1, 1, 7), 'exam': (2, 1, 1)},
        'statement': 'Given two lowercase strings S and T, print `YES` if T is an anagram of S (uses the exact same characters with the same frequencies), and `NO` otherwise.',
        'input_format': 'Line 1: string S. Line 2: string T.',
        'output_format': '`YES` or `NO`.',
        'constraints': ['1 <= |S|, |T| <= 100000', 'S and T contain lowercase English letters.'],
        'examples': [
            {'input': 'anagram\nnagaram\n', 'output': 'YES\n', 'explanation': 'Both have 3 a, 1 g, 1 m, 1 n, 1 r.'},
            {'input': 'rat\ncar\n', 'output': 'NO\n', 'explanation': 'Different letters.'},
        ],
        'hints': [
            'If their lengths differ, they cannot be anagrams.',
            'Count character frequencies in a size-26 array: increment for S, decrement for T, then verify all 26 counts are 0.',
        ],
        'discussion': ['Why is a 26-element count array O(N) time and O(1) space compared to sorting O(N log N)?'],
        'editorial': 'Compare 26-bucket character frequency counts.\n\nTime: O(N). Space: O(1).',
        'solution': (
            'import sys\nfrom collections import Counter\n'
            's = sys.stdin.readline().strip()\n'
            't = sys.stdin.readline().strip()\n'
            'print("YES" if Counter(s) == Counter(t) else "NO")\n'
        ),
        'public_tests': ['anagram\nnagaram\n', 'rat\ncar\n'],
        'hidden_tests': ['a\na\n', 'ab\na\n', 'listen\nsilent\n', 'aabb\nabab\n', ('abc' * 20000) + '\n' + ('cba' * 20000) + '\n'],
    },
    {
        'topic_slug': 'hashing-frequency-maps',
        'slug': 'longest-consecutive-seq',
        'title': 'Longest Consecutive Sequence',
        'difficulty': 'Medium',
        'pattern': 'Hash Set Sequence Starts',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Google', 'Amazon', 'Meta'],
        'placements': {'interview': (1, 2, 8)},
        'statement': 'Given an unsorted array of N integers, find the length of the longest sequence of consecutive integers (e.g. 1, 2, 3, 4). Your algorithm should run in O(N) average time.',
        'input_format': 'First line: N. Second line: N space-separated integers.',
        'output_format': 'One integer: length of the longest consecutive sequence.',
        'constraints': ['0 <= N <= 100000', '-10^9 <= a[i] <= 10^9'],
        'examples': [
            {'input': '6\n100 4 200 1 3 2\n', 'output': '4\n', 'explanation': 'The consecutive elements are [1, 2, 3, 4].'},
        ],
        'hints': [
            'Put all numbers in a hash set `s`.',
            'Only start counting upward from `x` if `x - 1` is NOT in `s`.',
        ],
        'discussion': ['Why does the inner while loop run at most N times across the entire algorithm?'],
        'editorial': 'Start sequences only at elements where x - 1 is absent from the set.\n\nTime: O(N). Space: O(N).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            's = set(data[1:1 + data[0]])\n'
            'best = 0\n'
            'for x in s:\n'
            '    if x - 1 not in s:\n'
            '        y = x\n'
            '        while y in s:\n            y += 1\n'
            '        if y - x > best:\n            best = y - x\n'
            'print(best)\n'
        ),
        'public_tests': ['6\n100 4 200 1 3 2\n', '4\n9 1 4 7\n'],
        'hidden_tests': ['0\n\n', '1\n5\n', '5\n1 2 2 3 4\n', _rand_arr(71, 50000, 0, 60000)],
    },

    # ---- Topic 4: two-pointers (4 new)
    {
        'topic_slug': 'two-pointers',
        'slug': 'valid-palindrome',
        'title': 'Valid Palindrome (Alphanumeric)',
        'difficulty': 'Easy',
        'pattern': 'Opposite-Ends Pointers',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Meta', 'Microsoft'],
        'placements': {'interview': (2, 1, 2), 'exam': (2, 1, 2)},
        'statement': 'Given a line of text S, determine whether it is a palindrome after converting uppercase letters to lowercase and ignoring all non-alphanumeric characters. Print `YES` or `NO`.',
        'input_format': 'One line containing string S.',
        'output_format': '`YES` or `NO`.',
        'constraints': ['1 <= |S| <= 100000'],
        'examples': [
            {'input': 'A man, a plan, a canal: Panama\n', 'output': 'YES\n', 'explanation': '"amanaplanacanalpanama" reads the same forwards and backwards.'},
            {'input': 'race a car\n', 'output': 'NO\n', 'explanation': '"raceacar" is not a palindrome.'},
        ],
        'hints': ['Use left and right pointers, skipping characters that are not letters or digits.'],
        'discussion': ['Can you do this in O(1) extra space without allocating a filtered copy of the string?'],
        'editorial': 'Advance l and r inward, skipping non-alphanumeric characters and comparing lowercase forms.\n\nTime: O(N). Space: O(1).',
        'solution': (
            'import sys\n'
            's = sys.stdin.readline().rstrip("\\r\\n")\n'
            'l, r = 0, len(s) - 1\n'
            'ok = True\n'
            'while l < r:\n'
            '    if not s[l].isalnum(): l += 1\n'
            '    elif not s[r].isalnum(): r -= 1\n'
            '    elif s[l].lower() != s[r].lower(): ok = False; break\n'
            '    else: l += 1; r -= 1\n'
            'print("YES" if ok else "NO")\n'
        ),
        'public_tests': ['A man, a plan, a canal: Panama\n', 'race a car\n'],
        'hidden_tests': [' \n', '0P\n', 'ab_a\n', 'No lemon, no melon!\n', ('a' * 50000) + '!' + ('a' * 50000) + '\n'],
    },
    {
        'topic_slug': 'two-pointers',
        'slug': 'two-sum-sorted',
        'title': 'Two Sum in Sorted Array',
        'difficulty': 'Easy',
        'pattern': 'Opposite-Ends Pointers',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Amazon', 'Google'],
        'placements': {'interview': (2, 1, 3)},
        'statement': 'Given a **sorted** (non-decreasing) array of N integers and a target T, find the unique pair of 0-based indices `i < j` such that `a[i] + a[j] == T` using O(1) extra space.',
        'input_format': 'First line: N and T. Second line: N sorted integers.',
        'output_format': 'Two space-separated indices `i j` (with `i < j`).',
        'constraints': ['2 <= N <= 100000', 'Exactly one solution exists.'],
        'examples': [
            {'input': '4 9\n2 7 11 15\n', 'output': '0 1\n', 'explanation': '2 + 7 = 9.'},
        ],
        'hints': ['Start l = 0, r = N - 1. Compare a[l] + a[r] with T to decide which pointer moves.'],
        'discussion': ['Why can we safely discard a[l] when a[l] + a[r] < T?'],
        'editorial': 'Move l right if sum < T, r left if sum > T.\n\nTime: O(N). Space: O(1).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, t = data[0], data[1]\n'
            'a = data[2:2 + n]\n'
            'l, r = 0, n - 1\n'
            'while l < r:\n'
            '    s = a[l] + a[r]\n'
            '    if s == t: print(l, r); break\n'
            '    if s < t: l += 1\n'
            '    else: r -= 1\n'
        ),
        'public_tests': ['4 9\n2 7 11 15\n', '3 6\n2 3 4\n'],
        'hidden_tests': ['2 0\n-5 5\n', '5 -4\n-10 -3 -1 4 9\n', _arr_input(list(range(1, 50001)), 99999)],
    },
    {
        'topic_slug': 'two-pointers',
        'slug': 'container-most-water',
        'title': 'Container With Most Water',
        'difficulty': 'Medium',
        'pattern': 'Greedy Two Pointers',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Goldman Sachs', 'Google'],
        'placements': {'interview': (2, 1, 4)},
        'statement': 'Given N non-negative integers representing vertical line heights at positions 0..N-1, choose two lines that together with the x-axis hold the maximum amount of water. Print the maximum area.',
        'input_format': 'First line: N. Second line: N heights.',
        'output_format': 'One integer: maximum water area.',
        'constraints': ['2 <= N <= 100000', '0 <= h[i] <= 10^4'],
        'examples': [
            {'input': '9\n1 8 6 2 5 4 8 3 7\n', 'output': '49\n', 'explanation': 'Lines at index 1 (height 8) and 8 (height 7) give min(8,7) * 7 = 49.'},
        ],
        'hints': ['Area = min(h[l], h[r]) * (r - l). Moving the taller pointer can never increase area while width shrinks.'],
        'discussion': ['Prove why advancing the shorter pointer never skips the optimal pair.'],
        'editorial': 'Start at the widest ends and repeatedly step the shorter side inward.\n\nTime: O(N). Space: O(1).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'h = data[1:1 + data[0]]\n'
            'l, r, best = 0, len(h) - 1, 0\n'
            'while l < r:\n'
            '    area = (h[l] if h[l] < h[r] else h[r]) * (r - l)\n'
            '    if area > best: best = area\n'
            '    if h[l] < h[r]: l += 1\n'
            '    else: r -= 1\n'
            'print(best)\n'
        ),
        'public_tests': ['9\n1 8 6 2 5 4 8 3 7\n', '2\n1 1\n'],
        'hidden_tests': ['4\n0 0 5 5\n', '5\n5 4 3 2 1\n', _rand_arr(81, 60000, 0, 10000)],
    },
    {
        'topic_slug': 'two-pointers',
        'slug': 'three-sum',
        'title': 'Three Sum (Unique Triplets)',
        'difficulty': 'Medium',
        'pattern': 'Sort + Two Pointers',
        'est_minutes': 30,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Meta', 'Amazon', 'Microsoft'],
        'placements': {'interview': (2, 2, 5)},
        'statement': 'Given N integers, find all **unique** triplets `(a, b, c)` with `a <= b <= c` from distinct indices such that `a + b + c == 0`. Print each triplet on its own line in lexicographical order, or `NONE` if no such triplet exists.',
        'input_format': 'First line: N. Second line: N integers.',
        'output_format': 'Each unique triplet `a b c` per line in sorted order, or `NONE`.',
        'constraints': ['3 <= N <= 3000', '-10^5 <= a[i] <= 10^5'],
        'examples': [
            {'input': '6\n-1 0 1 2 -1 -4\n', 'output': '-1 -1 2\n-1 0 1\n', 'explanation': 'Two unique zero-sum triplets.'},
            {'input': '3\n1 2 3\n', 'output': 'NONE\n', 'explanation': 'No triplet sums to 0.'},
        ],
        'hints': [
            'Sort the array first.',
            'Fix a[i] (skipping duplicate a[i]), then run sorted two pointers on i+1..N-1.',
            'Also skip duplicate a[l] and a[r] after recording a match.',
        ],
        'discussion': ['Why can we stop the outer loop early as soon as a[i] > 0?'],
        'editorial': 'Sort and reduce each outer element to a sorted two-sum scan, skipping duplicates.\n\nTime: O(N^2). Space: O(1) extra.',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'a = sorted(data[1:1 + data[0]])\n'
            'n = len(a)\n'
            'out = []\n'
            'for i in range(n - 2):\n'
            '    if a[i] > 0: break\n'
            '    if i > 0 and a[i] == a[i - 1]: continue\n'
            '    l, r = i + 1, n - 1\n'
            '    while l < r:\n'
            '        s = a[i] + a[l] + a[r]\n'
            '        if s < 0: l += 1\n'
            '        elif s > 0: r -= 1\n'
            '        else:\n'
            '            out.append(f"{a[i]} {a[l]} {a[r]}")\n'
            '            l += 1; r -= 1\n'
            '            while l < r and a[l] == a[l - 1]: l += 1\n'
            '            while l < r and a[r] == a[r + 1]: r -= 1\n'
            'print("\\n".join(out) if out else "NONE")\n'
        ),
        'public_tests': ['6\n-1 0 1 2 -1 -4\n', '3\n1 2 3\n'],
        'hidden_tests': ['4\n0 0 0 0\n', '5\n-2 0 1 1 2\n', _rand_arr(91, 400, -50, 50)],
    },

    # ---- Topic 5: sliding-window (4 new)
    {
        'topic_slug': 'sliding-window',
        'slug': 'best-time-stock',
        'title': 'Best Time to Buy and Sell Stock',
        'difficulty': 'Easy',
        'pattern': 'Running Minimum',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Amazon', 'Goldman Sachs', 'Bloomberg'],
        'placements': {'interview': (3, 1, 1), 'interest': (1, 1, 7)},
        'statement': 'Given daily stock prices for N days, compute the maximum profit from buying on one day and selling on a later day. If no profit is possible, print `0`.',
        'input_format': 'First line: N. Second line: N integers (prices).',
        'output_format': 'One integer: maximum profit.',
        'constraints': ['1 <= N <= 100000', '0 <= price <= 10^9'],
        'examples': [
            {'input': '6\n7 1 5 3 6 4\n', 'output': '5\n', 'explanation': 'Buy at 1 (day 2), sell at 6 (day 5).'},
            {'input': '5\n7 6 4 3 1\n', 'output': '0\n', 'explanation': 'Prices only fall.'},
        ],
        'hints': ['Track the lowest price seen so far as you scan left to right.'],
        'discussion': ['How does this relate to Kadane’s algorithm on price differences?'],
        'editorial': 'Maintain min_price so far and maximize price - min_price.\n\nTime: O(N). Space: O(1).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'p = data[1:1 + data[0]]\n'
            'lo, best = p[0], 0\n'
            'for x in p:\n'
            '    if x < lo: lo = x\n'
            '    elif x - lo > best: best = x - lo\n'
            'print(best)\n'
        ),
        'public_tests': ['6\n7 1 5 3 6 4\n', '5\n7 6 4 3 1\n'],
        'hidden_tests': ['1\n10\n', '2\n1 100\n', _rand_arr(101, 50000, 0, 100000)],
    },
    {
        'topic_slug': 'sliding-window',
        'slug': 'max-sum-k-window',
        'title': 'Maximum Sum Subarray of Size K',
        'difficulty': 'Easy',
        'pattern': 'Fixed Sliding Window',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Flipkart', 'Paytm'],
        'placements': {'interview': (3, 1, 2)},
        'statement': 'Given N integers and an integer K (1 <= K <= N), find the maximum sum of any contiguous subarray of exact length K.',
        'input_format': 'First line: N and K. Second line: N integers.',
        'output_format': 'One integer: maximum sum of length-K window.',
        'constraints': ['1 <= K <= N <= 100000', '-10^6 <= a[i] <= 10^6'],
        'examples': [
            {'input': '6 3\n2 1 5 1 3 2\n', 'output': '9\n', 'explanation': 'Subarray [5, 1, 3] sums to 9.'},
        ],
        'hints': ['Add the incoming element at i and subtract the outgoing element at i - K.'],
        'discussion': ['Why do we initialize best with the sum of the first K elements rather than 0?'],
        'editorial': 'Slide a fixed window of size K in one pass.\n\nTime: O(N). Space: O(1).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, k = data[0], data[1]\n'
            'a = data[2:2 + n]\n'
            'cur = best = sum(a[:k])\n'
            'for i in range(k, n):\n'
            '    cur += a[i] - a[i - k]\n'
            '    if cur > best: best = cur\n'
            'print(best)\n'
        ),
        'public_tests': ['6 3\n2 1 5 1 3 2\n', '4 2\n-5 -2 -1 -9\n'],
        'hidden_tests': ['1 1\n-7\n', '5 5\n1 2 3 4 5\n', _rand_arr(111, 50000, -1000, 1000, 100)],
    },
    {
        'topic_slug': 'sliding-window',
        'slug': 'longest-unique-substring',
        'title': 'Longest Substring Without Repeating Characters',
        'difficulty': 'Medium',
        'pattern': 'Variable Sliding Window',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Google', 'Microsoft', 'Meta'],
        'placements': {'interview': (3, 1, 3)},
        'statement': 'Given a string S, find the length of the longest contiguous substring that contains no duplicate characters.',
        'input_format': 'One line containing S (may be empty).',
        'output_format': 'One integer: length of the longest unique-character substring.',
        'constraints': ['0 <= |S| <= 100000'],
        'examples': [
            {'input': 'abcabcbb\n', 'output': '3\n', 'explanation': '"abc" has length 3.'},
            {'input': 'bbbbb\n', 'output': '1\n', 'explanation': '"b" has length 1.'},
        ],
        'hints': ['Store the last seen index of each character; jump left pointer l to max(l, last[ch] + 1).'],
        'discussion': ['What happens if you jump l backward when encountering a character seen before l?'],
        'editorial': 'Track last-seen character positions and advance the window start past duplicates.\n\nTime: O(N). Space: O(min(N, alphabet)).',
        'solution': (
            'import sys\n'
            's = sys.stdin.readline().rstrip("\\r\\n")\n'
            'last = {}\n'
            'l = best = 0\n'
            'for r, ch in enumerate(s):\n'
            '    if ch in last and last[ch] >= l:\n        l = last[ch] + 1\n'
            '    last[ch] = r\n'
            '    if r - l + 1 > best: best = r - l + 1\n'
            'print(best)\n'
        ),
        'public_tests': ['abcabcbb\n', 'bbbbb\n', 'pwwkew\n'],
        'hidden_tests': ['\n', 'a\n', 'abba\n', 'dvdf\n', ('abcdefg' * 10000) + '\n'],
    },
    {
        'topic_slug': 'sliding-window',
        'slug': 'min-subarray-len',
        'title': 'Minimum Size Subarray Sum',
        'difficulty': 'Medium',
        'pattern': 'Shrink-While-Valid Window',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Meta', 'Amazon'],
        'placements': {'interview': (3, 2, 4)},
        'statement': 'Given an array of N positive integers and a positive integer T, find the minimal length of a contiguous subarray whose sum is >= T. Print `0` if none exists.',
        'input_format': 'First line: N and T. Second line: N positive integers.',
        'output_format': 'One integer: minimum length, or `0`.',
        'constraints': ['1 <= N <= 100000', '1 <= a[i] <= 10^4', '1 <= T <= 10^9'],
        'examples': [
            {'input': '6 7\n2 3 1 2 4 3\n', 'output': '2\n', 'explanation': '[4, 3] has length 2 and sum 7.'},
            {'input': '3 100\n1 2 3\n', 'output': '0\n', 'explanation': 'Total sum is only 6.'},
        ],
        'hints': ['Expand right edge r adding a[r]. While cur >= T, update best = min(best, r - l + 1) and shrink from l.'],
        'discussion': ['Why does positivity of elements matter for this sliding window?'],
        'editorial': 'Because all elements are positive, shrinking the left edge strictly decreases the sum.\n\nTime: O(N). Space: O(1).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, target = data[0], data[1]\n'
            'a = data[2:2 + n]\n'
            'l = cur = 0\n'
            'best = n + 1\n'
            'for r, x in enumerate(a):\n'
            '    cur += x\n'
            '    while cur >= target:\n'
            '        if r - l + 1 < best: best = r - l + 1\n'
            '        cur -= a[l]\n'
            '        l += 1\n'
            'print(0 if best > n else best)\n'
        ),
        'public_tests': ['6 7\n2 3 1 2 4 3\n', '3 100\n1 2 3\n'],
        'hidden_tests': ['1 5\n5\n', '4 4\n1 4 4 1\n', _rand_arr(121, 50000, 1, 500, 10000)],
    },
]
