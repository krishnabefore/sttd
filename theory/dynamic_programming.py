'''Article: Dynamic programming.'''

ARTICLE = {
    'slug': 'dynamic-programming',
    'title': 'Dynamic Programming',
    'unit': 'Dynamic Programming',
    'summary': 'Turn a slow recursion that repeats itself into a table you fill once. A four-step recipe, applied to stairs, non-adjacent sums and coin change.',
    'level': 'Intermediate',
    'minutes': 20,
    'blocks': [
        {'type': 'h2', 'text': 'The problem DP solves'},
        {'type': 'p', 'text': 'Some recursive solutions are correct but absurdly slow, because they solve the **same small problem again and again**. Look at the calls needed for the 5th Fibonacci number:'},
        {'type': 'diagram', 'text': (
            'fib(5)\n'
            '  fib(4)\n'
            '    fib(3)\n'
            '      fib(2)\n'
            '      fib(1)\n'
            '    fib(2)            <- computed again\n'
            '  fib(3)              <- computed again\n'
            '    fib(2)            <- and again\n'
            '    fib(1)')},
        {'type': 'p', 'text': 'The number of calls roughly doubles with every extra step, so fib(45) would take billions of calls. But there are only 45 different subproblems. **Dynamic programming (DP)** means: solve each subproblem **once**, remember its answer, and reuse it.'},
        {'type': 'p', 'text': 'A problem is a DP candidate when it has two properties:'},
        {'type': 'list', 'items': [
            '**Overlapping subproblems**: the same smaller questions come up repeatedly.',
            '**Optimal substructure**: the answer to the big question can be built from the answers to smaller ones.',
        ]},

        {'type': 'h2', 'text': 'A four-step recipe'},
        {'type': 'table', 'head': ['Step', 'Question to ask', 'Stairs example'], 'rows': [
            ['1. State', 'What does one table entry mean?', 'ways[i] = number of ways to reach step i'],
            ['2. Transition', 'How is an entry built from smaller entries?', 'ways[i] = ways[i - 1] + ways[i - 2]'],
            ['3. Base cases', 'Which entries are known without computing?', 'ways[1] = 1, ways[2] = 2'],
            ['4. Order and answer', 'In what order do I fill the table, and which entry is the answer?', 'From small i to large i; the answer is ways[n]'],
        ]},
        {'type': 'note', 'text': 'Most of the work is step 1. If you can say in one sentence what `dp[i]` means, the rest follows. Write that sentence as a comment before you write any code.'},

        {'type': 'h2', 'text': 'Example 1: climbing stairs'},
        {'type': 'p', 'text': 'You climb N steps, taking 1 or 2 steps at a time. How many different ways reach the top? To stand on step i, your last move was either from step i - 1 (a 1-step move) or from step i - 2 (a 2-step move). So the number of ways to reach i is the sum of those two.'},
        {'type': 'code', 'title': 'Climbing stairs (bottom-up table)', 'input': '10\n', 'output': '89\n', 'code': {
            'Python': r'''n = int(input())
ways = [0] * (n + 2)
ways[1], ways[2] = 1, 2
for i in range(3, n + 1):
    ways[i] = ways[i - 1] + ways[i - 2]
print(ways[n])
''',
            'C++': r'''#include <iostream>
#include <vector>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<long long> ways(n + 3, 0);
    ways[1] = 1;
    ways[2] = 2;
    for (int i = 3; i <= n; i++) ways[i] = ways[i - 1] + ways[i - 2];
    cout << ways[n] << endl;
    return 0;
}
''',
            'Java': r'''import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        long[] ways = new long[n + 3];
        ways[1] = 1;
        ways[2] = 2;
        for (int i = 3; i <= n; i++) ways[i] = ways[i - 1] + ways[i - 2];
        System.out.println(ways[n]);
    }
}
''',
            'JavaScript': r'''const n = parseInt(require('fs').readFileSync(0, 'utf8').trim());
const ways = new Array(n + 3).fill(0);
ways[1] = 1;
ways[2] = 2;
for (let i = 3; i <= n; i++) ways[i] = ways[i - 1] + ways[i - 2];
console.log(ways[n]);
''',
        }},
        {'type': 'p', 'text': 'This is **bottom-up** DP: fill the table from the smallest case upwards. The other style is **top-down**: keep the recursive function but add a notebook (a dictionary or array) that stores each answer the first time it is computed. Both do the same work. Bottom-up avoids deep recursion; top-down is sometimes easier to write.'},
        {'type': 'p', 'text': 'Since `ways[i]` only needs the last two entries, you can even keep just two variables instead of a whole table. That trick is common once the idea is clear.'},

        {'type': 'h2', 'text': 'Example 2: the best sum with no two neighbours'},
        {'type': 'p', 'text': 'A row of houses holds money. You cannot take from two houses that are next to each other. What is the most you can collect? Think about one house at a time and remember two numbers: the best total if you **took** the previous house, and the best total if you **skipped** it.'},
        {'type': 'list', 'items': [
            'If you take this house, the previous one must have been skipped: `take = skip + x`.',
            'If you skip this house, you are free to have taken or skipped the previous one, so keep the better: `skip = max(take, skip)`.',
        ]},
        {'type': 'diagram', 'text': (
            'houses     2    7    9    3    1    8\n'
            'take       2    7   11   10   12   19\n'
            'skip       0    2    7   11   11   12\n'
            '\n'
            'answer = max(take, skip) at the end = 19   (2 + 9 + 8)')},
        {'type': 'code', 'title': 'Best sum with no two neighbours', 'input': '6\n2 7 9 3 1 8\n', 'output': '19\n', 'code': {
            'Python': r'''n = int(input())
a = list(map(int, input().split()))
take, skip = 0, 0
for x in a:
    take, skip = skip + x, max(take, skip)
print(max(take, skip))
''',
            'C++': r'''#include <algorithm>
#include <iostream>
using namespace std;

int main() {
    int n;
    cin >> n;
    long long take = 0, skip = 0;
    for (int i = 0; i < n; i++) {
        long long x;
        cin >> x;
        long long newTake = skip + x;
        long long newSkip = max(take, skip);
        take = newTake;
        skip = newSkip;
    }
    cout << max(take, skip) << endl;
    return 0;
}
''',
            'Java': r'''import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        long take = 0, skip = 0;
        for (int i = 0; i < n; i++) {
            long x = sc.nextLong();
            long newTake = skip + x;
            long newSkip = Math.max(take, skip);
            take = newTake;
            skip = newSkip;
        }
        System.out.println(Math.max(take, skip));
    }
}
''',
            'JavaScript': r'''const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0];
let take = 0, skip = 0;
for (let i = 0; i < n; i++) {
  const x = t[1 + i];
  const newTake = skip + x;
  const newSkip = Math.max(take, skip);
  take = newTake;
  skip = newSkip;
}
console.log(Math.max(take, skip));
''',
        }},
        {'type': 'warn', 'text': 'Compute both new values from the **old** ones before you overwrite anything. If you update `take` first and then use it to compute `skip`, you are mixing two different houses.'},

        {'type': 'h2', 'text': 'Example 3: fewest coins'},
        {'type': 'p', 'text': 'Given coin values (each usable any number of times) and a target amount, find the fewest coins that add up to the target, or report that it is impossible. Greedy (always take the biggest coin) can fail, for example for coins 1, 3, 4 and amount 6: greedy gives 4 + 1 + 1 (three coins) but 3 + 3 uses two.'},
        {'type': 'list', 'items': [
            '**State**: `dp[a]` = the fewest coins that make amount `a`.',
            '**Transition**: the last coin used is some coin `c`, so `dp[a] = min(dp[a - c] + 1)` over all coins `c <= a`.',
            '**Base case**: `dp[0] = 0` (no coins make 0). Everything else starts as "impossible" (infinity).',
            '**Order**: amounts from 1 up to the target. The answer is `dp[target]`, or -1 if it is still infinity.',
        ]},
        {'type': 'diagram', 'text': (
            'coins 1 2 5, target 11\n'
            'amount  0  1  2  3  4  5  6  7  8  9 10 11\n'
            'dp      0  1  1  2  2  1  2  2  3  3  2  3\n'
            '\n'
            'dp[11] = min(dp[10] + 1, dp[9] + 1, dp[6] + 1) = min(3, 4, 3) = 3   (5 + 5 + 1)')},
        {'type': 'code', 'title': 'Fewest coins to make an amount', 'input': '3 11\n1 2 5\n', 'output': '3\n', 'code': {
            'Python': r'''c, target = map(int, input().split())
coins = list(map(int, input().split()))
INF = float('inf')
dp = [0] + [INF] * target
for amount in range(1, target + 1):
    for coin in coins:
        if coin <= amount and dp[amount - coin] + 1 < dp[amount]:
            dp[amount] = dp[amount - coin] + 1
print(dp[target] if dp[target] != INF else -1)
''',
            'C++': r'''#include <iostream>
#include <vector>
using namespace std;

int main() {
    int c, target;
    cin >> c >> target;
    vector<int> coins(c);
    for (int i = 0; i < c; i++) cin >> coins[i];
    const int INF = 1000000000;
    vector<int> dp(target + 1, INF);
    dp[0] = 0;
    for (int amount = 1; amount <= target; amount++) {
        for (int coin : coins) {
            if (coin <= amount && dp[amount - coin] + 1 < dp[amount]) {
                dp[amount] = dp[amount - coin] + 1;
            }
        }
    }
    cout << (dp[target] >= INF ? -1 : dp[target]) << endl;
    return 0;
}
''',
            'Java': r'''import java.util.Arrays;
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int c = sc.nextInt();
        int target = sc.nextInt();
        int[] coins = new int[c];
        for (int i = 0; i < c; i++) coins[i] = sc.nextInt();
        final int INF = 1000000000;
        int[] dp = new int[target + 1];
        Arrays.fill(dp, INF);
        dp[0] = 0;
        for (int amount = 1; amount <= target; amount++) {
            for (int coin : coins) {
                if (coin <= amount && dp[amount - coin] + 1 < dp[amount]) {
                    dp[amount] = dp[amount - coin] + 1;
                }
            }
        }
        System.out.println(dp[target] >= INF ? -1 : dp[target]);
    }
}
''',
            'JavaScript': r'''const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const c = t[0], target = t[1];
const coins = t.slice(2, 2 + c);
const dp = new Array(target + 1).fill(Infinity);
dp[0] = 0;
for (let amount = 1; amount <= target; amount++) {
  for (const coin of coins) {
    if (coin <= amount && dp[amount - coin] + 1 < dp[amount]) {
      dp[amount] = dp[amount - coin] + 1;
    }
  }
}
console.log(dp[target] === Infinity ? -1 : dp[target]);
''',
        }},
        {'type': 'p', 'text': 'The cost is the table size times the work per entry: `target x number of coins`. For a target of 10000 and 20 coins that is only 200000 steps, where trying all combinations would never finish.'},

        {'type': 'h2', 'text': 'How to spot a DP problem'},
        {'type': 'table', 'head': ['Clue in the problem', 'Typical state'], 'rows': [
            ['"Number of ways to reach / make ..."', 'dp[i] = ways for size i'],
            ['"Minimum / maximum cost to reach ..."', 'dp[i] = best value for size i'],
            ['Choose or skip each item, with a limit (weight, money)', 'dp[i][w] or dp[w] = best using a budget of w'],
            ['Longest or best subsequence', 'dp[i] = best ending at position i'],
            ['Greedy looks tempting but a counter-example exists', 'Try DP over the choices'],
        ]},
        {'type': 'note', 'text': 'Start with the brute-force recursion, find the repeated subproblems, then add a table. Going straight to the table is much harder than evolving it from a recursion you already understand.'},
    ],
    'takeaways': [
        'DP is recursion that remembers: solve each distinct subproblem once and reuse the answer.',
        'Use it when subproblems overlap and the answer can be built from smaller answers.',
        'The recipe: define the state, find the transition, set the base cases, choose the fill order and the answer cell.',
        'Bottom-up fills a table from small to large; top-down is recursion plus a notebook. Same work, different style.',
        'When an entry only needs the last one or two entries, two variables replace the whole table.',
        'Greedy can fail where DP works, as with coins 1, 3, 4 and amount 6.',
    ],
    'practice': ['fewest-coins', 'no-neighbours-sum', 'climbing-stairs', 'knapsack-01', 'longest-increasing-subseq'],
}
