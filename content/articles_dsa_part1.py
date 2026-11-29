"""DSA Topics 1-7: theory articles, complexity tables, multi-language snippets, and quizzes."""

TOPICS_DSA_PART1 = [
    {
        'subject_slug': 'dsa',
        'slug': 'programming-basics-complexity',
        'name': 'Programming Basics & Time Complexity',
        'summary': 'Input/output patterns, loops, modular arithmetic, and Big-O complexity analysis.',
        'difficulty': 'Beginner',
        'sequence_order': 1,
        'est_hours': 4,
        'article': {
            'title': 'Programming Basics, Loops & Big-O Complexity',
            'reading_minutes': 8,
            'overview': (
                'Every coding problem starts with two fundamentals: reading structured input cleanly '
                'and predicting whether your solution will finish within the time limit before you submit.'
            ),
            'body_markdown': """## Why Complexity Analysis Matters

Online judges typically execute roughly **10^7 to 10^8 simple operations per second**. Knowing the Big-O growth rate of your loop structure lets you tell immediately if an `O(N^2)` solution will pass (`N <= 2,000`) or hit Time Limit Exceeded (`N = 100,000`).

> [!TIP]
> Always check the constraints first. If `N <= 10^5`, aim for `O(N)` or `O(N log N)`. If `N <= 10^9`, look for `O(log N)`, `O(sqrt(N))`, or `O(1)` math.

## Common Growth Rates

| Complexity | Typical Pattern | Max N for 1s |
|---|---|---|
| O(1) | Formula, hash lookup, bit check | Any N |
| O(log N) | Digit division, binary search | 10^18 |
| O(sqrt(N)) | Trial division / divisor search | 10^12 |
| O(N) | Single pass over array or string | 10^7 |
| O(N log N) | Sorting, divide and conquer | 5 x 10^5 |
| O(N^2) | Nested loops over pairs | 3,000 |

## Digit Extraction & Modular Arithmetic

When processing integers digit by digit:
1. `n % 10` extracts the **rightmost digit**.
2. `n // 10` (integer division) drops the rightmost digit.
3. Repeating until `n == 0` takes `O(log10(N))` steps — at most 10 iterations for a 32-bit integer!

> [!WARNING]
> Always test boundary values like `N = 0` and `N = 1`. A `while n > 0:` loop executes zero times for `N = 0`, so initialize accumulators carefully.

## Dry Run: Sum of Digits for N = 1204

- Start: `n = 1204`, `total = 0`
- Pass 1: `digit = 4`, `total = 4`, `n = 120`
- Pass 2: `digit = 0`, `total = 4`, `n = 12`
- Pass 3: `digit = 2`, `total = 6`, `n = 1`
- Pass 4: `digit = 1`, `total = 7`, `n = 0` -> stop, print `7`.
""",
            'complexity': [
                {'op': 'Digit extraction loop', 'time': 'O(log10 N)', 'space': 'O(1)'},
                {'op': 'Divisibility / Prime check', 'time': 'O(sqrt(N))', 'space': 'O(1)'},
                {'op': 'Single linear scan', 'time': 'O(N)', 'space': 'O(1)'},
            ],
            'code_examples': {
                'Python': 'def sum_digits(n: int) -> int:\n    total = 0\n    while n > 0:\n        total += n % 10\n        n //= 10\n    return total\n',
                'C++': 'int sumDigits(long long n) {\n    int total = 0;\n    while (n > 0) {\n        total += n % 10;\n        n /= 10;\n    }\n    return total;\n}\n',
                'Java': 'static int sumDigits(long n) {\n    int total = 0;\n    while (n > 0) {\n        total += (int) (n % 10);\n        n /= 10;\n    }\n    return total;\n}\n',
                'JavaScript': 'function sumDigits(n) {\n  let total = 0;\n  while (n > 0) {\n    total += n % 10;\n    n = Math.floor(n / 10);\n  }\n  return total;\n}\n',
            },
            'key_takeaways': [
                'Match your algorithm complexity to N before writing code.',
                'Drop constant factors in Big-O, but still avoid unnecessary nested loops.',
                'Check edge cases N = 0, N = 1, and 32-bit vs 64-bit integer overflow.',
            ],
        },
        'quiz': [
            ('A solution runs in O(N^2) time. For N = 100,000, roughly how many operations does it perform?',
             ['10^5', '10^7', '10^10', '10^15'], 'c',
             '100,000 squared is 10^10 operations, which exceeds a 1-second judge limit.'),
            ('How many iterations does a loop dividing N by 10 each step take for N = 1,000,000,000?',
             ['10', '100', '1,000', '10^9'], 'a',
             'Dividing by 10 reduces the digit count by 1 each step, so 10^9 takes 10 steps.'),
            ('Which complexity is best suited when constraints allow N up to 2 x 10^5?',
             ['O(2^N)', 'O(N^2)', 'O(N log N)', 'O(N^3)'], 'c',
             'O(N log N) performs a few million operations for N = 2 x 10^5, fitting comfortably in 1-2 seconds.'),
        ],
    },
    {
        'subject_slug': 'dsa',
        'slug': 'arrays-prefix-sums',
        'name': 'Arrays & Prefix Sums',
        'summary': 'Contiguous storage, in-place transformations, prefix sums, and Kadane’s algorithm.',
        'difficulty': 'Beginner',
        'sequence_order': 2,
        'est_hours': 5,
        'article': {
            'title': 'Arrays, Prefix Sums & Subarray Techniques',
            'reading_minutes': 9,
            'overview': (
                'Arrays store elements in contiguous memory, giving O(1) random access. '
                'Two foundational array tools — Prefix Sums and Kadane’s Algorithm — turn quadratic subarray problems into linear-time solutions.'
            ),
            'body_markdown': """## Prefix Sums in O(1) Query Time

Given an array `a[0..n-1]`, build a prefix array `pref` of length `n + 1` where `pref[0] = 0` and:

`pref[i + 1] = pref[i] + a[i]`

Then the sum of any subarray `a[l..r]` (inclusive) is simply:

`sum(l, r) = pref[r + 1] - pref[l]`

> [!NOTE]
> Using an extra leading `0` (`pref` size `n + 1`) eliminates special `if l == 0` checks.

## Prefix Sum + Hash Map Trick

To count subarrays whose sum equals `K`:
- Let `cur` be the running prefix sum up to index `j`.
- We want earlier prefixes `pref[i]` such that `cur - pref[i] == K`, which means `pref[i] == cur - K`.
- Store frequency counts of seen prefix sums in a hash map (seeded with `{0: 1}`).

## Kadane’s Algorithm (Maximum Subarray Sum)

At each index, decide whether to extend the previous subarray or start fresh at the current element:
1. `cur = max(x, cur + x)`
2. `best = max(best, cur)`

If `cur` ever drops below `0`, carrying it forward only hurts future elements, so starting fresh is always optimal.

> [!WARNING]
> When all array numbers can be negative, initialize `best = a[0]` (not `0`), otherwise you would wrongly return `0` for an all-negative array.
""",
            'complexity': [
                {'op': 'Build prefix sum array', 'time': 'O(N)', 'space': 'O(N)'},
                {'op': 'Range sum query after build', 'time': 'O(1)', 'space': 'O(1)'},
                {'op': 'Kadane maximum subarray', 'time': 'O(N)', 'space': 'O(1)'},
            ],
            'code_examples': {
                'Python': 'def max_subarray(nums):\n    cur = best = nums[0]\n    for x in nums[1:]:\n        cur = max(x, cur + x)\n        best = max(best, cur)\n    return best\n',
                'C++': 'long long maxSubarray(const vector<long long>& nums) {\n    long long cur = nums[0], best = nums[0];\n    for (size_t i = 1; i < nums.size(); ++i) {\n        cur = max(nums[i], cur + nums[i]);\n        best = max(best, cur);\n    }\n    return best;\n}\n',
                'Java': 'static long maxSubarray(long[] nums) {\n    long cur = nums[0], best = nums[0];\n    for (int i = 1; i < nums.length; i++) {\n        cur = Math.max(nums[i], cur + nums[i]);\n        best = Math.max(best, cur);\n    }\n    return best;\n}\n',
                'JavaScript': 'function maxSubarray(nums) {\n  let cur = nums[0], best = nums[0];\n  for (let i = 1; i < nums.length; i++) {\n    cur = Math.max(nums[i], cur + nums[i]);\n    best = Math.max(best, cur);\n  }\n  return best;\n}\n',
            },
            'key_takeaways': [
                'Precompute prefix sums whenever multiple subarray sums are queried.',
                'Combine prefix sums with a hash map to count subarrays matching a target sum.',
                'Use in-place index swapping or reversal tricks (like 3-step array rotation) to keep space O(1).',
            ],
        },
        'quiz': [
            ('With a 1-indexed prefix sum array pref where pref[0]=0, what is the sum of elements from index l to r (0-based, inclusive)?',
             ['pref[r] - pref[l]', 'pref[r + 1] - pref[l]', 'pref[r + 1] - pref[l + 1]', 'pref[r] + pref[l]'], 'b',
             'pref[r + 1] holds a[0..r], and subtracting pref[l] (which holds a[0..l-1]) leaves a[l..r].'),
            ('In Kadane’s algorithm, why do we reset the running sum when cur + x < x?',
             ['Because negative prefixes reduce any future subarray sum', 'To sort the array', 'To avoid integer overflow', 'Because arrays cannot have negative elements'], 'a',
             'A negative running prefix sum is worse than starting a new subarray at x.'),
            ('What is the space complexity of rotating an array by K using three reversals?',
             ['O(N)', 'O(K)', 'O(1)', 'O(log N)'], 'c',
             'Reversing segments in place only swaps elements using constant extra variables.'),
        ],
    },
    {
        'subject_slug': 'dsa',
        'slug': 'hashing-frequency-maps',
        'name': 'Hashing & Frequency Maps',
        'summary': 'Constant-time lookups, complement searches, anagram grouping, and deduplication.',
        'difficulty': 'Beginner',
        'sequence_order': 3,
        'est_hours': 5,
        'article': {
            'title': 'Hash Maps & Hash Sets for O(1) Lookups',
            'reading_minutes': 8,
            'overview': (
                'Hash maps and sets trade O(N) memory for average O(1) membership checks and counting, '
                'turning many O(N^2) search problems into a single linear pass.'
            ),
            'body_markdown': """## The Core Pattern: "Have I Seen the Partner?"

Whenever a problem asks you to find pairs `(i, j)` satisfying `a[i] + a[j] == T` or check duplicates:
- Brute force checks every `(i, j)` in `O(N^2)`.
- With a hash map `seen`, as you scan `x = a[j]`, ask in `O(1)`: **is `T - x` already in `seen`?**

## Frequency Counting & Canonical Keys

- **Anagrams**: Two strings are anagrams iff they have identical character counts. Use a 26-element count tuple (or sorted string) as the dictionary key.
- **Longest Consecutive Sequence**: Put all numbers in a `set`. Only start counting a streak from `x` when `x - 1` is **not** in the set — that ensures each number is visited at most twice (`O(N)` total).

> [!TIP]
> In Python `dict` / `set`, Java `HashMap` / `HashSet`, and JS `Map` / `Set`, lookups are `O(1)` average. In C++, prefer `unordered_map` (or `map` if worst-case adversarial hashing is a concern).
""",
            'complexity': [
                {'op': 'Insert / Lookup in hash map', 'time': 'O(1) avg', 'space': 'O(N)'},
                {'op': 'Two Sum via hash map', 'time': 'O(N)', 'space': 'O(N)'},
                {'op': 'Group Anagrams (K strings, len L)', 'time': 'O(K * L)', 'space': 'O(K * L)'},
            ],
            'code_examples': {
                'Python': 'def two_sum(nums, target):\n    seen = {}\n    for i, x in enumerate(nums):\n        if target - x in seen:\n            return [seen[target - x], i]\n        seen[x] = i\n',
                'C++': 'vector<int> twoSum(const vector<int>& nums, int target) {\n    unordered_map<long long, int> seen;\n    for (int i = 0; i < (int)nums.size(); ++i) {\n        long long need = (long long)target - nums[i];\n        if (seen.count(need)) return {seen[need], i};\n        seen[nums[i]] = i;\n    }\n    return {};\n}\n',
                'Java': 'static int[] twoSum(int[] nums, int target) {\n    Map<Integer, Integer> seen = new HashMap<>();\n    for (int i = 0; i < nums.length; i++) {\n        int need = target - nums[i];\n        if (seen.containsKey(need)) return new int[]{seen.get(need), i};\n        seen.put(nums[i], i);\n    }\n    return new int[]{};\n}\n',
                'JavaScript': 'function twoSum(nums, target) {\n  const seen = new Map();\n  for (let i = 0; i < nums.length; i++) {\n    const need = target - nums[i];\n    if (seen.has(need)) return [seen.get(need), i];\n    seen.set(nums[i], i);\n  }\n}\n',
            },
            'key_takeaways': [
                'Check before inserting when self-pairing (like 3 + 3 = 6 at the same index) must be avoided.',
                'Use a Set to test sequence starts (x - 1 not in set) in O(N) time.',
                'Watch out for 32-bit overflow when computing complements in C++/Java.',
            ],
        },
        'quiz': [
            ('In Two Sum using a hash map, why should we check `target - x in seen` before `seen[x] = j`?',
             ['To keep the map sorted', 'So an element is never paired with itself at the same index', 'To save memory', 'To handle negative numbers'], 'b',
             'Checking before inserting guarantees we only match with an earlier index i < j.'),
            ('In Longest Consecutive Sequence, why do we only expand upwards from x when x - 1 is absent from the set?',
             ['So we only start counting at the smallest element of each streak', 'Because negative numbers lack x - 1', 'To sort the array', 'It makes the set immutable'], 'a',
             'Starting only at sequence beginnings ensures each element is scanned once in the inner while loop, giving O(N) total time.'),
            ('What is the average time complexity of checking membership in a hash set?',
             ['O(N)', 'O(log N)', 'O(1)', 'O(N log N)'], 'c',
             'Hash tables compute the bucket index directly from the hash code in O(1) average time.'),
        ],
    },
    {
        'subject_slug': 'dsa',
        'slug': 'two-pointers',
        'name': 'Two Pointers',
        'summary': 'Opposite-ends pointers, sorted pair/triplet search, and 3-way partitioning.',
        'difficulty': 'Beginner',
        'sequence_order': 4,
        'est_hours': 5,
        'article': {
            'title': 'The Two Pointers Technique',
            'reading_minutes': 8,
            'overview': (
                'Two pointers track two indices across an array or string—either moving toward each other '
                'from the ends or advancing in the same direction—eliminating redundant inner loops.'
            ),
            'body_markdown': """## Two Classic Variants

### 1. Opposite Ends (`left = 0`, `right = n - 1`)
Works on **sorted arrays** or **palindromes**:
- In **Sorted Two Sum**, if `a[l] + a[r] < target`, moving `r` left only shrinks the sum further, so we **must** advance `l += 1`. If `> target`, move `r -= 1`.
- In **Container With Most Water**, the bottleneck is the shorter wall `min(h[l], h[r])`. Moving the taller wall inward can never increase the height while width shrinks, so always move the **shorter** pointer inward.

### 2. Same Direction (Read / Write or Partitioning)
- **Move Zeroes**: `write` marks where the next non-zero belongs; `read` scans forward.
- **Dutch National Flag (3-way partition)**: maintain `[0..low-1]` for `0`s, `[low..mid-1]` for `1`s, and `[high+1..n-1]` for `2`s.

> [!IMPORTANT]
> For **3Sum**, sort the array first (`O(N log N)`), fix `i`, and run opposite-ends two pointers on `i+1..n-1`. Skip duplicate values for `i`, `l`, and `r` to avoid duplicate triplets!
""",
            'complexity': [
                {'op': 'Sorted pair sum / Container With Most Water', 'time': 'O(N)', 'space': 'O(1)'},
                {'op': '3Sum (sort + two pointers)', 'time': 'O(N^2)', 'space': 'O(1) aux'},
                {'op': 'Dutch National Flag sort', 'time': 'O(N)', 'space': 'O(1)'},
            ],
            'code_examples': {
                'Python': 'def max_area(height):\n    l, r = 0, len(height) - 1\n    best = 0\n    while l < r:\n        best = max(best, min(height[l], height[r]) * (r - l))\n        if height[l] < height[r]:\n            l += 1\n        else:\n            r -= 1\n    return best\n',
                'C++': 'int maxArea(const vector<int>& h) {\n    int l = 0, r = (int)h.size() - 1, best = 0;\n    while (l < r) {\n        best = max(best, min(h[l], h[r]) * (r - l));\n        if (h[l] < h[r]) ++l; else --r;\n    }\n    return best;\n}\n',
                'Java': 'static int maxArea(int[] h) {\n    int l = 0, r = h.length - 1, best = 0;\n    while (l < r) {\n        best = Math.max(best, Math.min(h[l], h[r]) * (r - l));\n        if (h[l] < h[r]) l++; else r--;\n    }\n    return best;\n}\n',
                'JavaScript': 'function maxArea(h) {\n  let l = 0, r = h.length - 1, best = 0;\n  while (l < r) {\n    best = Math.max(best, Math.min(h[l], h[r]) * (r - l));\n    if (h[l] < h[r]) l++; else r--;\n  }\n  return best;\n}\n',
            },
            'key_takeaways': [
                'Opposite-ends pointers turn O(N^2) sorted pair searches into O(N) with O(1) space.',
                'Always prove why discarding one pointer cannot miss the optimal answer.',
                'Skip adjacent equal elements after sorting to emit unique combinations.',
            ],
        },
        'quiz': [
            ('In Container With Most Water, which pointer do we move inward at each step?',
             ['Always the left pointer', 'Always the right pointer', 'The pointer at the shorter height', 'Both pointers together'], 'c',
             'Width decreases either way, so only replacing the shorter wall can possibly increase min(h[l], h[r]).'),
            ('What is the time complexity of finding all unique triplets summing to zero in an array of N integers?',
             ['O(N)', 'O(N log N)', 'O(N^2)', 'O(N^3)'], 'c',
             'Sorting takes O(N log N), followed by N passes of an O(N) two-pointer scan = O(N^2).'),
            ('In the Dutch National Flag algorithm for 0, 1, 2, when a[mid] == 2 and we swap with a[high], why do we NOT increment mid?',
             ['Because the element swapped from high has not been inspected yet', 'Because high is already sorted', 'To avoid an out-of-bounds error', 'We actually do increment mid'], 'a',
             'The value coming from high could be 0, 1, or 2, so mid must inspect it next.'),
        ],
    },
    {
        'subject_slug': 'dsa',
        'slug': 'sliding-window',
        'name': 'Sliding Window',
        'summary': 'Fixed-size and variable-size windows for contiguous subarray and substring problems.',
        'difficulty': 'Intermediate',
        'sequence_order': 5,
        'est_hours': 5,
        'article': {
            'title': 'Sliding Window: Fixed & Variable Windows',
            'reading_minutes': 9,
            'overview': (
                'Instead of recomputing a property over every contiguous subarray from scratch, '
                'a sliding window maintains running state as the right edge expands and the left edge shrinks.'
            ),
            'body_markdown': """## Fixed-Size Window (Length K)

When the window size `k` is fixed:
1. Add `a[r]` to the window state.
2. Once `r >= k - 1`, record the answer, then remove `a[r - k + 1]` before moving on.

## Variable-Size Window (Expand & Shrink)

Use when finding the **longest** or **shortest** valid subarray/substring:
```python
l = 0
for r, x in enumerate(arr):
    # 1. Include x in window state
    while window_is_invalid():   # (or while window_is_valid() for shortest!)
        # 2. Remove arr[l] from state
        l += 1
    # 3. Update best answer
```
Because both `l` and `r` move from `0` to `n - 1` monotonically, every element enters and leaves the window **at most once** — giving `O(N)` total time!

> [!TIP]
> For **Longest Substring Without Repeating Characters**, store the **last seen index** of each character so `l` can jump straight past the duplicate: `l = max(l, last[ch] + 1)`.
""",
            'complexity': [
                {'op': 'Fixed-size K window sum/average', 'time': 'O(N)', 'space': 'O(1)'},
                {'op': 'Variable window (character map)', 'time': 'O(N)', 'space': 'O(alphabet)'},
            ],
            'code_examples': {
                'Python': 'def length_of_longest_substring(s: str) -> int:\n    last = {}\n    l = best = 0\n    for r, ch in enumerate(s):\n        if ch in last and last[ch] >= l:\n            l = last[ch] + 1\n        last[ch] = r\n        best = max(best, r - l + 1)\n    return best\n',
                'C++': 'int lengthOfLongestSubstring(const string& s) {\n    vector<int> last(256, -1);\n    int l = 0, best = 0;\n    for (int r = 0; r < (int)s.size(); ++r) {\n        unsigned char c = s[r];\n        if (last[c] >= l) l = last[c] + 1;\n        last[c] = r;\n        best = max(best, r - l + 1);\n    }\n    return best;\n}\n',
                'Java': 'static int lengthOfLongestSubstring(String s) {\n    int[] last = new int[256];\n    Arrays.fill(last, -1);\n    int l = 0, best = 0;\n    for (int r = 0; r < s.length(); r++) {\n        char c = s.charAt(r);\n        if (last[c] >= l) l = last[c] + 1;\n        last[c] = r;\n        best = Math.max(best, r - l + 1);\n    }\n    return best;\n}\n',
                'JavaScript': 'function lengthOfLongestSubstring(s) {\n  const last = new Map();\n  let l = 0, best = 0;\n  for (let r = 0; r < s.length; r++) {\n    const ch = s[r];\n    if (last.has(ch) && last.get(ch) >= l) l = last.get(ch) + 1;\n    last.set(ch, r);\n    best = Math.max(best, r - l + 1);\n  }\n  return best;\n}\n',
            },
            'key_takeaways': [
                'Each pointer only moves forward, so a nested while-loop inside the for-loop is still O(N).',
                'Longest valid window shrinks while invalid; shortest valid window shrinks while valid.',
                'Sliding window requires a monotonic validity condition (usually non-negative counts/sums).',
            ],
        },
        'quiz': [
            ('Why is a variable-size sliding window with an inner while loop still O(N)?',
             ['Because the inner loop runs at most once', 'Because the left pointer l never moves backward, so it increments at most N times total', 'Because it uses recursion', 'Because N is always small'], 'b',
             'Both l and r only advance from 0 to N, yielding at most 2N total pointer moves.'),
            ('When finding the MINIMUM length subarray with sum >= target (positive numbers), when should you shrink the left edge?',
             ['While window sum < target', 'While window sum >= target', 'Only at the end of the array', 'Every time r increases by 2'], 'b',
             'Once the window meets the target, shrink from the left while it remains valid to find the shortest window.'),
            ('In Longest Substring Without Repeating Characters, why check `last[ch] >= l` before jumping l?',
             ['To ignore occurrences of ch that are already outside the current window to the left of l', 'To handle uppercase letters', 'To prevent negative indices', 'To avoid sorting'], 'a',
             'A duplicate character seen before l is no longer inside the active window [l..r].'),
        ],
    },
    {
        'subject_slug': 'dsa',
        'slug': 'strings-text-processing',
        'name': 'Strings & Text Processing',
        'summary': 'String immutability, run-length encoding, palindrome expansion, and pattern search.',
        'difficulty': 'Beginner',
        'sequence_order': 6,
        'est_hours': 4,
        'article': {
            'title': 'Strings, Palindromes & Pattern Matching',
            'reading_minutes': 8,
            'overview': (
                'Strings are sequences of characters, immutable in Python, Java, and JavaScript. '
                'Building strings efficiently and recognizing palindrome/prefix structures keeps text algorithms fast.'
            ),
            'body_markdown': """## Avoiding the O(N^2) String Concatenation Trap

In Python, Java, and JavaScript, `res += ch` inside a loop may copy the whole string repeatedly (`O(N^2)`).
- **Python**: collect chunks in a list and `''.join(parts)` at the end.
- **Java**: use `StringBuilder`.
- **JavaScript**: push into an array and `.join('')`.
- **C++**: `std::string` is mutable, so `res.push_back(ch)` is amortized `O(1)`.

## Expand Around Center (Palindromes)

Every palindrome mirrors around a center:
- Odd length: center at index `i` (`l = i, r = i`).
- Even length: center between `i` and `i + 1` (`l = i, r = i + 1`).

Checking all `2N - 1` centers takes `O(N^2)` worst-case time and **`O(1)` extra space**, which beats `O(N^2)` DP space!

## Longest Common Prefix

Compare character column `j` across all strings, or simply sort the strings lexicographically and compare only the **first** and **last** string!
""",
            'complexity': [
                {'op': 'Join / StringBuilder construction', 'time': 'O(N)', 'space': 'O(N)'},
                {'op': 'Expand-around-center palindrome', 'time': 'O(N^2)', 'space': 'O(1)'},
                {'op': 'Run-length encoding', 'time': 'O(N)', 'space': 'O(N)'},
            ],
            'code_examples': {
                'Python': 'def longest_palindrome(s: str) -> str:\n    best_l, best_r = 0, 0\n    for i in range(len(s)):\n        for l, r in ((i, i), (i, i + 1)):\n            while l >= 0 and r < len(s) and s[l] == s[r]:\n                if r - l > best_r - best_l:\n                    best_l, best_r = l, r\n                l -= 1; r += 1\n    return s[best_l:best_r + 1]\n',
                'C++': 'string longestPalindrome(const string& s) {\n    int bl = 0, br = 0, n = s.size();\n    auto expand = [&](int l, int r) {\n        while (l >= 0 && r < n && s[l] == s[r]) {\n            if (r - l > br - bl) { bl = l; br = r; }\n            --l; ++r;\n        }\n    };\n    for (int i = 0; i < n; ++i) { expand(i, i); expand(i, i + 1); }\n    return s.substr(bl, br - bl + 1);\n}\n',
                'Java': 'static String longestPalindrome(String s) {\n    int bl = 0, br = 0;\n    for (int i = 0; i < s.length(); i++) {\n        for (int off = 0; off <= 1; off++) {\n            int l = i, r = i + off;\n            while (l >= 0 && r < s.length() && s.charAt(l) == s.charAt(r)) {\n                if (r - l > br - bl) { bl = l; br = r; }\n                l--; r++;\n            }\n        }\n    }\n    return s.substring(bl, br + 1);\n}\n',
                'JavaScript': 'function longestPalindrome(s) {\n  let bl = 0, br = 0;\n  const expand = (l, r) => {\n    while (l >= 0 && r < s.length && s[l] === s[r]) {\n      if (r - l > br - bl) { bl = l; br = r; }\n      l--; r++;\n    }\n  };\n  for (let i = 0; i < s.length; i++) { expand(i, i); expand(i, i + 1); }\n  return s.slice(bl, br + 1);\n}\n',
            },
            'key_takeaways': [
                'Use list + join (Python/JS) or StringBuilder (Java) instead of repeated string concatenation.',
                'Always test both odd and even centers when expanding palindromes.',
                'Keep ASCII code offsets (`ord(c) - ord("a")`) handy for fixed-size 26-letter frequency arrays.',
            ],
        },
        'quiz': [
            ('How many possible palindrome centers does a string of length N have (odd + even)?',
             ['N', 'N - 1', '2N - 1', 'N^2'], 'c',
             'There are N single-character centers and N - 1 between-character centers, totaling 2N - 1.'),
            ('Why is StringBuilder preferred over `s += ch` inside a Java loop?',
             ['Strings are immutable in Java, so `+=` copies the string each iteration', 'StringBuilder sorts automatically', 'Strings only store ASCII', 'StringBuilder uses O(1) total memory even for huge strings'], 'a',
             'Repeated concatenation on immutable strings copies O(N) characters per step, causing O(N^2) time.'),
            ('If you sort an array of strings lexicographically, which two strings determine the Longest Common Prefix of the whole array?',
             ['The shortest and longest strings', 'The first and last strings', 'Any adjacent pair', 'The middle two strings'], 'b',
             'The first and last strings in sorted order differ the most, so their common prefix is shared by every string between them.'),
        ],
    },
    {
        'subject_slug': 'dsa',
        'slug': 'stacks-queues',
        'name': 'Stacks & Queues',
        'summary': 'LIFO/FIFO structures, bracket matching, Min Stack, and monotonic stacks.',
        'difficulty': 'Beginner',
        'sequence_order': 7,
        'est_hours': 5,
        'article': {
            'title': 'Stacks, Queues & Monotonic Stack Pattern',
            'reading_minutes': 9,
            'overview': (
                'A stack enforces Last-In, First-Out (LIFO) order; a queue enforces First-In, First-Out (FIFO). '
                'Beyond bracket matching and expression evaluation, monotonic stacks solve "next greater element" problems in O(N).'
            ),
            'body_markdown': """## Stack Fundamentals (LIFO)

Every `push` and `pop` takes `O(1)` time. Use a stack whenever the **most recently opened or unfinished item** must be resolved first:
- **Balanced Brackets**: push openers; a closer must match and pop the top.
- **Reverse Polish Notation (Postfix)**: push numbers; an operator pops the top two (`b` then `a`, so `a op b`!) and pushes the result.

## Monotonic Stack Pattern

To find the **Next Greater Element** to the right of every element in `O(N)`:
1. Keep a stack of **indices** whose values are strictly decreasing from bottom to top.
2. When a new element `nums[i]` is larger than `nums[stack[-1]]`, pop the top index — `nums[i]` is its Next Greater Element!
3. Push `i`.

Each index is pushed once and popped at most once, guaranteeing `O(N)` time!

> [!WARNING]
> In Reverse Polish Notation, subtraction and division are **not commutative**: pop `b = stack.pop()` first, then `a = stack.pop()`, and compute `a - b` or `a / b`.
""",
            'complexity': [
                {'op': 'Stack push / pop / peek', 'time': 'O(1)', 'space': 'O(N)'},
                {'op': 'Balanced brackets', 'time': 'O(N)', 'space': 'O(N)'},
                {'op': 'Monotonic stack (Next Greater / Daily Temps)', 'time': 'O(N)', 'space': 'O(N)'},
            ],
            'code_examples': {
                'Python': 'def next_greater(nums):\n    ans = [-1] * len(nums)\n    st = []\n    for i, x in enumerate(nums):\n        while st and nums[st[-1]] < x:\n            ans[st.pop()] = x\n        st.append(i)\n    return ans\n',
                'C++': 'vector<int> nextGreater(const vector<int>& nums) {\n    vector<int> ans(nums.size(), -1);\n    vector<int> st;\n    for (int i = 0; i < (int)nums.size(); ++i) {\n        while (!st.empty() && nums[st.back()] < nums[i]) {\n            ans[st.back()] = nums[i];\n            st.pop_back();\n        }\n        st.push_back(i);\n    }\n    return ans;\n}\n',
                'Java': 'static int[] nextGreater(int[] nums) {\n    int[] ans = new int[nums.length];\n    Arrays.fill(ans, -1);\n    Deque<Integer> st = new ArrayDeque<>();\n    for (int i = 0; i < nums.length; i++) {\n        while (!st.isEmpty() && nums[st.peek()] < nums[i]) {\n            ans[st.pop()] = nums[i];\n        }\n        st.push(i);\n    }\n    return ans;\n}\n',
                'JavaScript': 'function nextGreater(nums) {\n  const ans = Array(nums.length).fill(-1), st = [];\n  for (let i = 0; i < nums.length; i++) {\n    while (st.length && nums[st[st.length - 1]] < nums[i]) {\n      ans[st.pop()] = nums[i];\n    }\n    st.push(i);\n  }\n  return ans;\n}\n',
            },
            'key_takeaways': [
                'Store indices (not just values) on a monotonic stack so you can compute distances as well as values.',
                'In Python, use collections.deque for O(1) queue popleft(); list.pop(0) is O(N).',
                'Min Stack stores (value, current_min) pairs so getMin() stays O(1).',
            ],
        },
        'quiz': [
            ('What is the time complexity of finding the Next Greater Element for all N items using a monotonic stack?',
             ['O(N^2)', 'O(N log N)', 'O(N)', 'O(1)'], 'c',
             'Every element is pushed onto the stack once and popped at most once, so total work is O(N).'),
            ('Evaluating postfix expression `5 2 -` pops 2 then 5. What should the result be?',
             ['-3', '3', '7', '10'], 'b',
             'The first popped value is the right operand (2) and the second popped value is the left operand (5): 5 - 2 = 3.'),
            ('How does a Min Stack support getMin() in O(1) time even after pops?',
             ['By sorting on each push', 'By storing the running minimum alongside each pushed element (or in an auxiliary stack)', 'By scanning the stack on getMin()', 'By using a queue instead'], 'b',
             'Pairing each entry with the minimum at or below it restores the prior minimum automatically when popped.'),
        ],
    },
]
