"""DSA Topics 8-13: Binary Search, Recursion, Linked Lists, Trees, Graphs, Dynamic Programming."""

TOPICS_DSA_PART2 = [
    {
        'subject_slug': 'dsa',
        'slug': 'binary-search',
        'name': 'Binary Search',
        'summary': 'Halving search space, lower/upper bounds, rotated arrays, and binary search on answer.',
        'difficulty': 'Intermediate',
        'sequence_order': 8,
        'est_hours': 5,
        'article': {
            'title': 'Binary Search & Search on the Answer',
            'reading_minutes': 9,
            'overview': (
                'Binary search cuts a monotonic search space in half each step (O(log N)). '
                'Beyond sorted arrays, it applies whenever a predicate changes monotonically from False to True.'
            ),
            'body_markdown': """## Avoiding Off-by-One Bugs

Use a clear loop invariant:
- **Exact match / standard**: `lo = 0, hi = n - 1`, `while lo <= hi:`
- **Lower bound (first index where `a[i] >= target`)**: `lo = 0, hi = n`, `while lo < hi:`, check `if a[mid] >= target: hi = mid else: lo = mid + 1`. Return `lo`.

> [!WARNING]
> In C++ and Java, write `int mid = lo + (hi - lo) / 2;` instead of `(lo + hi) / 2` to prevent signed integer overflow when `lo + hi > 2^31 - 1`.

## Binary Search on the Answer

Whenever you need the **minimum feasible capacity/speed/time** `X` such that `feasible(X)` is `False` for small values and `True` for all larger values (like Koko Eating Bananas):
1. Set `[lo, hi]` to the valid answer range `[1, max(piles)]`.
2. Test `feasible(mid)`. If `True`, record `ans = mid` and search left (`hi = mid - 1`) for an even smaller valid answer; otherwise search right (`lo = mid + 1`).
""",
            'complexity': [
                {'op': 'Sorted array search / lower bound', 'time': 'O(log N)', 'space': 'O(1)'},
                {'op': 'Search in rotated sorted array', 'time': 'O(log N)', 'space': 'O(1)'},
                {'op': 'Binary search on answer (check cost C)', 'time': 'O(C log Range)', 'space': 'O(1)'},
            ],
            'code_examples': {
                'Python': 'def lower_bound(a, target):\n    lo, hi = 0, len(a)\n    while lo < hi:\n        mid = lo + (hi - lo) // 2\n        if a[mid] >= target:\n            hi = mid\n        else:\n            lo = mid + 1\n    return lo\n',
                'C++': 'int lowerBound(const vector<int>& a, int target) {\n    int lo = 0, hi = a.size();\n    while (lo < hi) {\n        int mid = lo + (hi - lo) / 2;\n        if (a[mid] >= target) hi = mid;\n        else lo = mid + 1;\n    }\n    return lo;\n}\n',
                'Java': 'static int lowerBound(int[] a, int target) {\n    int lo = 0, hi = a.length;\n    while (lo < hi) {\n        int mid = lo + (hi - lo) / 2;\n        if (a[mid] >= target) hi = mid;\n        else lo = mid + 1;\n    }\n    return lo;\n}\n',
                'JavaScript': 'function lowerBound(a, target) {\n  let lo = 0, hi = a.length;\n  while (lo < hi) {\n    const mid = lo + ((hi - lo) >> 1);\n    if (a[mid] >= target) hi = mid;\n    else lo = mid + 1;\n  }\n  return lo;\n}\n',
            },
            'key_takeaways': [
                'Always check which half of a rotated sorted array is sorted before deciding where target lies.',
                'Binary search works on any monotonic boolean predicate, not just arrays.',
                'Verify loop termination by checking a 2-element interval [lo, lo + 1].',
            ],
        },
        'quiz': [
            ('Why is `lo + (hi - lo) / 2` safer than `(lo + hi) / 2` in C++ and Java?',
             ['It is faster to execute', 'It prevents signed integer overflow when lo + hi exceeds INT_MAX', 'It rounds up instead of down', 'It works on unsorted arrays'], 'b',
             'When lo and hi are both near 2e9, lo + hi overflows 32-bit int; subtracting first avoids overflow.'),
            ('When searching in a rotated sorted array (distinct elements), what is guaranteed at any mid index?',
             ['Both halves are sorted', 'At least one of [lo..mid] or [mid..hi] is sorted', 'mid is always the pivot', 'The target is always in the left half'], 'b',
             'A single rotation split can affect at most one side of mid, leaving the other side strictly sorted.'),
            ('Which condition allows Binary Search on the Answer?',
             ['Random feasibility', 'Monotonic feasibility (False...False, True...True)', 'Array elements must be positive', 'Time limit >= 5s'], 'b',
             'Monotonicity guarantees that testing mid cleanly eliminates half of the remaining answer range.'),
        ],
    },
    {
        'subject_slug': 'dsa',
        'slug': 'recursion-backtracking',
        'name': 'Recursion & Backtracking',
        'summary': 'Base cases, call-stack tracing, and the choose-explore-unchoose backtracking pattern.',
        'difficulty': 'Intermediate',
        'sequence_order': 9,
        'est_hours': 5,
        'article': {
            'title': 'Recursion & Backtracking',
            'reading_minutes': 9,
            'overview': (
                'Recursion breaks a problem into smaller self-similar subproblems. '
                'Backtracking systematically explores a decision tree by making a choice, recursing, and undoing that choice.'
            ),
            'body_markdown': """## Anatomy of Recursion

Every valid recursive function has:
1. **Base case**: smallest input answered directly without recursing.
2. **Recursive step**: reduces the problem strictly toward the base case.

## The Choose -> Explore -> Unchoose Template

Used for subsets, permutations, combinations, and constraint puzzles:
```python
def backtrack(start, path):
    ans.append(path.copy())     # record current state (or at base case)
    for i in range(start, len(nums)):
        path.append(nums[i])    # 1. Choose
        backtrack(i + 1, path)  # 2. Explore
        path.pop()              # 3. Unchoose (backtrack!)
```

> [!IMPORTANT]
> Always copy `path` (`path.copy()` / `list(path)`) when recording an answer. Appending `path` directly stores a reference that `path.pop()` will later mutate to `[]`!
""",
            'complexity': [
                {'op': 'Linear recursion (factorial)', 'time': 'O(N)', 'space': 'O(N) stack'},
                {'op': 'Generate all subsets', 'time': 'O(N * 2^N)', 'space': 'O(N) stack'},
                {'op': 'Generate all permutations', 'time': 'O(N * N!)', 'space': 'O(N) stack'},
            ],
            'code_examples': {
                'Python': 'def subsets(nums):\n    res, path = [], []\n    def dfs(i):\n        if i == len(nums):\n            res.append(path.copy())\n            return\n        dfs(i + 1)\n        path.append(nums[i])\n        dfs(i + 1)\n        path.pop()\n    dfs(0)\n    return res\n',
                'C++': 'void dfs(int i, vector<int>& nums, vector<int>& path, vector<vector<int>>& res) {\n    if (i == (int)nums.size()) { res.push_back(path); return; }\n    dfs(i + 1, nums, path, res);\n    path.push_back(nums[i]);\n    dfs(i + 1, nums, path, res);\n    path.pop_back();\n}\n',
                'Java': 'static void dfs(int i, int[] nums, List<Integer> path, List<List<Integer>> res) {\n    if (i == nums.length) { res.add(new ArrayList<>(path)); return; }\n    dfs(i + 1, nums, path, res);\n    path.add(nums[i]);\n    dfs(i + 1, nums, path, res);\n    path.remove(path.size() - 1);\n}\n',
                'JavaScript': 'function subsets(nums) {\n  const res = [], path = [];\n  function dfs(i) {\n    if (i === nums.length) { res.push([...path]); return; }\n    dfs(i + 1);\n    path.push(nums[i]);\n    dfs(i + 1);\n    path.pop();\n  }\n  dfs(0);\n  return res;\n}\n',
            },
            'key_takeaways': [
                'Draw the recursion tree for N = 3 by hand before coding.',
                'Never mutate a shared path without undoing the change on return.',
                'Prune invalid branches early in backtracking to drastically cut runtime.',
            ],
        },
        'quiz': [
            ('What happens if a recursive function lacks a reachable base case?',
             ['It returns 0 automatically', 'It causes infinite recursion / StackOverflowError', 'It runs in O(1) space', 'The compiler converts it to a loop'], 'b',
             'Each call pushes a stack frame until the call stack limit is exhausted.'),
            ('How many subsets does a set of N distinct elements have?',
             ['N^2', 'N!', '2^N', '2N'], 'c',
             'Each of the N elements can either be included or excluded, yielding 2^N subsets.'),
            ('In Generate Parentheses for N pairs, when is it valid to add a closing `)`?',
             ['Whenever open_count < N', 'Whenever close_count < open_count', 'Always', 'Only when open_count == N'], 'b',
             'A closing parenthesis can only match an already-opened unmatched parenthesis.'),
        ],
    },
    {
        'subject_slug': 'dsa',
        'slug': 'linked-lists',
        'name': 'Linked Lists',
        'summary': 'Pointer rewiring, dummy head pattern, fast & slow pointers, and cycle detection.',
        'difficulty': 'Intermediate',
        'sequence_order': 10,
        'est_hours': 5,
        'article': {
            'title': 'Linked Lists: Dummy Nodes & Fast/Slow Pointers',
            'reading_minutes': 8,
            'overview': (
                'Linked lists store nodes chained by pointers, enabling O(1) insertion/deletion given a node reference, '
                'at the cost of O(N) sequential indexing.'
            ),
            'body_markdown': """## Three Essential Linked List Patterns

### 1. Iterative Reversal (3 Pointers)
Track `prev = None`, `curr = head`:
```python
while curr:
    nxt = curr.next
    curr.next = prev
    prev = curr
    curr = nxt
return prev
```

### 2. Dummy Head Node
Whenever the head itself might change (merging lists, deleting the first node), create `dummy = Node(0, head)` and return `dummy.next`. This eliminates all head-edge-case `if` branches.

### 3. Floyd’s Fast & Slow Pointers
Advance `slow` by 1 step and `fast` by 2 steps:
- **Middle node**: when `fast` reaches the end, `slow` is at the middle.
- **Cycle detection**: if a cycle exists, `fast` eventually laps and meets `slow`.
- **Nth node from end**: advance `fast` `N` steps ahead of `slow`, then move both together until `fast` hits the end.
""",
            'complexity': [
                {'op': 'Reverse / Middle / Cycle detection', 'time': 'O(N)', 'space': 'O(1)'},
                {'op': 'Merge two sorted lists', 'time': 'O(N + M)', 'space': 'O(1)'},
                {'op': 'Access k-th node by index', 'time': 'O(k)', 'space': 'O(1)'},
            ],
            'code_examples': {
                'Python': 'def reverse_list(head):\n    prev, curr = None, head\n    while curr:\n        nxt = curr.next\n        curr.next = prev\n        prev = curr\n        curr = nxt\n    return prev\n',
                'C++': 'ListNode* reverseList(ListNode* head) {\n    ListNode *prev = nullptr, *curr = head;\n    while (curr) {\n        ListNode* nxt = curr->next;\n        curr->next = prev;\n        prev = curr;\n        curr = nxt;\n    }\n    return prev;\n}\n',
                'Java': 'static ListNode reverseList(ListNode head) {\n    ListNode prev = null, curr = head;\n    while (curr != null) {\n        ListNode nxt = curr.next;\n        curr.next = prev;\n        prev = curr;\n        curr = nxt;\n    }\n    return prev;\n}\n',
                'JavaScript': 'function reverseList(head) {\n  let prev = null, curr = head;\n  while (curr) {\n    const nxt = curr.next;\n    curr.next = prev;\n    prev = curr;\n    curr = nxt;\n  }\n  return prev;\n}\n',
            },
            'key_takeaways': [
                'Save `curr.next` before overwriting it during pointer reversal.',
                'Use a dummy node whenever the head node can be removed or replaced.',
                'Fast/slow pointers solve middle, cycle, and kth-from-end problems in O(1) space.',
            ],
        },
        'quiz': [
            ('What is the space complexity of Floyd’s cycle detection algorithm?',
             ['O(N)', 'O(log N)', 'O(1)', 'O(N^2)'], 'c',
             'Floyd’s algorithm only uses two pointer variables, slow and fast.'),
            ('Why do we place a dummy node before the head when merging or deleting nodes?',
             ['To double the list size', 'To treat head modifications uniformly without special-case branches', 'To make indexing O(1)', 'To detect cycles automatically'], 'b',
             'With a dummy node, even the original head has a predecessor node.'),
            ('How do you find the K-th node from the end of a singly linked list in one pass?',
             ['Reverse the list twice', 'Advance a lead pointer K steps first, then move both pointers together', 'Use binary search', 'Count length first then do a second pass'], 'b',
             'Maintaining a fixed gap of K nodes ensures the trailing pointer stops at the K-th node from the end.'),
        ],
    },
    {
        'subject_slug': 'dsa',
        'slug': 'trees-bst',
        'name': 'Trees & Binary Search Trees',
        'summary': 'DFS traversals, BFS level order, tree height/diameter, and BST validation.',
        'difficulty': 'Intermediate',
        'sequence_order': 11,
        'est_hours': 6,
        'article': {
            'title': 'Binary Trees & Binary Search Trees (BST)',
            'reading_minutes': 10,
            'overview': (
                'Trees model hierarchical data. Most binary tree problems decompose cleanly into solving left and right subtrees '
                'via DFS, or visiting layer-by-layer via BFS.'
            ),
            'body_markdown': """## DFS vs BFS Traversals

- **DFS (Pre-order, In-order, Post-order)**: uses recursion or an explicit stack (`O(H)` space where `H` is tree height).
  - **In-order traversal (`left -> root -> right`) of a valid BST always produces strictly ascending values!**
- **BFS (Level-order)**: uses a queue (`O(W)` space where `W` is max tree width). Track `level_size = len(queue)` at the start of each level.

## Validating a Binary Search Tree

> [!WARNING]
> Checking only `left.val < node.val < right.val` is **wrong**! Every node in the entire left subtree must be `< node.val`, and every node in the right subtree must be `> node.val`.

Pass valid `(low, high)` bounds down the recursion:
- Going left narrows upper bound: `validate(node.left, low, node.val)`
- Going right narrows lower bound: `validate(node.right, node.val, high)`

## Level-Order Serialization

Many judges encode a binary tree as a level-order list using `null` (or `-1` / `None`) for absent children, e.g. `4 2 7 1 3 6 9`.
""",
            'complexity': [
                {'op': 'DFS / BFS traversal', 'time': 'O(N)', 'space': 'O(H) / O(W)'},
                {'op': 'Search / Insert in balanced BST', 'time': 'O(log N)', 'space': 'O(log N)'},
                {'op': 'Validate BST / Diameter', 'time': 'O(N)', 'space': 'O(H)'},
            ],
            'code_examples': {
                'Python': 'def is_valid_bst(node, lo=float("-inf"), hi=float("inf")):\n    if not node:\n        return True\n    if not (lo < node.val < hi):\n        return False\n    return is_valid_bst(node.left, lo, node.val) and is_valid_bst(node.right, node.val, hi)\n',
                'C++': 'bool isValidBST(TreeNode* node, long long lo, long long hi) {\n    if (!node) return true;\n    if (node->val <= lo || node->val >= hi) return false;\n    return isValidBST(node->left, lo, node->val) && isValidBST(node->right, node->val, hi);\n}\n',
                'Java': 'static boolean isValidBST(TreeNode node, long lo, long hi) {\n    if (node == null) return true;\n    if (node.val <= lo || node.val >= hi) return false;\n    return isValidBST(node.left, lo, node.val) && isValidBST(node.right, node.val, hi);\n}\n',
                'JavaScript': 'function isValidBST(node, lo = -Infinity, hi = Infinity) {\n  if (!node) return true;\n  if (node.val <= lo || node.val >= hi) return false;\n  return isValidBST(node.left, lo, node.val) && isValidBST(node.right, node.val, hi);\n}\n',
            },
            'key_takeaways': [
                'Think of tree recursion as asking: "What does each subtree return to its parent?"',
                'Use (lo, hi) bounds for BST validation and LCA shortcutting.',
                'Use a queue with level-size snapshots for level-order BFS problems.',
            ],
        },
        'quiz': [
            ('Which traversal visits nodes of a Binary Search Tree in sorted ascending order?',
             ['Pre-order', 'In-order', 'Post-order', 'Level-order'], 'b',
             'In-order visits left subtree (smaller), root, then right subtree (larger).'),
            ('Why is checking only `node.left.val < node.val < node.right.val` insufficient to validate a BST?',
             ['It ignores leaf nodes', 'A grandchild in the left subtree could still exceed an ancestor’s value', 'It runs in O(N^2)', 'It fails on balanced trees'], 'b',
             'Every descendant in the left subtree must be strictly smaller than the ancestor, requiring (lo, hi) bounds.'),
            ('What is the worst-case height of an unbalanced BST with N nodes?',
             ['O(1)', 'O(log N)', 'O(N)', 'O(N log N)'], 'c',
             'Inserting sorted keys into a naive BST forms a skewed chain of height N.'),
        ],
    },
    {
        'subject_slug': 'dsa',
        'slug': 'graphs-bfs-dfs',
        'name': 'Graphs (BFS, DFS & Topological Sort)',
        'summary': 'Adjacency lists, grid traversal, shortest unweighted paths, Kahn’s topological sort, and Dijkstra.',
        'difficulty': 'Intermediate',
        'sequence_order': 12,
        'est_hours': 6,
        'article': {
            'title': 'Graphs: Traversal, Topological Sort & Shortest Paths',
            'reading_minutes': 10,
            'overview': (
                'Graphs model arbitrary networks of vertices and edges. Mastering adjacency lists, BFS/DFS visited tracking, '
                'topological sorting, and Dijkstra’s algorithm unlocks most graph interview problems.'
            ),
            'body_markdown': """## Choosing Your Graph Algorithm

| Problem Goal | Best Algorithm | Time Complexity |
|---|---|---|
| Connected components / Flood fill | DFS or BFS | O(V + E) |
| Shortest path (unweighted edges) | BFS | O(V + E) |
| Prerequisite ordering / DAG cycle check | Kahn’s BFS (in-degrees) | O(V + E) |
| Shortest path (non-negative weights) | Dijkstra + Min-Heap | O((V + E) log V) |

## Always Mark Visited Early in BFS

> [!IMPORTANT]
> In BFS, mark a neighbor `visited` **at the moment you push it onto the queue**, not when you pop it! Marking on pop causes the same node to be queued multiple times, causing Memory/Time Limit Exceeded.

## Kahn’s Topological Sort

1. Compute `indegree[v]` for every vertex.
2. Push all vertices with `indegree == 0` into a queue.
3. Pop `u`, append to order, decrement `indegree[v]` for neighbors `v`, and push `v` when `indegree[v] == 0`.
4. If `len(order) < V`, the directed graph contains a **cycle**!
""",
            'complexity': [
                {'op': 'BFS / DFS on adjacency list', 'time': 'O(V + E)', 'space': 'O(V + E)'},
                {'op': 'Kahn’s Topological Sort', 'time': 'O(V + E)', 'space': 'O(V + E)'},
                {'op': 'Dijkstra (binary heap)', 'time': 'O((V + E) log V)', 'space': 'O(V + E)'},
            ],
            'code_examples': {
                'Python': 'from collections import deque\n\ndef bfs_dist(n, adj, src):\n    dist = [-1] * n\n    dist[src] = 0\n    q = deque([src])\n    while q:\n        u = q.popleft()\n        for v in adj[u]:\n            if dist[v] == -1:\n                dist[v] = dist[u] + 1\n                q.append(v)\n    return dist\n',
                'C++': 'vector<int> bfsDist(int n, const vector<vector<int>>& adj, int src) {\n    vector<int> dist(n, -1);\n    queue<int> q;\n    dist[src] = 0; q.push(src);\n    while (!q.empty()) {\n        int u = q.front(); q.pop();\n        for (int v : adj[u]) if (dist[v] == -1) {\n            dist[v] = dist[u] + 1; q.push(v);\n        }\n    }\n    return dist;\n}\n',
                'Java': 'static int[] bfsDist(int n, List<List<Integer>> adj, int src) {\n    int[] dist = new int[n];\n    Arrays.fill(dist, -1);\n    Queue<Integer> q = new ArrayDeque<>();\n    dist[src] = 0; q.add(src);\n    while (!q.isEmpty()) {\n        int u = q.poll();\n        for (int v : adj.get(u)) if (dist[v] == -1) {\n            dist[v] = dist[u] + 1; q.add(v);\n        }\n    }\n    return dist;\n}\n',
                'JavaScript': 'function bfsDist(n, adj, src) {\n  const dist = Array(n).fill(-1), q = [src];\n  dist[src] = 0;\n  for (let head = 0; head < q.length; head++) {\n    const u = q[head];\n    for (const v of adj[u]) if (dist[v] === -1) {\n      dist[v] = dist[u] + 1; q.push(v);\n    }\n  }\n  return dist;\n}\n',
            },
            'key_takeaways': [
                'Prefer adjacency lists over adjacency matrices for sparse graphs.',
                'Mark nodes visited when enqueueing in BFS to prevent duplicate queue entries.',
                'Use Dijkstra only when edge weights are non-negative.',
            ],
        },
        'quiz': [
            ('Which algorithm finds the shortest path in an unweighted graph in O(V + E) time?',
             ['DFS', 'BFS', 'Kruskal’s algorithm', 'Topological sort'], 'b',
             'BFS explores vertices in non-decreasing order of edge count from the source.'),
            ('In Kahn’s topological sort, how do we detect that a directed graph has a cycle?',
             ['Queue becomes full', 'Fewer than V vertices are output when the queue empties', 'An edge weight is negative', 'Every vertex has indegree 0'], 'b',
             'Nodes inside or downstream of a cycle never reach indegree 0, leaving fewer than V processed nodes.'),
            ('When does Dijkstra’s greedy shortest-path algorithm fail to guarantee correctness?',
             ['Sparse graphs', 'Disconnected graphs', 'Graphs with negative edge weights', 'Directed graphs'], 'c',
             'Negative edges can lower the distance to a vertex after it has already been finalized.'),
        ],
    },
    {
        'subject_slug': 'dsa',
        'slug': 'dynamic-programming',
        'name': 'Dynamic Programming',
        'summary': 'Overlapping subproblems, state definitions, memoization vs tabulation, and 1D/2D DP.',
        'difficulty': 'Advanced',
        'sequence_order': 13,
        'est_hours': 7,
        'article': {
            'title': 'Dynamic Programming: States, Transitions & Tabulation',
            'reading_minutes': 11,
            'overview': (
                'Dynamic Programming (DP) solves optimization and counting problems by caching results of overlapping subproblems '
                'and building larger answers from optimal sub-answers.'
            ),
            'body_markdown': """## The 4-Step DP Framework

1. **Define the state**: What does `dp[i]` (or `dp[i][w]`) mean in plain English?
2. **Write the recurrence**: How does `dp[i]` depend on smaller states?
   - *House Robber*: `dp[i] = max(dp[i - 1], dp[i - 2] + nums[i])`
   - *Coin Change*: `dp[a] = min(dp[a], 1 + dp[a - coin])`
3. **Set base cases**: `dp[0] = 0`, etc.
4. **Pick iteration order (and compress space if possible)**: Notice House Robber only needs the last two values (`O(1)` space)!

## 0/1 Knapsack Iteration Order

> [!CAUTION]
> When compressing 0/1 Knapsack from 2D `dp[i][w]` to 1D `dp[w]`, you **must** iterate capacity `w` **downward** (`W` down to `wt`). Iterating upward reuses the same item multiple times (Unbounded Knapsack)!
""",
            'complexity': [
                {'op': 'House Robber / Climbing Stairs', 'time': 'O(N)', 'space': 'O(1)'},
                {'op': 'Coin Change (amount A, C coins)', 'time': 'O(A * C)', 'space': 'O(A)'},
                {'op': '0/1 Knapsack / LCS', 'time': 'O(N * W) / O(N * M)', 'space': 'O(W) / O(M)'},
            ],
            'code_examples': {
                'Python': 'def coin_change(coins, amount):\n    INF = amount + 1\n    dp = [INF] * (amount + 1)\n    dp[0] = 0\n    for a in range(1, amount + 1):\n        for c in coins:\n            if c <= a:\n                dp[a] = min(dp[a], dp[a - c] + 1)\n    return -1 if dp[amount] > amount else dp[amount]\n',
                'C++': 'int coinChange(const vector<int>& coins, int amount) {\n    int INF = amount + 1;\n    vector<int> dp(amount + 1, INF);\n    dp[0] = 0;\n    for (int a = 1; a <= amount; ++a)\n        for (int c : coins)\n            if (c <= a) dp[a] = min(dp[a], dp[a - c] + 1);\n    return dp[amount] > amount ? -1 : dp[amount];\n}\n',
                'Java': 'static int coinChange(int[] coins, int amount) {\n    int INF = amount + 1;\n    int[] dp = new int[amount + 1];\n    Arrays.fill(dp, INF);\n    dp[0] = 0;\n    for (int a = 1; a <= amount; a++)\n        for (int c : coins)\n            if (c <= a) dp[a] = Math.min(dp[a], dp[a - c] + 1);\n    return dp[amount] > amount ? -1 : dp[amount];\n}\n',
                'JavaScript': 'function coinChange(coins, amount) {\n  const INF = amount + 1, dp = Array(amount + 1).fill(INF);\n  dp[0] = 0;\n  for (let a = 1; a <= amount; a++)\n    for (const c of coins)\n      if (c <= a) dp[a] = Math.min(dp[a], dp[a - c] + 1);\n  return dp[amount] > amount ? -1 : dp[amount];\n}\n',
            },
            'key_takeaways': [
                'Write a clear English sentence defining dp[state] before writing any loop.',
                'Top-down memoization mirrors recursion; bottom-up tabulation eliminates recursion overhead.',
                'In 1D 0/1 Knapsack, loop capacity backwards so each item is used at most once.',
            ],
        },
        'quiz': [
            ('What are the two defining properties of problems solvable by Dynamic Programming?',
             ['Greedy choice and randomness', 'Overlapping subproblems and optimal substructure', 'Sorted input and hashing', 'Divide and conquer only'], 'b',
             'DP caches repeated subproblems whose optimal solutions combine into the global optimum.'),
            ('In 1D space-optimized 0/1 Knapsack, why do we iterate capacity w from W down to weight[i]?',
             ['To sort weights', 'So dp[w - weight[i]] still reflects the previous row (at most one copy of item i)', 'To allow unlimited copies of each item', 'To avoid array bounds checks'], 'b',
             'Iterating downward reads dp[w - wt] before item i updates it, enforcing the 0/1 constraint.'),
            ('What is the optimal space complexity of House Robber?',
             ['O(N^2)', 'O(N)', 'O(1)', 'O(log N)'], 'c',
             'Each step only depends on dp[i - 1] and dp[i - 2], which fit in two variables.'),
        ],
    },
]
