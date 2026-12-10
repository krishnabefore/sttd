'''Article: Sorting.'''

ARTICLE = {
    'slug': 'sorting',
    'title': 'Sorting: Order, Keys and Merge Sort',
    'unit': 'Sorting',
    'summary': 'Why sorting is the first step of so many solutions, how to sort by your own rule, how merge sort reaches O(n log n), and the sort-then-scan pattern.',
    'level': 'Intermediate',
    'minutes': 17,
    'blocks': [
        {'type': 'h2', 'text': 'Why sorting matters'},
        {'type': 'p', 'text': 'Sorting is rarely the goal. It is a **preparation step** that makes the real question easy. Once data is in order, equal values sit next to each other, the smallest and largest are at the ends, you can use binary search, and two neighbours tell you everything about the gap between them.'},
        {'type': 'p', 'text': 'In almost every language you do not write the sort yourself. You call the built-in one, which runs in **O(n log n)**. What you do have to get right is the **rule** that decides the order, and you should understand why O(n log n) is possible, because that idea (split, solve halves, combine) shows up again and again.'},

        {'type': 'h2', 'text': 'Sorting by your own rule'},
        {'type': 'p', 'text': 'Real data is rarely a plain list of numbers. It is students with scores, orders with dates, words with counts. You tell the sort what to compare by giving it a **key** (Python) or a **comparator** (C++, Java, JavaScript).'},
        {'type': 'p', 'text': 'Task: sort students by score, highest first. If two scores are equal, the name in alphabetical order comes first. A rule with a tie-breaker is just a list of comparisons: look at the first, and only if it is a tie, look at the next.'},
        {'type': 'code', 'title': 'Sort by score (high to low), ties by name', 'input': '4\nasha 80\nravi 95\nmeena 80\nkiran 70\n', 'output': 'ravi 95\nasha 80\nmeena 80\nkiran 70\n', 'code': {
            'Python': r'''n = int(input())
rows = []
for _ in range(n):
    name, score = input().split()
    rows.append((name, int(score)))
rows.sort(key=lambda r: (-r[1], r[0]))
for name, score in rows:
    print(name, score)
''',
            'C++': r'''#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<pair<string, int>> rows(n);
    for (int i = 0; i < n; i++) cin >> rows[i].first >> rows[i].second;
    sort(rows.begin(), rows.end(), [](const pair<string, int>& a, const pair<string, int>& b) {
        if (a.second != b.second) return a.second > b.second;
        return a.first < b.first;
    });
    for (auto& r : rows) cout << r.first << " " << r.second << endl;
    return 0;
}
''',
            'Java': r'''import java.util.Arrays;
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        String[] names = new String[n];
        int[] scores = new int[n];
        Integer[] order = new Integer[n];
        for (int i = 0; i < n; i++) {
            names[i] = sc.next();
            scores[i] = sc.nextInt();
            order[i] = i;
        }
        Arrays.sort(order, (x, y) -> {
            if (scores[x] != scores[y]) return scores[y] - scores[x];
            return names[x].compareTo(names[y]);
        });
        for (int i : order) System.out.println(names[i] + " " + scores[i]);
    }
}
''',
            'JavaScript': r'''const lines = require('fs').readFileSync(0, 'utf8').trim().split('\n');
const n = parseInt(lines[0]);
const rows = [];
for (let i = 1; i <= n; i++) {
  const [name, score] = lines[i].split(' ');
  rows.push([name, parseInt(score)]);
}
rows.sort((a, b) => (b[1] - a[1]) || (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0));
for (const [name, score] of rows) console.log(name + ' ' + score);
''',
        }},
        {'type': 'warn', 'text': 'JavaScript sorts **as text** unless you pass a comparator: `[10, 9, 1].sort()` gives `[1, 10, 9]`. For numbers always write `.sort((a, b) => a - b)`.'},
        {'type': 'note', 'text': 'A sort is **stable** when items that compare equal keep their original order. Python and Java (for objects) are stable. C++ `std::sort` is not; use `std::stable_sort` when the order of ties matters.'},

        {'type': 'h2', 'text': 'How O(n log n) is possible: merge sort'},
        {'type': 'p', 'text': 'Simple sorts such as bubble, selection and insertion sort compare almost every pair and cost O(n squared). **Merge sort** is faster because it uses a simple fact: merging two lists that are already sorted is cheap, one pass.'},
        {'type': 'list', 'ordered': True, 'items': [
            '**Split** the list into two halves.',
            '**Sort** each half the same way (a recursive call). A list of one item is already sorted: that is the base case.',
            '**Merge** the two sorted halves: keep one marker in each, always take the smaller front item.',
        ]},
        {'type': 'diagram', 'text': (
            '[5 2 9 1 5 6 3 ]\n'
            '[5 2 9] [1 5 6 3]            split\n'
            '[5] [2 9]  [1 5] [6 3]       split again\n'
            '[5] [2] [9] [1] [5] [6] [3]  single items are sorted\n'
            '[5] [2 9]  [1 5] [3 6]       merge\n'
            '[2 5 9]    [1 3 5 6]         merge\n'
            '[1 2 3 5 5 6 9]              merge')},
        {'type': 'p', 'text': 'The list is halved about **log n** times, and every level of merging touches each item once, which is **n** work per level. Together: n x log n.'},
        {'type': 'code', 'title': 'Merge sort', 'input': '7\n5 2 9 1 5 6 3\n', 'output': '1 2 3 5 5 6 9\n', 'code': {
            'Python': r'''def merge_sort(a):
    if len(a) <= 1:
        return a
    mid = len(a) // 2
    left = merge_sort(a[:mid])
    right = merge_sort(a[mid:])
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


n = int(input())
a = list(map(int, input().split()))
print(*merge_sort(a))
''',
            'C++': r'''#include <iostream>
#include <vector>
using namespace std;

vector<int> mergeSort(const vector<int>& a) {
    if (a.size() <= 1) return a;
    size_t mid = a.size() / 2;
    vector<int> left = mergeSort(vector<int>(a.begin(), a.begin() + mid));
    vector<int> right = mergeSort(vector<int>(a.begin() + mid, a.end()));
    vector<int> merged;
    size_t i = 0, j = 0;
    while (i < left.size() && j < right.size()) {
        if (left[i] <= right[j]) merged.push_back(left[i++]);
        else merged.push_back(right[j++]);
    }
    while (i < left.size()) merged.push_back(left[i++]);
    while (j < right.size()) merged.push_back(right[j++]);
    return merged;
}

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    vector<int> sorted = mergeSort(a);
    for (int i = 0; i < n; i++) cout << sorted[i] << (i + 1 < n ? " " : "\n");
    return 0;
}
''',
            'Java': r'''import java.util.Arrays;
import java.util.Scanner;

public class Main {
    static int[] mergeSort(int[] a) {
        if (a.length <= 1) return a;
        int mid = a.length / 2;
        int[] left = mergeSort(Arrays.copyOfRange(a, 0, mid));
        int[] right = mergeSort(Arrays.copyOfRange(a, mid, a.length));
        int[] merged = new int[a.length];
        int i = 0, j = 0, k = 0;
        while (i < left.length && j < right.length) {
            if (left[i] <= right[j]) merged[k++] = left[i++];
            else merged[k++] = right[j++];
        }
        while (i < left.length) merged[k++] = left[i++];
        while (j < right.length) merged[k++] = right[j++];
        return merged;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int[] a = new int[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextInt();
        int[] sorted = mergeSort(a);
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < n; i++) sb.append(sorted[i]).append(i + 1 < n ? " " : "");
        System.out.println(sb);
    }
}
''',
            'JavaScript': r'''function mergeSort(a) {
  if (a.length <= 1) return a;
  const mid = Math.floor(a.length / 2);
  const left = mergeSort(a.slice(0, mid));
  const right = mergeSort(a.slice(mid));
  const merged = [];
  let i = 0, j = 0;
  while (i < left.length && j < right.length) {
    if (left[i] <= right[j]) merged.push(left[i++]);
    else merged.push(right[j++]);
  }
  while (i < left.length) merged.push(left[i++]);
  while (j < right.length) merged.push(right[j++]);
  return merged;
}

const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0];
console.log(mergeSort(t.slice(1, 1 + n)).join(' '));
''',
        }},
        {'type': 'note', 'text': 'Using `<=` when comparing the two front items takes the left one on a tie. That is what makes merge sort stable.'},

        {'type': 'h2', 'text': 'The sort-then-scan pattern'},
        {'type': 'p', 'text': 'Many problems that look like "compare every pair" become one pass after sorting, because the best partner of an item is always its neighbour. Task: the smallest difference between any two numbers. Checking every pair is O(n squared). After sorting, the closest two numbers must be next to each other, so you only look at neighbours.'},
        {'type': 'diagram', 'text': (
            'values        8  1 14  5 20 11\n'
            'sorted        1  5  8 11 14 20\n'
            'gaps            4  3  3  3  6      smallest gap = 3')},
        {'type': 'code', 'title': 'Smallest gap between two numbers', 'input': '6\n8 1 14 5 20 11\n', 'output': '3\n', 'code': {
            'Python': r'''n = int(input())
a = sorted(map(int, input().split()))
best = min(a[i + 1] - a[i] for i in range(n - 1))
print(best)
''',
            'C++': r'''#include <algorithm>
#include <climits>
#include <iostream>
#include <vector>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    sort(a.begin(), a.end());
    int best = INT_MAX;
    for (int i = 0; i + 1 < n; i++) best = min(best, a[i + 1] - a[i]);
    cout << best << endl;
    return 0;
}
''',
            'Java': r'''import java.util.Arrays;
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int[] a = new int[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextInt();
        Arrays.sort(a);
        int best = Integer.MAX_VALUE;
        for (int i = 0; i + 1 < n; i++) best = Math.min(best, a[i + 1] - a[i]);
        System.out.println(best);
    }
}
''',
            'JavaScript': r'''const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0];
const a = t.slice(1, 1 + n).sort((x, y) => x - y);
let best = Infinity;
for (let i = 0; i + 1 < n; i++) best = Math.min(best, a[i + 1] - a[i]);
console.log(best);
''',
        }},
        {'type': 'p', 'text': 'The same idea merges overlapping time slots: sort the intervals by start time, then walk through them once and either extend the current interval or start a new one.'},

        {'type': 'h2', 'text': 'Which sort is which?'},
        {'type': 'table', 'head': ['Sort', 'Time', 'Notes'], 'rows': [
            ['Bubble, selection, insertion', 'O(n squared)', 'Easy to write; fine for tiny lists. Insertion sort is quick on nearly sorted data.'],
            ['Merge sort', 'O(n log n)', 'Always n log n, stable, needs O(n) extra space.'],
            ['Quick sort', 'O(n log n) on average', 'Fast in practice, sorts in place; a bad pivot can cost O(n squared).'],
            ['Counting sort', 'O(n + k)', 'Only for small whole-number values in a range of size k.'],
            ['Built-in sort', 'O(n log n)', 'What you should use in practice and in interviews.'],
        ], 'caption': 'n is the number of items.'},
    ],
    'takeaways': [
        'Sorting is usually a first step: afterwards equal items are adjacent, extremes are at the ends and neighbours hold the answer.',
        'Use the built-in sort, which is O(n log n). Spend your effort on the key or comparator, including tie-breakers.',
        'Merge sort splits in half, sorts each half and merges: log n levels with n work each.',
        'Stable sorts keep the original order of equal items. In C++ use stable_sort when that matters.',
        'In JavaScript always pass a numeric comparator, or numbers are sorted as text.',
        'Sort-then-scan turns "check every pair" into one pass over neighbours.',
    ],
    'practice': ['merge-intervals', 'most-frequent-values'],
}
