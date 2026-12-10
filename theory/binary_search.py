'''Article: Binary search.'''

ARTICLE = {
    'slug': 'binary-search',
    'title': 'Binary Search',
    'unit': 'Searching',
    'summary': 'Find a value in a sorted list by halving the search range, and use the same idea to find the first position that works.',
    'level': 'Beginner',
    'minutes': 14,
    'blocks': [
        {'type': 'h2', 'text': 'The idea'},
        {'type': 'p', 'text': 'Imagine looking for a word in a dictionary. You do not start at page one. You open the book in the middle, see whether your word comes before or after that page, and throw away the half that cannot contain it. Then you repeat on the half that is left.'},
        {'type': 'p', 'text': 'That is **binary search**. It needs one thing: the data must be **sorted**. Each step cuts the range in half, so a list of one million items needs at most about 20 steps instead of one million.'},
        {'type': 'diagram', 'text': (
            'find 7 in  [2, 4, 7, 9, 12]      index:  0  1  2  3  4\n'
            '\n'
            'lo=0 hi=4  mid=2  a[2]=7  -> found at index 2\n'
            '\n'
            'find 9 in  [2, 4, 7, 9, 12]\n'
            'lo=0 hi=4  mid=2  a[2]=7  < 9 -> throw away the left half, lo=3\n'
            'lo=3 hi=4  mid=3  a[3]=9  -> found at index 3')},

        {'type': 'h2', 'text': 'Step by step'},
        {'type': 'list', 'ordered': True, 'items': [
            'Keep two markers, `lo` and `hi`, around the part of the list that could still hold the answer.',
            'Look at the middle item, `mid = (lo + hi) / 2`.',
            'If it equals the target, you are done. If it is smaller than the target, the answer must be to the right, so move `lo` to `mid + 1`. If it is larger, move `hi` to `mid - 1`.',
            'Stop when `lo` goes past `hi`. The target is not in the list.',
        ]},
        {'type': 'code', 'title': 'Find a value (print its index, or -1)', 'input': '5 7\n2 4 7 9 12\n', 'output': '2\n', 'code': {
            'Python': r'''n, x = map(int, input().split())
a = list(map(int, input().split()))
lo, hi = 0, n - 1
ans = -1
while lo <= hi:
    mid = (lo + hi) // 2
    if a[mid] == x:
        ans = mid
        break
    elif a[mid] < x:
        lo = mid + 1
    else:
        hi = mid - 1
print(ans)
''',
            'C++': r'''#include <iostream>
#include <vector>
using namespace std;

int main() {
    int n, x;
    cin >> n >> x;
    vector<int> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    int lo = 0, hi = n - 1, ans = -1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] == x) {
            ans = mid;
            break;
        } else if (a[mid] < x) {
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    cout << ans << endl;
    return 0;
}
''',
            'Java': r'''import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int x = sc.nextInt();
        int[] a = new int[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextInt();
        int lo = 0, hi = n - 1, ans = -1;
        while (lo <= hi) {
            int mid = lo + (hi - lo) / 2;
            if (a[mid] == x) {
                ans = mid;
                break;
            } else if (a[mid] < x) {
                lo = mid + 1;
            } else {
                hi = mid - 1;
            }
        }
        System.out.println(ans);
    }
}
''',
            'JavaScript': r'''const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0], x = t[1];
const a = t.slice(2, 2 + n);
let lo = 0, hi = n - 1, ans = -1;
while (lo <= hi) {
  const mid = Math.floor((lo + hi) / 2);
  if (a[mid] === x) {
    ans = mid;
    break;
  } else if (a[mid] < x) {
    lo = mid + 1;
  } else {
    hi = mid - 1;
  }
}
console.log(ans);
''',
        }},
        {'type': 'note', 'text': 'In C++ and Java write `lo + (hi - lo) / 2` instead of `(lo + hi) / 2`. With very large numbers, `lo + hi` can overflow. Python and JavaScript do not have this problem.'},

        {'type': 'h2', 'text': 'Finding the first position that works'},
        {'type': 'p', 'text': 'Real problems rarely ask "is it there?". More often they ask "where does it first appear?" or "where would it be inserted?". The loop changes shape a little: `hi` starts at `n` (one past the end) and we never throw away `mid` when it might be the answer.'},
        {'type': 'p', 'text': 'The loop keeps the answer inside `[lo, hi]`. If `a[mid] < x`, then `mid` is too small, so `lo = mid + 1`. Otherwise `mid` could be the answer, so `hi = mid`. When `lo == hi` we have found the first index whose value is at least `x`.'},
        {'type': 'code', 'title': 'First index whose value is at least x', 'input': '6 5\n1 3 5 5 5 8\n', 'output': '2\n', 'code': {
            'Python': r'''n, x = map(int, input().split())
a = list(map(int, input().split()))
lo, hi = 0, n
while lo < hi:
    mid = (lo + hi) // 2
    if a[mid] < x:
        lo = mid + 1
    else:
        hi = mid
print(lo)
''',
            'C++': r'''#include <iostream>
#include <vector>
using namespace std;

int main() {
    int n, x;
    cin >> n >> x;
    vector<int> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    int lo = 0, hi = n;
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] < x) lo = mid + 1;
        else hi = mid;
    }
    cout << lo << endl;
    return 0;
}
''',
            'Java': r'''import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int x = sc.nextInt();
        int[] a = new int[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextInt();
        int lo = 0, hi = n;
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2;
            if (a[mid] < x) lo = mid + 1;
            else hi = mid;
        }
        System.out.println(lo);
    }
}
''',
            'JavaScript': r'''const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0], x = t[1];
const a = t.slice(2, 2 + n);
let lo = 0, hi = n;
while (lo < hi) {
  const mid = Math.floor((lo + hi) / 2);
  if (a[mid] < x) lo = mid + 1;
  else hi = mid;
}
console.log(lo);
''',
        }},
        {'type': 'p', 'text': 'If the answer is `n`, every item is smaller than `x`: `x` would go at the very end. Because the list has three 5s, the loop returns the position of the first one, index 2.'},

        {'type': 'h2', 'text': 'Binary search on the answer'},
        {'type': 'p', 'text': 'You can binary search even when there is no list. You only need a yes/no question that is "no, no, no, yes, yes, yes": once it turns true, it stays true. Example: the integer square root of `x` is the largest `r` with `r * r <= x`. Small numbers pass the test, big numbers fail, so we can search for the border.'},
        {'type': 'code', 'title': 'Integer square root', 'input': '50\n', 'output': '7\n', 'code': {
            'Python': r'''x = int(input())
lo, hi = 0, x
while lo < hi:
    mid = (lo + hi + 1) // 2
    if mid * mid <= x:
        lo = mid
    else:
        hi = mid - 1
print(lo)
''',
            'C++': r'''#include <iostream>
using namespace std;

int main() {
    long long x;
    cin >> x;
    long long lo = 0, hi = x;
    while (lo < hi) {
        long long mid = (lo + hi + 1) / 2;
        if (mid * mid <= x) lo = mid;
        else hi = mid - 1;
    }
    cout << lo << endl;
    return 0;
}
''',
            'Java': r'''import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        long x = sc.nextLong();
        long lo = 0, hi = x;
        while (lo < hi) {
            long mid = (lo + hi + 1) / 2;
            if (mid * mid <= x) lo = mid;
            else hi = mid - 1;
        }
        System.out.println(lo);
    }
}
''',
            'JavaScript': r'''const x = Number(require('fs').readFileSync(0, 'utf8').trim());
let lo = 0, hi = x;
while (lo < hi) {
  const mid = Math.floor((lo + hi + 1) / 2);
  if (mid * mid <= x) lo = mid;
  else hi = mid - 1;
}
console.log(lo);
''',
        }},
        {'type': 'warn', 'text': 'Notice `mid = (lo + hi + 1) / 2` here. When the loop does `lo = mid`, a plain `(lo + hi) / 2` can give `mid == lo` and the loop would never end. Round up whenever you keep `mid` on the low side.'},

        {'type': 'h2', 'text': 'Common mistakes'},
        {'type': 'list', 'items': [
            'Using binary search on data that is not sorted.',
            'An infinite loop from `lo = mid` with a rounded-down `mid`.',
            'Off-by-one errors: decide first whether `hi` is inclusive (`n - 1`) or one past the end (`n`), and keep every line consistent with that choice.',
            'Forgetting the "not found" case.',
        ]},
        {'type': 'table', 'head': ['', 'Time', 'Extra memory'], 'rows': [
            ['Linear search', 'O(n)', 'O(1)'],
            ['Binary search', 'O(log n)', 'O(1)'],
        ], 'caption': 'Binary search needs the data to be sorted.'},
    ],
    'takeaways': [
        'Binary search needs sorted data (or a yes/no test that flips once) and halves the range each step.',
        'It runs in O(log n), about 20 steps for a million items.',
        'Choose an invariant first: is hi inclusive or one past the end? Then keep every line consistent with it.',
        'To find the first position that works, use `hi = mid` when mid could be the answer.',
        'When you keep `mid` as `lo`, round the middle up to avoid an infinite loop.',
    ],
    'practice': ['binary-search-queries'],
}
