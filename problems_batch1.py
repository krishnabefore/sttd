"""Problem bank, batch 1: ten problems (basics, strings, arrays, recursion, searching, hashing).

Same format as problems_seed.PROBLEMS. problems_seed.py appends this list to its own, and
expected outputs are produced by running each `solution` on every test input."""
import random

_rng = random.Random(2024)


def _numbers_line(values):
    return ' '.join(map(str, values))


# ---------------------------------------------------------------- generated test inputs

_PALINDROME_BIG = ''.join(_rng.choice('abcdefghij') for _ in range(50000))
_PALINDROME_BIG = _PALINDROME_BIG + _PALINDROME_BIG[::-1]                       # 100000 letters, a palindrome
_NOT_PALINDROME_BIG = _PALINDROME_BIG[:49999] + ('z' if _PALINDROME_BIG[49999] != 'z' else 'y') + _PALINDROME_BIG[50000:]

_ANAGRAM_A = ''.join(_rng.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(100000))
_ANAGRAM_B = list(_ANAGRAM_A)
_rng.shuffle(_ANAGRAM_B)
_ANAGRAM_B = ''.join(_ANAGRAM_B)
_ANAGRAM_C = _ANAGRAM_B[:-1] + ('a' if _ANAGRAM_B[-1] != 'a' else 'b')           # one letter changed

_SECOND_BIG = [_rng.randint(-10 ** 9, 10 ** 9) for _ in range(20000)]

_ROTATE_BIG = [_rng.randint(-10 ** 9, 10 ** 9) for _ in range(20000)]

_SORTED_BIG = sorted(_rng.sample(range(1, 100001), 20000))
_QUERIES_BIG = [_rng.choice(_SORTED_BIG) if _rng.random() < 0.5 else _rng.randint(1, 100000) for _ in range(20000)]
_SORTED_BIG_2 = sorted(_rng.sample(range(1, 100001), 20000))
_QUERIES_BIG_2 = [_rng.randint(1, 100000) for _ in range(20000)]

_DUP_NONE = _rng.sample(range(-10 ** 6, 10 ** 6 + 1), 29000)                    # all distinct
_DUP_LAST = _DUP_NONE[:-1] + [_DUP_NONE[0]]                                       # duplicate found only at the end


def _bs_input(sorted_values, queries):
    return (f'{len(sorted_values)} {len(queries)}\n' + _numbers_line(sorted_values) + '\n'
            + _numbers_line(queries) + '\n')


PROBLEMS = [
    # ------------------------------------------------------------ 1
    {
        'slug': 'reverse-number',
        'title': 'Reverse a Number',
        'difficulty': 'Easy',
        'pattern': 'Loops',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': [],
        'placements': {'exam': (1, 1, 10), 'interest': (1, 2, 10)},
        'statement': (
            'Read a non-negative whole number N and print the number you get by writing its digits '
            'in reverse order.\n\n'
            'Leading zeros of the result are not printed, because the result is a number. For example, '
            'reversing 1200 gives 0021, which is printed as 21.'),
        'input_format': 'One line containing the integer N.',
        'output_format': 'One integer: N with its digits reversed.',
        'constraints': ['0 <= N <= 10^9'],
        'examples': [
            {'input': '1234\n', 'output': '4321\n', 'explanation': 'The digits 1, 2, 3, 4 become 4, 3, 2, 1.'},
            {'input': '1200\n', 'output': '21\n', 'explanation': 'The reversed digits are 0021, which is the number 21.'},
        ],
        'hints': [
            'You can read the digits of a number from the right. How would you get the last digit, and how would you '
            'remove it?',
            'Build the answer one digit at a time. Each new digit goes to the right end of what you have so far.',
            'Start with result = 0. While N > 0: take the last digit d = N % 10, set result = result * 10 + d, then '
            'replace N with N // 10.',
        ],
        'discussion': [
            'What does your program print for N = 0? Does the loop run at all?',
            'Follow-up: use this idea to decide whether a number is a palindrome without turning it into text.',
        ],
        'editorial': (
            'Peel digits off the right end of N and push them onto the right end of the result. Multiplying by 10 '
            'shifts the digits already collected one place to the left, so the first digit taken ends up last.\n\n'
            'Time: O(d) for d digits. Space: O(1). Leading zeros vanish by themselves because 0 * 10 + 0 is still 0.'),
        'solution': (
            'import sys\n\n'
            'n = int(sys.stdin.readline())\n'
            'result = 0\n'
            'while n > 0:\n'
            '    result = result * 10 + n % 10   # append the last digit of n\n'
            '    n //= 10\n'
            'print(result)\n'),
        'public_tests': ['1234\n', '1200\n', '0\n'],
        'hidden_tests': ['7\n', '10\n', '100\n', '1000000000\n', '987654321\n', '1001\n', '120030\n', '999999999\n'],
    },

    # ------------------------------------------------------------ 2
    {
        'slug': 'prime-check',
        'title': 'Is It Prime?',
        'difficulty': 'Easy',
        'pattern': 'Loops & Math',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': [],
        'placements': {'exam': (1, 1, 11), 'interest': (1, 2, 11), 'interview': (1, 3, 40)},
        'statement': (
            'A prime number is a whole number greater than 1 whose only divisors are 1 and itself.\n\n'
            'Read N and print `Prime` if N is prime, otherwise print `Not prime`.'),
        'input_format': 'One line containing the integer N.',
        'output_format': 'The word `Prime` or the words `Not prime`.',
        'constraints': ['1 <= N <= 10^9'],
        'examples': [
            {'input': '7\n', 'output': 'Prime\n', 'explanation': 'Only 1 and 7 divide 7.'},
            {'input': '12\n', 'output': 'Not prime\n', 'explanation': '12 is divisible by 2, 3, 4 and 6.'},
            {'input': '1\n', 'output': 'Not prime\n', 'explanation': '1 is not greater than 1.'},
        ],
        'hints': [
            'How could you show that a number is not prime? What would you look for?',
            'If N has a divisor bigger than its square root, it also has a matching divisor smaller than its square '
            'root. So you never need to look past the square root.',
            'Return "Not prime" for N below 2. Then try every d from 2 while d * d <= N. If N % d == 0 for any d, '
            'the answer is "Not prime". If none divides it, the answer is "Prime".',
        ],
        'discussion': [
            'Why is trying every number up to N - 1 too slow for N near 10^9?',
            'Follow-up: after checking 2, you can skip the even candidates. How much faster does that make it?',
        ],
        'editorial': (
            'Divisors come in pairs (d, N / d), and one of the two is at most sqrt(N). Testing d from 2 up to '
            'sqrt(N) is enough. For N = 10^9 that is about 31,623 steps, while testing up to N would be a '
            'billion.\n\n'
            'Time: O(sqrt(N)). Space: O(1). Remember that 0 and 1 are not prime.'),
        'solution': (
            'import sys\n\n'
            'n = int(sys.stdin.readline())\n'
            'prime = n >= 2\n'
            'd = 2\n'
            'while prime and d * d <= n:      # only need to test up to the square root\n'
            '    if n % d == 0:\n'
            '        prime = False\n'
            '    d += 1\n'
            "print('Prime' if prime else 'Not prime')\n"),
        'public_tests': ['7\n', '12\n', '1\n'],
        'hidden_tests': ['2\n', '3\n', '4\n', '49\n', '97\n', '561\n', '1000000000\n', '999999937\n',
                         '999999929\n', '994009\n'],
    },

    # ------------------------------------------------------------ 3
    {
        'slug': 'palindrome-string',
        'title': 'Palindrome String',
        'difficulty': 'Easy',
        'pattern': 'Strings',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': [],
        'placements': {'exam': (2, 1, 10), 'interest': (2, 2, 10), 'interview': (2, 2, 10)},
        'statement': (
            'A palindrome reads the same from left to right and from right to left, such as `level` or `abba`.\n\n'
            'Read a word made of lowercase letters and print `YES` if it is a palindrome, otherwise `NO`.'),
        'input_format': 'One line containing the string S.',
        'output_format': '`YES` or `NO`.',
        'constraints': ['1 <= length of S <= 10^5', 'S contains only lowercase letters a to z'],
        'examples': [
            {'input': 'level\n', 'output': 'YES\n', 'explanation': 'Reversed it is still level.'},
            {'input': 'abca\n', 'output': 'NO\n', 'explanation': 'Reversed it is acba, which is different.'},
        ],
        'hints': [
            'What would you compare to decide whether a word reads the same backwards?',
            'The first character must equal the last, the second must equal the second from the end, and so on.',
            'Keep two positions, i = 0 and j = length - 1. While i < j, compare S[i] and S[j]. Stop with NO at the '
            'first mismatch. Otherwise move i right and j left. If you never see a mismatch, print YES.',
        ],
        'discussion': [
            'You only need to compare half of the characters. Why?',
            'Follow-up: how would you change the program to ignore spaces and capital letters?',
        ],
        'editorial': (
            'Two pointers start at the two ends and move toward the middle, comparing characters. Any mismatch '
            'proves the word is not a palindrome; reaching the middle proves it is.\n\n'
            'Time: O(n). Space: O(1). Comparing the string with its reversed copy also works, at the cost of '
            'O(n) extra memory.'),
        'solution': (
            'import sys\n\n'
            's = sys.stdin.readline().strip()\n'
            'i, j = 0, len(s) - 1\n'
            'ok = True\n'
            'while i < j:              # compare the two ends and move inward\n'
            '    if s[i] != s[j]:\n'
            '        ok = False\n'
            '        break\n'
            '    i += 1\n'
            '    j -= 1\n'
            "print('YES' if ok else 'NO')\n"),
        'public_tests': ['level\n', 'abca\n', 'a\n'],
        'hidden_tests': ['ab\n', 'aa\n', 'abba\n', 'abcba\n', 'abcda\n', 'racecar\n', 'noon\n', 'zzzzzzzzzzy\n',
                         _PALINDROME_BIG + '\n', _NOT_PALINDROME_BIG + '\n'],
    },

    # ------------------------------------------------------------ 4
    {
        'slug': 'count-vowels',
        'title': 'Count the Vowels',
        'difficulty': 'Easy',
        'pattern': 'Strings',
        'est_minutes': 15,
        'levels': ['Beginner'],
        'companies': [],
        'placements': {'exam': (2, 1, 11), 'interest': (2, 1, 11)},
        'statement': (
            'Read a line of text and print how many vowels it contains. The vowels are a, e, i, o and u, and '
            'capital letters count too.\n\n'
            'The text can contain spaces, digits and punctuation. Those are not vowels.'),
        'input_format': 'One line of text.',
        'output_format': 'One integer: the number of vowels.',
        'constraints': ['0 <= length of the line <= 1000'],
        'examples': [
            {'input': 'Hello World\n', 'output': '3\n', 'explanation': 'The vowels are e, o and o.'},
            {'input': 'rhythm\n', 'output': '0\n', 'explanation': 'There are no vowels.'},
        ],
        'hints': [
            'You need to look at every character exactly once. What do you decide about each one?',
            'Capital letters count too, so convert each character to lowercase before you test it.',
            'Keep a counter at 0. For each character c in the line, if c.lower() is one of "aeiou", add 1. '
            'Print the counter.',
        ],
        'discussion': [
            'What does your program print for an empty line?',
            'Follow-up: how would you count vowels and consonants separately, ignoring anything that is not a letter?',
        ],
        'editorial': (
            'A single pass over the line with a membership test against the five vowels. Lowercasing each '
            'character first handles capital letters.\n\n'
            'Time: O(n). Space: O(1).'),
        'solution': (
            'import sys\n\n'
            "line = sys.stdin.readline().rstrip('\\n')\n"
            'count = 0\n'
            'for ch in line:\n'
            "    if ch.lower() in 'aeiou':     # lowercase first so capitals count\n"
            '        count += 1\n'
            'print(count)\n'),
        'public_tests': ['Hello World\n', 'rhythm\n', 'AEIOU aeiou\n'],
        'hidden_tests': ['\n', 'a\n', 'bcdfg\n', 'Programming is fun!\n', '12345 !@#$%\n', 'UNIVERSITY\n',
                         'The quick brown fox jumps over the lazy dog\n', 'aaaaaaaaaa\n'],
    },

    # ------------------------------------------------------------ 5
    {
        'slug': 'second-largest',
        'title': 'Second Largest Value',
        'difficulty': 'Easy',
        'pattern': 'Arrays',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': [],
        'placements': {'exam': (3, 1, 10), 'interview': (1, 2, 10)},
        'statement': (
            'You are given a list of integers. Print the second largest distinct value in the list.\n\n'
            'Duplicates do not count twice: in `5 5 3` the largest value is 5 and the second largest value is 3. '
            'The list is guaranteed to contain at least two different values.'),
        'input_format': 'The first line contains N, the number of integers.\n'
                        'The second line contains N integers separated by single spaces.',
        'output_format': 'One integer: the second largest distinct value.',
        'constraints': ['2 <= N <= 20000', '-10^9 <= each value <= 10^9', 'At least two different values appear'],
        'examples': [
            {'input': '5\n4 9 2 9 7\n', 'output': '7\n', 'explanation': 'The largest value is 9, then 7.'},
            {'input': '3\n-1 -5 -1\n', 'output': '-5\n', 'explanation': 'The largest is -1, and the next distinct value is -5.'},
        ],
        'hints': [
            'Could you find the answer by tracking only a few values instead of sorting the whole list?',
            'Keep the largest value seen so far and the best value that is strictly smaller than it. Update both as '
            'you go.',
            'Start with both set to "nothing yet". For each x: if x is greater than the largest, the old largest '
            'becomes the second; otherwise, if x is strictly between the second and the largest, it becomes the '
            'second. Ignore values equal to the largest.',
        ],
        'discussion': [
            'What goes wrong if the largest value appears twice and you take the second element after sorting?',
            'Follow-up: how would you find the third largest distinct value?',
        ],
        'editorial': (
            'One pass with two variables, first and second. A new maximum pushes the old maximum down to second '
            'place. A value strictly between second and first replaces second. Equal values are skipped, which '
            'handles duplicates.\n\n'
            'Time: O(n). Space: O(1). Sorting the distinct values also works in O(n log n).'),
        'solution': (
            'import sys\n\n'
            'data = sys.stdin.read().split()\n'
            'n = int(data[0])\n'
            'nums = list(map(int, data[1:1 + n]))\n'
            'first = second = None\n'
            'for x in nums:\n'
            '    if first is None or x > first:\n'
            '        first, second = x, first          # the old maximum becomes the runner-up\n'
            '    elif x < first and (second is None or x > second):\n'
            '        second = x\n'
            'print(second)\n'),
        'public_tests': ['5\n4 9 2 9 7\n', '3\n-1 -5 -1\n', '2\n1 2\n'],
        'hidden_tests': ['2\n2 1\n', '4\n10 10 10 9\n', '4\n1 2 2 2\n', '6\n-3 -3 -2 -2 -1 -1\n',
                         '5\n1000000000 -1000000000 0 1000000000 5\n', '7\n1 2 3 4 5 6 7\n', '7\n7 6 5 4 3 2 1\n',
                         '5\n5 5 5 5 4\n', f'20000\n{_numbers_line(_SECOND_BIG)}\n'],
    },

    # ------------------------------------------------------------ 6
    {
        'slug': 'rotate-left',
        'title': 'Rotate an Array Left',
        'difficulty': 'Easy',
        'pattern': 'Arrays',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': [],
        'placements': {'exam': (3, 1, 11), 'interview': (1, 2, 11)},
        'statement': (
            'Rotating an array left by one position moves its first element to the end and shifts every other '
            'element one place to the left. For example, rotating `1 2 3 4` left by one gives `2 3 4 1`.\n\n'
            'Given an array and a number K, rotate the array left by K positions and print the result. K can be '
            'larger than the length of the array.'),
        'input_format': 'The first line contains N and K.\n'
                        'The second line contains N integers separated by single spaces.',
        'output_format': 'The rotated array on one line, with values separated by single spaces.',
        'constraints': ['1 <= N <= 20000', '0 <= K <= 10^9', '-10^9 <= each value <= 10^9'],
        'examples': [
            {'input': '5 2\n1 2 3 4 5\n', 'output': '3 4 5 1 2\n', 'explanation': 'Two left rotations: 2 3 4 5 1, then 3 4 5 1 2.'},
            {'input': '3 7\n1 2 3\n', 'output': '2 3 1\n', 'explanation': 'Rotating by 7 is the same as rotating by 7 mod 3 = 1.'},
        ],
        'hints': [
            'What happens if you rotate an array of length N by exactly N positions?',
            'Rotating by K is the same as rotating by K mod N, so K never has to be bigger than N - 1.',
            'Let r = K mod N. The answer is the elements from position r to the end, followed by the elements '
            'from position 0 up to (but not including) position r.',
        ],
        'discussion': [
            'Why is repeating the one-step rotation K times a bad idea when K is 10^9?',
            'Follow-up: can you rotate in place with three reversals and no extra array?',
        ],
        'editorial': (
            'Reduce K modulo N, then build the answer from two slices: a[r:] followed by a[:r].\n\n'
            'Time: O(n). Space: O(n) for the output. Rotating K times one step at a time would take O(n * K), '
            'which is hopeless for K = 10^9.'),
        'solution': (
            'import sys\n\n'
            'data = sys.stdin.read().split()\n'
            'n, k = int(data[0]), int(data[1])\n'
            'a = data[2:2 + n]\n'
            'r = k % n                      # a full turn changes nothing\n'
            "print(' '.join(a[r:] + a[:r]))\n"),
        'public_tests': ['5 2\n1 2 3 4 5\n', '3 7\n1 2 3\n', '1 5\n9\n'],
        'hidden_tests': ['4 0\n1 2 3 4\n', '4 4\n1 2 3 4\n', '4 3\n1 2 3 4\n', '2 1000000000\n5 6\n',
                         '6 5\n-1 -2 -3 -4 -5 -6\n', '5 999999999\n1 2 3 4 5\n', '3 1\n7 7 7\n',
                         f'20000 123456789\n{_numbers_line(_ROTATE_BIG)}\n'],
    },

    # ------------------------------------------------------------ 7
    {
        'slug': 'fibonacci-recursive',
        'title': 'Nth Fibonacci Number',
        'difficulty': 'Easy',
        'pattern': 'Recursion',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': [],
        'placements': {'exam': (4, 1, 10), 'interview': (5, 3, 10)},
        'statement': (
            'The Fibonacci numbers start with F(0) = 0 and F(1) = 1. Every later number is the sum of the two '
            'before it: F(n) = F(n - 1) + F(n - 2). The sequence begins 0, 1, 1, 2, 3, 5, 8, 13.\n\n'
            'Read N and print F(N). A recursive function matches the definition directly.'),
        'input_format': 'One line containing the integer N.',
        'output_format': 'One integer: F(N).',
        'constraints': ['0 <= N <= 30'],
        'examples': [
            {'input': '6\n', 'output': '8\n', 'explanation': 'F(6) = F(5) + F(4) = 5 + 3 = 8.'},
            {'input': '1\n', 'output': '1\n', 'explanation': 'F(1) is given by the definition.'},
        ],
        'hints': [
            'The definition already tells you how to compute F(n) from smaller values. Which two values?',
            'You need two base cases, F(0) and F(1), because every call needs two smaller ones.',
            'Write a function fib(n): if n < 2, return n. Otherwise return fib(n - 1) + fib(n - 2). Print fib(N).',
        ],
        'discussion': [
            'How many times does fib(2) get computed when you ask for fib(6)? What does that suggest for larger N?',
            'Follow-up: compute F(N) with a loop that keeps only the last two values. What are its time and space?',
        ],
        'editorial': (
            'The direct recursion follows the definition, with base cases F(0) = 0 and F(1) = 1. It recomputes '
            'the same values many times, so it takes about 1.6^N calls. That is fine for N <= 30 (about a million '
            'calls) but not for N = 90.\n\n'
            'A loop with two variables, or remembering results already computed, does the same job in O(N).'),
        'solution': (
            'import sys\n\n'
            'def fib(n):\n'
            '    if n < 2:                     # base cases: F(0) = 0, F(1) = 1\n'
            '        return n\n'
            '    return fib(n - 1) + fib(n - 2)\n\n'
            'print(fib(int(sys.stdin.readline())))\n'),
        'public_tests': ['6\n', '1\n', '10\n'],
        'hidden_tests': ['0\n', '2\n', '3\n', '5\n', '15\n', '20\n', '25\n', '30\n'],
        'time_limit_ms': 4000,
    },

    # ------------------------------------------------------------ 8
    {
        'slug': 'binary-search-queries',
        'title': 'Find Positions in a Sorted List',
        'difficulty': 'Easy',
        'pattern': 'Binary Search',
        'est_minutes': 25,
        'levels': ['Beginner', 'Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'exam': (5, 1, 10), 'interview': (4, 1, 10)},
        'statement': (
            'You are given a list of distinct integers sorted in increasing order, and then a number of queries. '
            'For each query value, print its position in the list (counting from 0), or -1 if the value is not in '
            'the list.\n\n'
            'There can be many queries on a long list, so checking the list from the beginning for every query '
            'will be too slow. Use the fact that the list is sorted.'),
        'input_format': 'The first line contains N and Q.\n'
                        'The second line contains N sorted distinct integers.\n'
                        'The third line contains Q integers, the queries.',
        'output_format': 'Q lines. Line i holds the position of the i-th query, or -1.',
        'constraints': ['1 <= N, Q <= 20000', '1 <= each list value <= 100000', '0 <= each query <= 100000', 'The list is strictly increasing'],
        'examples': [
            {'input': '5 3\n2 4 7 9 12\n7 5 12\n', 'output': '2\n-1\n4\n', 'explanation': '7 is at position 2, 5 is missing, 12 is at position 4.'},
        ],
        'hints': [
            'If you look at the middle element, how much of the list can you throw away?',
            'Binary search: compare the query with the middle element, then continue in the left half or the right '
            'half. Each step halves the part that is left.',
            'Keep lo = 0 and hi = N - 1. While lo <= hi: mid = (lo + hi) // 2. If a[mid] equals the query, answer '
            'mid. If a[mid] is smaller, set lo = mid + 1. Otherwise set hi = mid - 1. If the loop ends, answer -1.',
        ],
        'discussion': [
            'About how many steps does one query take when N = 20000? Compare with checking the whole list.',
            'Follow-up: if the list could contain repeated values, how would you find the first position of a value?',
        ],
        'editorial': (
            'Binary search discards half of the remaining range at every step, so one query takes O(log N) steps '
            '(about 15 for N = 20000). Q queries cost O(Q log N).\n\n'
            'A linear scan per query is O(N * Q), which is 4 x 10^8 steps in the largest tests.'),
        'solution': (
            'import sys\n\n'
            'data = sys.stdin.read().split()\n'
            'n, q = int(data[0]), int(data[1])\n'
            'a = list(map(int, data[2:2 + n]))\n'
            'queries = list(map(int, data[2 + n:2 + n + q]))\n'
            'out = []\n'
            'for x in queries:\n'
            '    lo, hi, pos = 0, n - 1, -1\n'
            '    while lo <= hi:                   # the answer, if any, is always inside [lo, hi]\n'
            '        mid = (lo + hi) // 2\n'
            '        if a[mid] == x:\n'
            '            pos = mid\n'
            '            break\n'
            '        if a[mid] < x:\n'
            '            lo = mid + 1\n'
            '        else:\n'
            '            hi = mid - 1\n'
            '    out.append(pos)\n'
            "print('\\n'.join(map(str, out)))\n"),
        'public_tests': ['5 3\n2 4 7 9 12\n7 5 12\n', '1 2\n10\n10 11\n'],
        'hidden_tests': ['1 1\n5\n5\n', '1 1\n5\n6\n', '4 4\n1 2 3 4\n1 4 0 5\n', '6 3\n10 20 30 40 50 60\n10 60 35\n',
                         '3 5\n3 6 9\n3 3 6 9 9\n', '7 7\n1 3 5 7 9 11 13\n13 11 9 7 5 3 1\n',
                         _bs_input(_SORTED_BIG, _QUERIES_BIG), _bs_input(_SORTED_BIG_2, _QUERIES_BIG_2)],
        'time_limit_ms': 3000,
    },

    # ------------------------------------------------------------ 9
    {
        'slug': 'valid-anagram',
        'title': 'Are They Anagrams?',
        'difficulty': 'Easy',
        'pattern': 'Hash Map',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (1, 1, 10), 'interest': (2, 2, 11), 'exam': (2, 2, 12)},
        'statement': (
            'Two words are anagrams if one can be made by rearranging the letters of the other, using every '
            'letter exactly once. For example `listen` and `silent` are anagrams.\n\n'
            'Given two words, print `YES` if they are anagrams and `NO` otherwise.'),
        'input_format': 'Two lines. The first line contains the string A and the second line contains the string B.',
        'output_format': '`YES` or `NO`.',
        'constraints': ['1 <= length of A, length of B <= 10^5', 'Both strings contain only lowercase letters a to z'],
        'examples': [
            {'input': 'listen\nsilent\n', 'output': 'YES\n', 'explanation': 'Both use the letters e, i, l, n, s, t once.'},
            {'input': 'rat\ncar\n', 'output': 'NO\n', 'explanation': 'The first has a t, the second has a c.'},
        ],
        'hints': [
            'If two words are anagrams, what must be true about how many times each letter appears?',
            'Count the letters of each word. The two counts have to match exactly. A word of a different length '
            'can never match.',
            'If the lengths differ, print NO. Otherwise count each letter of A (add 1), then each letter of B '
            '(subtract 1), using a map or an array of 26 numbers. The words are anagrams if every count is 0.',
        ],
        'discussion': [
            'Is sorting both words and comparing them also correct? How does its running time compare?',
            'Follow-up: how would your solution change if the strings could contain any Unicode character?',
        ],
        'editorial': (
            'Counting letters takes one pass over each word and an array or hash map of counts. Equal counts mean '
            'the words are rearrangements of each other.\n\n'
            'Time: O(n). Space: O(1) for 26 letters. Sorting both words and comparing them is simpler but '
            'costs O(n log n).'),
        'solution': (
            'import sys\n'
            'from collections import Counter\n\n'
            'a = sys.stdin.readline().strip()\n'
            'b = sys.stdin.readline().strip()\n'
            "print('YES' if Counter(a) == Counter(b) else 'NO')   # same letters, same counts\n"),
        'public_tests': ['listen\nsilent\n', 'rat\ncar\n', 'a\na\n'],
        'hidden_tests': ['a\nb\n', 'ab\nba\n', 'ab\nabc\n', 'aabb\nabab\n', 'aabb\nabbb\n', 'anagram\nnagaram\n',
                         'abcdefghijklmnopqrstuvwxyz\nzyxwvutsrqponmlkjihgfedcba\n',
                         f'{_ANAGRAM_A}\n{_ANAGRAM_B}\n', f'{_ANAGRAM_A}\n{_ANAGRAM_C}\n'],
    },

    # ------------------------------------------------------------ 10
    {
        'slug': 'contains-duplicate',
        'title': 'Contains a Duplicate',
        'difficulty': 'Easy',
        'pattern': 'Hash Set',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (1, 1, 11), 'exam': (3, 2, 12)},
        'statement': (
            'You are given a list of integers. Print `YES` if some value appears at least twice in the list, '
            'and `NO` if all the values are different.'),
        'input_format': 'The first line contains N.\n'
                        'The second line contains N integers separated by single spaces.',
        'output_format': '`YES` or `NO`.',
        'constraints': ['1 <= N <= 30000', '-10^6 <= each value <= 10^6'],
        'examples': [
            {'input': '5\n3 1 4 1 5\n', 'output': 'YES\n', 'explanation': 'The value 1 appears twice.'},
            {'input': '4\n1 2 3 4\n', 'output': 'NO\n', 'explanation': 'All four values are different.'},
        ],
        'hints': [
            'What is the obvious way to check every pair? How many pairs are there when N = 30000?',
            'Remembering the values you have already seen lets you decide about each new value in one step.',
            'Keep a set, empty at the start. For each value x: if x is already in the set, print YES and stop. '
            'Otherwise add x to the set. If you reach the end, print NO.',
        ],
        'discussion': [
            'Which is faster for 30000 numbers: two nested loops or a set? By roughly how much?',
            'Follow-up: sort the list instead. What is the running time, and what extra memory does it need?',
        ],
        'editorial': (
            'A set answers "have I seen this value?" in O(1) on average, so one pass is enough.\n\n'
            'Time: O(n). Space: O(n). Comparing every pair is O(n^2), about 4.5 x 10^8 pairs for the largest '
            'tests. Sorting first and comparing neighbours is O(n log n) with no hash set.'),
        'solution': (
            'import sys\n\n'
            'data = sys.stdin.read().split()\n'
            'n = int(data[0])\n'
            'seen = set()\n'
            'found = False\n'
            'for token in data[1:1 + n]:\n'
            '    x = int(token)\n'
            '    if x in seen:                 # we have met this value before\n'
            '        found = True\n'
            '        break\n'
            '    seen.add(x)\n'
            "print('YES' if found else 'NO')\n"),
        'public_tests': ['5\n3 1 4 1 5\n', '4\n1 2 3 4\n', '1\n7\n'],
        'hidden_tests': ['2\n5 5\n', '2\n5 6\n', '3\n-1 0 -1\n', '6\n1000000 -1000000 0 5 6 1000000\n',
                         '5\n9 8 7 6 5\n', '4\n0 0 0 0\n',
                         f'29000\n{_numbers_line(_DUP_NONE)}\n', f'29000\n{_numbers_line(_DUP_LAST)}\n'],
    },
]