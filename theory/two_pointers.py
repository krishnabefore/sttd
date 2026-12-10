'''Article: Two pointers and sliding window.'''

ARTICLE = {
    'slug': 'two-pointers',
    'title': 'Two Pointers and Sliding Window',
    'unit': 'Patterns',
    'summary': 'Walk through an array with two markers instead of two nested loops: pairs in a sorted list, fixed windows and windows that grow and shrink.',
    'level': 'Intermediate',
    'minutes': 16,
    'blocks': [
        {'type': 'h2', 'text': 'Why two markers?'},
        {'type': 'p', 'text': 'Many array problems look like they need two nested loops: try every pair, try every stretch. That costs O(n squared). The **two pointers** pattern keeps two positions, moves them in a smart way, and each marker only travels across the array once. The cost drops to O(n).'},
        {'type': 'p', 'text': 'There are two common shapes:'},
        {'type': 'list', 'items': [
            '**Opposite ends.** One pointer starts at the left, one at the right, and they walk towards each other. Works on sorted data.',
            '**Sliding window.** Both pointers move left to right and the part between them is a window. Works for "best stretch" problems.',
        ]},

        {'type': 'h2', 'text': 'Pointers from both ends'},
        {'type': 'p', 'text': 'Task: in a sorted list, find two positions whose values add up to a target. Put `l` at the start and `r` at the end and look at the sum.'},
        {'type': 'list', 'items': [
            'Sum too small: the left value is too small to ever work with anything at or before `r`, so move `l` right.',
            'Sum too big: the right value is too big, so move `r` left.',
            'Sum equal to the target: found it.',
        ]},
        {'type': 'diagram', 'text': (
            'target 11        1  3  4  6  8  10\n'
            '                 l                r     1 + 10 = 11  -> found (positions 0 and 5)\n'
            '\n'
            'target 7         1  3  4  6  8  10\n'
            '                 l                r     11 > 7 -> r moves left\n'
            '                 l             r        9 > 7  -> r moves left\n'
            '                 l          r           7      -> found (positions 0 and 3)')},
        {'type': 'code', 'title': 'Pair with a given sum in a sorted list', 'input': '6 11\n1 3 4 6 8 10\n', 'output': '0 5\n', 'code': {
            'Python': r'''n, target = map(int, input().split())
a = list(map(int, input().split()))
l, r = 0, n - 1
found = None
while l < r:
    s = a[l] + a[r]
    if s == target:
        found = (l, r)
        break
    elif s < target:
        l += 1
    else:
        r -= 1
print(f"{found[0]} {found[1]}" if found else "none")
''',
            'C++': r'''#include <iostream>
#include <vector>
using namespace std;

int main() {
    int n, target;
    cin >> n >> target;
    vector<int> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    int l = 0, r = n - 1;
    bool found = false;
    while (l < r) {
        int s = a[l] + a[r];
        if (s == target) {
            found = true;
            break;
        } else if (s < target) {
            l++;
        } else {
            r--;
        }
    }
    if (found) cout << l << " " << r << endl;
    else cout << "none" << endl;
    return 0;
}
''',
            'Java': r'''import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int target = sc.nextInt();
        int[] a = new int[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextInt();
        int l = 0, r = n - 1;
        boolean found = false;
        while (l < r) {
            int s = a[l] + a[r];
            if (s == target) {
                found = true;
                break;
            } else if (s < target) {
                l++;
            } else {
                r--;
            }
        }
        System.out.println(found ? l + " " + r : "none");
    }
}
''',
            'JavaScript': r'''const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0], target = t[1];
const a = t.slice(2, 2 + n);
let l = 0, r = n - 1, found = false;
while (l < r) {
  const s = a[l] + a[r];
  if (s === target) {
    found = true;
    break;
  } else if (s < target) {
    l++;
  } else {
    r--;
  }
}
console.log(found ? l + ' ' + r : 'none');
''',
        }},
        {'type': 'note', 'text': 'Why is it safe to skip pairs? When the sum is too small, `a[l]` paired with anything at or before `r` is even smaller, so `a[l]` can never be part of an answer. We lose nothing by dropping it.'},

        {'type': 'h2', 'text': 'A window of fixed size'},
        {'type': 'p', 'text': 'Task: the largest sum of any `k` neighbouring numbers. Instead of adding `k` numbers for every start, add the first window once. After that, each step slides the window one place: add the new item on the right and subtract the item that left on the left.'},
        {'type': 'code', 'title': 'Best sum of k neighbours', 'input': '6 3\n1 4 2 10 2 3\n', 'output': '16\n', 'code': {
            'Python': r'''n, k = map(int, input().split())
a = list(map(int, input().split()))
window = sum(a[:k])
best = window
for i in range(k, n):
    window += a[i] - a[i - k]
    best = max(best, window)
print(best)
''',
            'C++': r'''#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<long long> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    long long window = 0;
    for (int i = 0; i < k; i++) window += a[i];
    long long best = window;
    for (int i = k; i < n; i++) {
        window += a[i] - a[i - k];
        best = max(best, window);
    }
    cout << best << endl;
    return 0;
}
''',
            'Java': r'''import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int k = sc.nextInt();
        long[] a = new long[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextLong();
        long window = 0;
        for (int i = 0; i < k; i++) window += a[i];
        long best = window;
        for (int i = k; i < n; i++) {
            window += a[i] - a[i - k];
            best = Math.max(best, window);
        }
        System.out.println(best);
    }
}
''',
            'JavaScript': r'''const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0], k = t[1];
const a = t.slice(2, 2 + n);
let window = 0;
for (let i = 0; i < k; i++) window += a[i];
let best = window;
for (let i = k; i < n; i++) {
  window += a[i] - a[i - k];
  best = Math.max(best, window);
}
console.log(best);
''',
        }},

        {'type': 'h2', 'text': 'A window that grows and shrinks'},
        {'type': 'p', 'text': 'Sometimes the window size is not fixed. Task: the length of the longest stretch of a string with no repeated letter. The recipe has three beats:'},
        {'type': 'list', 'ordered': True, 'items': [
            'Move the right edge forward to add a new character.',
            'While the window breaks the rule (the new character is already inside), move the left edge forward, removing characters, until the rule holds again.',
            'After each step the window is valid. Record its length if it is the best so far.',
        ]},
        {'type': 'diagram', 'text': (
            'a b c a b c b b\n'
            '[a b c]            length 3, valid\n'
            '  b c [a]          adding a: the old a is inside, so left moves past it\n'
            '    [c a b]        length 3\n'
            'The left edge only ever moves right, so both edges together make at most 2n moves.')},
        {'type': 'code', 'title': 'Longest stretch with no repeated letter', 'input': 'abcabcbb\n', 'output': '3\n', 'code': {
            'Python': r'''s = input().strip()
seen = set()
left = 0
best = 0
for right, ch in enumerate(s):
    while ch in seen:
        seen.remove(s[left])
        left += 1
    seen.add(ch)
    best = max(best, right - left + 1)
print(best)
''',
            'C++': r'''#include <algorithm>
#include <iostream>
#include <string>
#include <unordered_set>
using namespace std;

int main() {
    string s;
    cin >> s;
    unordered_set<char> seen;
    int left = 0, best = 0;
    for (int right = 0; right < (int)s.size(); right++) {
        while (seen.count(s[right])) {
            seen.erase(s[left]);
            left++;
        }
        seen.insert(s[right]);
        best = max(best, right - left + 1);
    }
    cout << best << endl;
    return 0;
}
''',
            'Java': r'''import java.util.HashSet;
import java.util.Scanner;
import java.util.Set;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String s = sc.next();
        Set<Character> seen = new HashSet<>();
        int left = 0, best = 0;
        for (int right = 0; right < s.length(); right++) {
            while (seen.contains(s.charAt(right))) {
                seen.remove(s.charAt(left));
                left++;
            }
            seen.add(s.charAt(right));
            best = Math.max(best, right - left + 1);
        }
        System.out.println(best);
    }
}
''',
            'JavaScript': r'''const s = require('fs').readFileSync(0, 'utf8').trim();
const seen = new Set();
let left = 0, best = 0;
for (let right = 0; right < s.length; right++) {
  while (seen.has(s[right])) {
    seen.delete(s[left]);
    left++;
  }
  seen.add(s[right]);
  best = Math.max(best, right - left + 1);
}
console.log(best);
''',
        }},
        {'type': 'p', 'text': 'The inner `while` loop may look like a nested loop, but `left` never moves backwards. Over the whole run it moves at most `n` times in total, so the work is O(n).'},

        {'type': 'h2', 'text': 'Which one do I use?'},
        {'type': 'table', 'head': ['Clue in the problem', 'Pattern'], 'rows': [
            ['Sorted array, pair or triple with a sum', 'Pointers from both ends'],
            ['Reverse, palindrome check, compare mirrored items', 'Pointers from both ends'],
            ['Best / total of exactly k neighbours', 'Fixed window'],
            ['Longest or shortest stretch that obeys a rule', 'Growing and shrinking window'],
        ]},
    ],
    'takeaways': [
        'Two pointers replace two nested loops with two markers that each walk the array once: O(n) instead of O(n squared).',
        'Pointers from both ends need a reason to move: compare, then move the side that cannot be part of an answer.',
        'A fixed window updates its total by adding the new item and subtracting the old one.',
        'A flexible window grows on the right and shrinks on the left until it is valid again.',
        'The left edge never goes backwards, so even the nested-looking loop is O(n) in total.',
    ],
    'practice': ['widest-container', 'best-window-sum', 'longest-unique-run'],
}
