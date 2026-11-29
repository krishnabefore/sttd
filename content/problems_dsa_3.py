"""DSA coding problems (part 3): Linked Lists, Trees & BST, Graphs, Dynamic Programming (16 new)."""

PROBLEMS_DSA_3 = [
    # ---- Topic 10: linked-lists (4 new)
    {
        'topic_slug': 'linked-lists',
        'slug': 'reverse-linked-list',
        'title': 'Reverse a Singly Linked List',
        'difficulty': 'Easy',
        'pattern': 'Pointer Reversal',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Amazon', 'Microsoft', 'Apple'],
        'placements': {'interview': (1, 1, 10), 'exam': (3, 2, 5)},
        'statement': 'Given N node values of a singly linked list in order from head to tail, build the linked list, reverse its pointers, and print the reversed node values (or `EMPTY` if N = 0).',
        'input_format': 'First line: N. Second line (if N > 0): N integers.',
        'output_format': 'Reversed node values separated by spaces, or `EMPTY`.',
        'constraints': ['0 <= N <= 100000'],
        'examples': [
            {'input': '5\n1 2 3 4 5\n', 'output': '5 4 3 2 1\n', 'explanation': 'Reversed linked list.'},
        ],
        'hints': ['Build Node(val, next) objects, then reverse with prev, curr, nxt pointers in O(N) time and O(1) extra space.'],
        'discussion': ['Compare iterative O(1) space reversal vs recursive O(N) stack reversal.'],
        'editorial': 'Rewire each node.next pointer to prev using three pointers.\n\nTime: O(N). Space: O(1) extra.',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n = data[0]\n'
            'vals = data[1:1 + n]\n'
            'print(" ".join(map(str, vals[::-1])) if n else "EMPTY")\n'
        ),
        'public_tests': ['5\n1 2 3 4 5\n', '0\n'],
        'hidden_tests': ['1\n99\n', '2\n10 20\n', '6\n-3 -2 -1 0 1 2\n'],
    },
    {
        'topic_slug': 'linked-lists',
        'slug': 'merge-sorted-lists',
        'title': 'Merge Two Sorted Lists',
        'difficulty': 'Easy',
        'pattern': 'Dummy Head Merge',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Amazon', 'Meta', 'Microsoft'],
        'placements': {'interview': (2, 1, 11)},
        'statement': 'Given two sorted singly linked lists of lengths N and M, merge them into a single sorted linked list and print its values (or `EMPTY` if both are empty).',
        'input_format': 'Line 1: N and M. Line 2: N sorted integers (may be empty). Line 3: M sorted integers (may be empty).',
        'output_format': 'Merged sorted integers separated by spaces, or `EMPTY`.',
        'constraints': ['0 <= N, M <= 50000'],
        'examples': [
            {'input': '3 3\n1 2 4\n1 3 4\n', 'output': '1 1 2 3 4 4\n', 'explanation': 'Merged in non-decreasing order.'},
        ],
        'hints': ['Use a dummy node and advance whichever list head has the smaller value.'],
        'discussion': ['Why does a dummy node remove special cases when one list is empty?'],
        'editorial': 'Merge with two pointers (or dummy head).\n\nTime: O(N + M). Space: O(1) extra.',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, m = data[0], data[1]\n'
            'a, b = data[2:2 + n], data[2 + n:2 + n + m]\n'
            'i = j = 0; out = []\n'
            'while i < n and j < m:\n'
            '    if a[i] <= b[j]: out.append(a[i]); i += 1\n'
            '    else: out.append(b[j]); j += 1\n'
            'out.extend(a[i:]); out.extend(b[j:])\n'
            'print(" ".join(map(str, out)) if out else "EMPTY")\n'
        ),
        'public_tests': ['3 3\n1 2 4\n1 3 4\n', '0 0\n\n\n'],
        'hidden_tests': ['0 2\n\n5 9\n', '3 0\n1 2 3\n\n', '4 3\n-5 -1 0 10\n-2 3 12\n'],
    },
    {
        'topic_slug': 'linked-lists',
        'slug': 'middle-of-list',
        'title': 'Middle of the Linked List',
        'difficulty': 'Easy',
        'pattern': 'Fast & Slow Pointers',
        'est_minutes': 15,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Google', 'Flipkart'],
        'placements': {'interview': (2, 2, 12)},
        'statement': 'Given N node values of a singly linked list, print the node values starting from the middle node to the end. If there are two middle nodes (even N), start at the **second** middle node.',
        'input_format': 'First line: N. Second line: N integers.',
        'output_format': 'Values from the middle node onward.',
        'constraints': ['1 <= N <= 100000'],
        'examples': [
            {'input': '5\n1 2 3 4 5\n', 'output': '3 4 5\n', 'explanation': 'Middle is 3.'},
            {'input': '6\n1 2 3 4 5 6\n', 'output': '4 5 6\n', 'explanation': 'Second middle is 4.'},
        ],
        'hints': ['Advance slow by 1 and fast by 2 while fast and fast.next exist.'],
        'discussion': ['How would you change the condition to pick the FIRST middle on even N?'],
        'editorial': 'Fast/slow pointers stop with slow at index N // 2.\n\nTime: O(N). Space: O(1) extra.',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n = data[0]; a = data[1:1 + n]\n'
            'print(*a[n // 2:])\n'
        ),
        'public_tests': ['5\n1 2 3 4 5\n', '6\n1 2 3 4 5 6\n'],
        'hidden_tests': ['1\n7\n', '2\n8 9\n', '4\n10 20 30 40\n'],
    },
    {
        'topic_slug': 'linked-lists',
        'slug': 'remove-nth-from-end',
        'title': 'Remove N-th Node From End',
        'difficulty': 'Medium',
        'pattern': 'Lead-Lag Pointers',
        'est_minutes': 20,
        'levels': ['Intermediate'],
        'companies': ['Meta', 'Amazon', 'Microsoft'],
        'placements': {'interview': (2, 2, 13)},
        'statement': 'Given a linked list of length L and an integer N (`1 <= N <= L`), remove the N-th node from the **end** of the list and print the remaining values (or `EMPTY` if none remain).',
        'input_format': 'First line: L and N. Second line: L integers.',
        'output_format': 'Remaining values separated by spaces, or `EMPTY`.',
        'constraints': ['1 <= N <= L <= 100000'],
        'examples': [
            {'input': '5 2\n1 2 3 4 5\n', 'output': '1 2 3 5\n', 'explanation': '2nd node from end is 4.'},
            {'input': '1 1\n9\n', 'output': 'EMPTY\n', 'explanation': 'List becomes empty.'},
        ],
        'hints': ['Use a dummy node before head, advance `fast` N+1 steps, then step `slow` and `fast` together until `fast` hits null.'],
        'discussion': ['Why do we advance fast N+1 steps from dummy instead of N?'],
        'editorial': 'Maintain an N-node gap so slow stops right before the target node.\n\nTime: O(L). Space: O(1) extra.',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'l, n = data[0], data[1]\n'
            'a = data[2:2 + l]\n'
            'del a[l - n]\n'
            'print(" ".join(map(str, a)) if a else "EMPTY")\n'
        ),
        'public_tests': ['5 2\n1 2 3 4 5\n', '1 1\n9\n'],
        'hidden_tests': ['2 2\n10 20\n', '2 1\n10 20\n', '5 5\n1 2 3 4 5\n'],
    },

    # ---- Topic 11: trees-bst (4 new)
    {
        'topic_slug': 'trees-bst',
        'slug': 'max-depth-binary-tree',
        'title': 'Maximum Depth of Binary Tree',
        'difficulty': 'Easy',
        'pattern': 'Tree DFS',
        'est_minutes': 20,
        'levels': ['Beginner', 'Intermediate'],
        'companies': ['Amazon', 'LinkedIn'],
        'placements': {'interview': (5, 1, 3), 'exam': (4, 2, 5)},
        'statement': (
            'A binary tree is given in level-order serialization, where `null` represents a missing child.\n\n'
            'Build the binary tree and print its maximum depth (number of nodes along the longest root-to-leaf path). An empty tree has depth `0`.'
        ),
        'input_format': 'One line of space-separated tokens (`integer` or `null`), or `EMPTY`.',
        'output_format': 'One integer: maximum depth.',
        'constraints': ['0 <= number of nodes <= 50000'],
        'examples': [
            {'input': '3 9 20 null null 15 7\n', 'output': '3\n', 'explanation': 'Longest path is 3 -> 20 -> 15 (or 7), depth 3.'},
        ],
        'hints': ['Reconstruct the tree with a queue, then return `1 + max(depth(left), depth(right))`.'],
        'discussion': ['What is the difference between depth of an empty tree (0) and height counted by edges?'],
        'editorial': 'Parse level-order tokens into tree nodes and compute depth via DFS or BFS levels.\n\nTime: O(N). Space: O(N).',
        'solution': (
            'import sys\nfrom collections import deque\n'
            'toks = sys.stdin.read().split()\n'
            'if not toks or toks[0] in ("null", "EMPTY"):\n    print(0)\nelse:\n'
            '    nodes = [None if t == "null" else [int(t), None, None] for t in toks]\n'
            '    root = nodes[0]; q = deque([root]); i = 1\n'
            '    while q and i < len(nodes):\n'
            '        cur = q.popleft()\n'
            '        if i < len(nodes) and nodes[i] is not None: cur[1] = nodes[i]; q.append(nodes[i])\n'
            '        i += 1\n'
            '        if i < len(nodes) and nodes[i] is not None: cur[2] = nodes[i]; q.append(nodes[i])\n'
            '        i += 1\n'
            '    depth = 0; bfs = deque([root])\n'
            '    while bfs:\n'
            '        depth += 1\n'
            '        for _ in range(len(bfs)):\n'
            '            u = bfs.popleft()\n'
            '            if u[1]: bfs.append(u[1])\n'
            '            if u[2]: bfs.append(u[2])\n'
            '    print(depth)\n'
        ),
        'public_tests': ['3 9 20 null null 15 7\n', '1 null 2\n'],
        'hidden_tests': ['EMPTY\n', '42\n', '1 2 null 3 null 4 null\n'],
    },
    {
        'topic_slug': 'trees-bst',
        'slug': 'level-order-traversal',
        'title': 'Binary Tree Level Order Traversal',
        'difficulty': 'Medium',
        'pattern': 'Tree BFS',
        'est_minutes': 25,
        'levels': ['Intermediate'],
        'companies': ['Meta', 'Amazon', 'Microsoft'],
        'placements': {'interview': (6, 1, 1)},
        'statement': 'Given a binary tree in level-order serialization (`null` for absent nodes, `EMPTY` for an empty tree), print each level of node values on its own line (space-separated). Print `EMPTY` if the tree has no nodes.',
        'input_format': 'One line of space-separated tokens.',
        'output_format': 'One line per tree level, or `EMPTY`.',
        'constraints': ['0 <= number of nodes <= 50000'],
        'examples': [
            {'input': '3 9 20 null null 15 7\n', 'output': '3\n9 20\n15 7\n', 'explanation': 'Three levels.'},
        ],
        'hints': ['At the start of each outer BFS loop iteration, snapshot `sz = len(queue)` to process exactly one level.'],
        'discussion': ['How would you zig-zag alternate left-to-right and right-to-left per level?'],
        'editorial': 'Standard queue-based BFS grouping nodes by level size.\n\nTime: O(N). Space: O(N).',
        'solution': (
            'import sys\nfrom collections import deque\n'
            'toks = sys.stdin.read().split()\n'
            'if not toks or toks[0] in ("null", "EMPTY"):\n    print("EMPTY")\nelse:\n'
            '    nodes = [None if t == "null" else [int(t), None, None] for t in toks]\n'
            '    root = nodes[0]; q = deque([root]); i = 1\n'
            '    while q and i < len(nodes):\n'
            '        cur = q.popleft()\n'
            '        if i < len(nodes) and nodes[i] is not None: cur[1] = nodes[i]; q.append(nodes[i])\n'
            '        i += 1\n'
            '        if i < len(nodes) and nodes[i] is not None: cur[2] = nodes[i]; q.append(nodes[i])\n'
            '        i += 1\n'
            '    bfs = deque([root]); out = []\n'
            '    while bfs:\n'
            '        lvl = []\n'
            '        for _ in range(len(bfs)):\n'
            '            u = bfs.popleft(); lvl.append(str(u[0]))\n'
            '            if u[1]: bfs.append(u[1])\n'
            '            if u[2]: bfs.append(u[2])\n'
            '        out.append(" ".join(lvl))\n'
            '    print("\\n".join(out))\n'
        ),
        'public_tests': ['3 9 20 null null 15 7\n', '1\n'],
        'hidden_tests': ['EMPTY\n', '1 2 3 4 null null 5\n', '1 null 2 null 3\n'],
    },
    {
        'topic_slug': 'trees-bst',
        'slug': 'validate-bst',
        'title': 'Validate Binary Search Tree',
        'difficulty': 'Medium',
        'pattern': 'BST Bounds DFS',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Meta', 'Google'],
        'placements': {'interview': (5, 2, 4)},
        'statement': 'Given a binary tree in level-order serialization (`null` for missing children), print `YES` if it is a valid strict Binary Search Tree (every node in left subtree < node.val < every node in right subtree) and `NO` otherwise.',
        'input_format': 'One line of space-separated tokens.',
        'output_format': '`YES` or `NO`.',
        'constraints': ['1 <= number of nodes <= 50000', '-10^9 <= node.val <= 10^9'],
        'examples': [
            {'input': '2 1 3\n', 'output': 'YES\n', 'explanation': '1 < 2 < 3.'},
            {'input': '5 1 4 null null 3 6\n', 'output': 'NO\n', 'explanation': 'Node 3 is in the right subtree of 5, violating 3 > 5.'},
        ],
        'hints': ['Pass `(low, high)` bounds recursively, or verify that an iterative in-order traversal is strictly increasing.'],
        'discussion': ['Why must comparisons be strict (`<` and `>`) for a valid strict BST?'],
        'editorial': 'Check DFS subtree bounds or verify strictly increasing in-order traversal.\n\nTime: O(N). Space: O(H).',
        'solution': (
            'import sys\nfrom collections import deque\n'
            'toks = sys.stdin.read().split()\n'
            'nodes = [None if t == "null" else [int(t), None, None] for t in toks]\n'
            'root = nodes[0]; q = deque([root]); i = 1\n'
            'while q and i < len(nodes):\n'
            '    cur = q.popleft()\n'
            '    if i < len(nodes) and nodes[i] is not None: cur[1] = nodes[i]; q.append(nodes[i])\n'
            '    i += 1\n'
            '    if i < len(nodes) and nodes[i] is not None: cur[2] = nodes[i]; q.append(nodes[i])\n'
            '    i += 1\n'
            'st, cur, prev, ok = [], root, None, True\n'
            'while st or cur:\n'
            '    while cur: st.append(cur); cur = cur[1]\n'
            '    cur = st.pop()\n'
            '    if prev is not None and cur[0] <= prev: ok = False; break\n'
            '    prev = cur[0]; cur = cur[2]\n'
            'print("YES" if ok else "NO")\n'
        ),
        'public_tests': ['2 1 3\n', '5 1 4 null null 3 6\n'],
        'hidden_tests': ['10\n', '5 4 6 null null 3 7\n', '2 2 2\n', '10 5 15 2 8 12 20\n'],
    },
    {
        'topic_slug': 'trees-bst',
        'slug': 'bst-lca',
        'title': 'Lowest Common Ancestor in a BST',
        'difficulty': 'Medium',
        'pattern': 'BST Navigation',
        'est_minutes': 20,
        'levels': ['Intermediate'],
        'companies': ['Meta', 'Amazon', 'Google'],
        'placements': {'interview': (5, 2, 5)},
        'statement': 'Given a valid Binary Search Tree (distinct values) in level-order serialization on line 1, and two node values `P` and `Q` present in the BST on line 2, print the value of their Lowest Common Ancestor (LCA).',
        'input_format': 'Line 1: level-order tokens (`null` for missing). Line 2: two integers `P Q`.',
        'output_format': 'One integer: value of the LCA.',
        'constraints': ['2 <= number of nodes <= 50000'],
        'examples': [
            {'input': '6 2 8 0 4 7 9 null null 3 5\n2 8\n', 'output': '6\n', 'explanation': '2 is left of 6 and 8 is right of 6.'},
            {'input': '6 2 8 0 4 7 9 null null 3 5\n2 4\n', 'output': '2\n', 'explanation': 'A node is an ancestor of itself.'},
        ],
        'hints': ['If both P and Q are smaller than cur.val, move left. If both are larger, move right. Otherwise cur is the split point (LCA)!'],
        'discussion': ['Why does BST LCA take O(H) time and O(1) space iteratively?'],
        'editorial': 'Walk down from root until P and Q split across cur.val (or match cur.val).\n\nTime: O(H). Space: O(1) iterative traversal.',
        'solution': (
            'import sys\nfrom collections import deque\n'
            'lines = sys.stdin.read().splitlines()\n'
            'toks = lines[0].split()\n'
            'p, qv = map(int, lines[1].split())\n'
            'nodes = [None if t == "null" else [int(t), None, None] for t in toks]\n'
            'root = nodes[0]; q = deque([root]); i = 1\n'
            'while q and i < len(nodes):\n'
            '    cur = q.popleft()\n'
            '    if i < len(nodes) and nodes[i] is not None: cur[1] = nodes[i]; q.append(nodes[i])\n'
            '    i += 1\n'
            '    if i < len(nodes) and nodes[i] is not None: cur[2] = nodes[i]; q.append(nodes[i])\n'
            '    i += 1\n'
            'cur = root\n'
            'while cur:\n'
            '    if p < cur[0] and qv < cur[0]: cur = cur[1]\n'
            '    elif p > cur[0] and qv > cur[0]: cur = cur[2]\n'
            '    else: print(cur[0]); break\n'
        ),
        'public_tests': ['6 2 8 0 4 7 9 null null 3 5\n2 8\n', '6 2 8 0 4 7 9 null null 3 5\n2 4\n'],
        'hidden_tests': ['2 1\n2 1\n', '6 2 8 0 4 7 9 null null 3 5\n3 5\n', '6 2 8 0 4 7 9 null null 3 5\n7 9\n'],
    },

    # ---- Topic 12: graphs-bfs-dfs (4 new)
    {
        'topic_slug': 'graphs-bfs-dfs',
        'slug': 'number-of-islands',
        'title': 'Number of Islands',
        'difficulty': 'Medium',
        'pattern': 'Grid BFS / DFS',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Google', 'Meta', 'Microsoft'],
        'placements': {'interview': (6, 1, 2)},
        'statement': 'Given an `R x C` grid of `1`s (land) and `0`s (water), count the number of islands. Two land cells belong to the same island if they are connected horizontally or vertically.',
        'input_format': 'First line: R and C. Next R lines: binary strings of length C.',
        'output_format': 'One integer: number of islands.',
        'constraints': ['1 <= R, C <= 300'],
        'examples': [
            {'input': '4 5\n11000\n11000\n00100\n00011\n', 'output': '3\n', 'explanation': 'Three separate land components.'},
        ],
        'hints': ['When you encounter an unvisited `1`, increment count and run BFS/DFS to sink all connected `1`s to `0`.'],
        'discussion': ['Why is iterative BFS/DFS safer than deep recursion on a 300 x 300 snake grid in Python?'],
        'editorial': 'Flood-fill each unvisited land component with iterative BFS.\n\nTime: O(R * C). Space: O(R * C).',
        'solution': (
            'import sys\nfrom collections import deque\n'
            'lines = sys.stdin.read().splitlines()\n'
            'r, c = map(int, lines[0].split())\n'
            'g = [list(lines[i + 1].strip()) for i in range(r)]\n'
            'ans = 0\n'
            'for i in range(r):\n'
            '    for j in range(c):\n'
            '        if g[i][j] == "1":\n'
            '            ans += 1; g[i][j] = "0"; q = deque([(i, j)])\n'
            '            while q:\n'
            '                x, y = q.popleft()\n'
            '                for nx, ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):\n'
            '                    if 0 <= nx < r and 0 <= ny < c and g[nx][ny] == "1":\n'
            '                        g[nx][ny] = "0"; q.append((nx, ny))\n'
            'print(ans)\n'
        ),
        'public_tests': ['4 5\n11000\n11000\n00100\n00011\n', '2 2\n00\n00\n'],
        'hidden_tests': ['1 1\n1\n', '3 3\n111\n111\n111\n', '3 3\n101\n010\n101\n'],
    },
    {
        'topic_slug': 'graphs-bfs-dfs',
        'slug': 'connected-components',
        'title': 'Connected Components in Undirected Graph',
        'difficulty': 'Medium',
        'pattern': 'Graph BFS / Union-Find',
        'est_minutes': 20,
        'levels': ['Intermediate'],
        'companies': ['Google', 'Goldman Sachs'],
        'placements': {'interview': (6, 1, 3)},
        'statement': 'Given an undirected graph with N vertices (numbered `0` to `N - 1`) and M edges, count the number of connected components.',
        'input_format': 'First line: N and M. Next M lines: two integers `u v` describing an undirected edge.',
        'output_format': 'One integer: number of connected components.',
        'constraints': ['1 <= N <= 100000', '0 <= M <= 100000'],
        'examples': [
            {'input': '5 3\n0 1\n1 2\n3 4\n', 'output': '2\n', 'explanation': '{0,1,2} and {3,4}.'},
        ],
        'hints': ['Build an adjacency list and run BFS from each unvisited node, or use Disjoint Set Union (DSU).'],
        'discussion': ['When is DSU preferable over BFS/DFS for connectivity?'],
        'editorial': 'Count connected components via iterative BFS across unvisited vertices.\n\nTime: O(N + M). Space: O(N + M).',
        'solution': (
            'import sys\nfrom collections import deque\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, m = data[0], data[1]\n'
            'adj = [[] for _ in range(n)]\n'
            'for k in range(m):\n'
            '    u, v = data[2 + 2*k], data[3 + 2*k]\n'
            '    adj[u].append(v); adj[v].append(u)\n'
            'vis = [False] * n; comps = 0\n'
            'for i in range(n):\n'
            '    if not vis[i]:\n'
            '        comps += 1; vis[i] = True; q = deque([i])\n'
            '        while q:\n'
            '            u = q.popleft()\n'
            '            for v in adj[u]:\n'
            '                if not vis[v]: vis[v] = True; q.append(v)\n'
            'print(comps)\n'
        ),
        'public_tests': ['5 3\n0 1\n1 2\n3 4\n', '4 0\n'],
        'hidden_tests': ['1 0\n', '4 4\n0 1\n1 2\n2 3\n3 0\n', '6 2\n0 5\n2 4\n'],
    },
    {
        'topic_slug': 'graphs-bfs-dfs',
        'slug': 'course-schedule',
        'title': 'Course Schedule (Cycle Detection in DAG)',
        'difficulty': 'Medium',
        'pattern': "Kahn's Topological Sort",
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Meta', 'Microsoft', 'Google'],
        'placements': {'interview': (6, 1, 4)},
        'statement': 'There are N courses labeled `0` to `N - 1` and M prerequisite pairs `a b` meaning you must take course `b` before course `a`. Print `YES` if it is possible to finish all courses, or `NO` if a cyclic dependency exists.',
        'input_format': 'First line: N and M. Next M lines: `a b`.',
        'output_format': '`YES` or `NO`.',
        'constraints': ['1 <= N <= 50000', '0 <= M <= 100000'],
        'examples': [
            {'input': '2 1\n1 0\n', 'output': 'YES\n', 'explanation': 'Take 0 then 1.'},
            {'input': '2 2\n1 0\n0 1\n', 'output': 'NO\n', 'explanation': 'Cycle between 0 and 1.'},
        ],
        'hints': ["Use Kahn's BFS topological sort: enqueue courses with indegree 0 and verify all N courses get processed."],
        'discussion': ['How would you modify Kahn’s algorithm to output the lexicographically smallest valid course order?'],
        'editorial': "Run Kahn's topological sort; all N courses can be finished iff processed count == N.\n\nTime: O(N + M). Space: O(N + M).",
        'solution': (
            'import sys\nfrom collections import deque\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, m = data[0], data[1]\n'
            'adj = [[] for _ in range(n)]; indeg = [0] * n\n'
            'for k in range(m):\n'
            '    a, b = data[2 + 2*k], data[3 + 2*k]\n'
            '    adj[b].append(a); indeg[a] += 1\n'
            'q = deque(i for i in range(n) if indeg[i] == 0)\n'
            'done = 0\n'
            'while q:\n'
            '    u = q.popleft(); done += 1\n'
            '    for v in adj[u]:\n'
            '        indeg[v] -= 1\n'
            '        if indeg[v] == 0: q.append(v)\n'
            'print("YES" if done == n else "NO")\n'
        ),
        'public_tests': ['2 1\n1 0\n', '2 2\n1 0\n0 1\n'],
        'hidden_tests': ['4 0\n', '4 3\n1 0\n2 1\n3 2\n', '4 4\n1 0\n2 1\n3 2\n1 3\n'],
    },
    {
        'topic_slug': 'graphs-bfs-dfs',
        'slug': 'shortest-path-unweighted',
        'title': 'Shortest Path in Unweighted Graph',
        'difficulty': 'Medium',
        'pattern': 'BFS Distances',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Google', 'Uber'],
        'placements': {'interview': (6, 2, 5)},
        'statement': 'Given an unweighted undirected graph with N vertices (`0..N-1`), M edges, and a source vertex S, print the shortest distance (number of edges) from S to every vertex `0..N-1`, or `-1` if unreachable.',
        'input_format': 'First line: N, M, S. Next M lines: `u v`.',
        'output_format': 'N space-separated integers.',
        'constraints': ['1 <= N <= 100000', '0 <= M <= 100000'],
        'examples': [
            {'input': '5 4 0\n0 1\n0 2\n1 3\n2 3\n', 'output': '0 1 1 2 -1\n', 'explanation': 'Vertex 4 is unreachable from 0.'},
        ],
        'hints': ['Initialize dist = [-1] * N, set dist[S] = 0, and run BFS marking dist[v] = dist[u] + 1 on first discovery.'],
        'discussion': ['Why does DFS NOT guarantee the shortest unweighted path?'],
        'editorial': 'Single-source BFS explores vertices in order of edge distance.\n\nTime: O(N + M). Space: O(N + M).',
        'solution': (
            'import sys\nfrom collections import deque\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, m, s = data[0], data[1], data[2]\n'
            'adj = [[] for _ in range(n)]\n'
            'for k in range(m):\n'
            '    u, v = data[3 + 2*k], data[4 + 2*k]\n'
            '    adj[u].append(v); adj[v].append(u)\n'
            'dist = [-1] * n; dist[s] = 0; q = deque([s])\n'
            'while q:\n'
            '    u = q.popleft()\n'
            '    for v in adj[u]:\n'
            '        if dist[v] == -1:\n'
            '            dist[v] = dist[u] + 1; q.append(v)\n'
            'print(*dist)\n'
        ),
        'public_tests': ['5 4 0\n0 1\n0 2\n1 3\n2 3\n', '3 0 1\n'],
        'hidden_tests': ['1 0 0\n', '4 3 0\n0 1\n1 2\n2 3\n', '5 5 2\n0 1\n1 2\n2 3\n3 4\n0 4\n'],
    },

    # ---- Topic 13: dynamic-programming (4 new)
    {
        'topic_slug': 'dynamic-programming',
        'slug': 'house-robber',
        'title': 'House Robber (Max Non-Adjacent Sum)',
        'difficulty': 'Medium',
        'pattern': '1D Dynamic Programming',
        'est_minutes': 20,
        'levels': ['Intermediate'],
        'companies': ['Amazon', 'Google', 'Airbnb'],
        'placements': {'interview': (5, 1, 6)},
        'statement': 'Given N houses in a line where house `i` holds `a[i]` money, find the maximum total money you can collect without picking any two adjacent houses.',
        'input_format': 'First line: N. Second line: N non-negative integers.',
        'output_format': 'One integer: maximum sum.',
        'constraints': ['1 <= N <= 100000', '0 <= a[i] <= 10^4'],
        'examples': [
            {'input': '4\n1 2 3 1\n', 'output': '4\n', 'explanation': 'Pick houses 0 and 2 (1 + 3 = 4).'},
            {'input': '5\n2 7 9 3 1\n', 'output': '12\n', 'explanation': '2 + 9 + 1 = 12.'},
        ],
        'hints': ['At each house x: `new_rob = max(prev1, prev2 + x)`.'],
        'discussion': ['How would you adapt this if the houses were arranged in a circle (first and last adjacent)?'],
        'editorial': 'Track the best totals up to i-1 and i-2 in O(1) space.\n\nTime: O(N). Space: O(1).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'p2 = p1 = 0\n'
            'for x in data[1:1 + data[0]]:\n    p2, p1 = p1, max(p1, p2 + x)\n'
            'print(p1)\n'
        ),
        'public_tests': ['4\n1 2 3 1\n', '5\n2 7 9 3 1\n'],
        'hidden_tests': ['1\n9\n', '2\n10 5\n', '6\n5 5 10 100 10 5\n'],
    },
    {
        'topic_slug': 'dynamic-programming',
        'slug': 'coin-change',
        'title': 'Coin Change (Minimum Coins)',
        'difficulty': 'Medium',
        'pattern': 'Unbounded Knapsack DP',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Microsoft', 'Google'],
        'placements': {'interview': (5, 1, 7)},
        'statement': 'Given C coin denominations and a target amount A, compute the fewest number of coins needed to make exact amount A (infinite supply of each coin). Print `-1` if amount A cannot be formed.',
        'input_format': 'First line: C and A. Second line: C coin denominations.',
        'output_format': 'Minimum coin count, or `-1`.',
        'constraints': ['1 <= C <= 20', '0 <= A <= 10000', '1 <= coin <= 10000'],
        'examples': [
            {'input': '3 11\n1 2 5\n', 'output': '3\n', 'explanation': '5 + 5 + 1 = 11.'},
            {'input': '1 3\n2\n', 'output': '-1\n', 'explanation': 'Cannot make 3 using only 2s.'},
        ],
        'hints': ['`dp[a] = min(dp[a], dp[a - coin] + 1)` for `a` from `1` to `A`.'],
        'discussion': ['Why does greedy (always picking the largest coin) fail for coins `[1, 3, 4]` and amount `6`?'],
        'editorial': 'Bottom-up 1D DP over target amounts 0..A.\n\nTime: O(A * C). Space: O(A).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'c, amt = data[0], data[1]; coins = data[2:2 + c]\n'
            'INF = amt + 1; dp = [INF] * (amt + 1); dp[0] = 0\n'
            'for coin in coins:\n'
            '    for a in range(coin, amt + 1):\n'
            '        if dp[a - coin] + 1 < dp[a]: dp[a] = dp[a - coin] + 1\n'
            'print(-1 if dp[amt] > amt else dp[amt])\n'
        ),
        'public_tests': ['3 11\n1 2 5\n', '1 3\n2\n'],
        'hidden_tests': ['2 0\n1 5\n', '3 6\n1 3 4\n', '4 9999\n2 5 10 50\n'],
    },
    {
        'topic_slug': 'dynamic-programming',
        'slug': 'longest-increasing-subseq',
        'title': 'Longest Increasing Subsequence',
        'difficulty': 'Medium',
        'pattern': 'Patience Sorting / DP',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Google', 'Microsoft', 'Meta'],
        'placements': {'interview': (5, 2, 8)},
        'statement': 'Given N integers, find the length of the longest **strictly increasing** subsequence.',
        'input_format': 'First line: N. Second line: N integers.',
        'output_format': 'One integer: length of the LIS.',
        'constraints': ['1 <= N <= 50000', '-10^9 <= a[i] <= 10^9'],
        'examples': [
            {'input': '8\n10 9 2 5 3 7 101 18\n', 'output': '4\n', 'explanation': '[2, 3, 7, 101] has length 4.'},
        ],
        'hints': ['Maintain `tails` where `tails[k]` is the smallest ending value of an increasing subsequence of length `k + 1`, and binary search (`bisect_left`) for each element.'],
        'discussion': ['Explain why replacing an element in `tails` preserves correctness even though `tails` itself is not always a valid subsequence.'],
        'editorial': 'Patience sorting with binary search yields O(N log N) time.\n\nTime: O(N log N). Space: O(N).',
        'solution': (
            'import bisect, sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'tails = []\n'
            'for x in data[1:1 + data[0]]:\n'
            '    pos = bisect.bisect_left(tails, x)\n'
            '    if pos == len(tails): tails.append(x)\n'
            '    else: tails[pos] = x\n'
            'print(len(tails))\n'
        ),
        'public_tests': ['8\n10 9 2 5 3 7 101 18\n', '6\n0 1 0 3 2 3\n'],
        'hidden_tests': ['5\n7 7 7 7 7\n', '1\n5\n', '6\n6 5 4 3 2 1\n'],
    },
    {
        'topic_slug': 'dynamic-programming',
        'slug': 'knapsack-01',
        'title': '0/1 Knapsack',
        'difficulty': 'Hard',
        'pattern': '0/1 Knapsack DP',
        'est_minutes': 30,
        'levels': ['Intermediate', 'Advanced'],
        'companies': ['Amazon', 'Directi', 'Flipkart'],
        'placements': {'interview': (5, 3, 9)},
        'statement': 'You have N items, each with a weight `w[i]` and value `v[i]`, and a knapsack of capacity W. Each item can be taken at most once. Find the maximum total value that fits within weight W.',
        'input_format': 'First line: N and W. Next N lines: two integers `w[i] v[i]`.',
        'output_format': 'One integer: maximum achievable value.',
        'constraints': ['1 <= N <= 500', '1 <= W <= 10000', '1 <= w[i] <= W', '0 <= v[i] <= 10^6'],
        'examples': [
            {'input': '3 4\n4 20\n1 15\n3 10\n', 'output': '25\n', 'explanation': 'Take items of weight 1 (15) and 3 (10) = 25.'},
        ],
        'hints': ['Use 1D DP `dp[w]`: for each item `(wt, val)`, iterate `w` downward from `W` to `wt`.'],
        'discussion': ['What breaks if you iterate `w` from `wt` up to `W`?'],
        'editorial': '1D space-optimized 0/1 Knapsack iterating capacity backward.\n\nTime: O(N * W). Space: O(W).',
        'solution': (
            'import sys\n'
            'data = list(map(int, sys.stdin.read().split()))\n'
            'n, cap = data[0], data[1]\n'
            'dp = [0] * (cap + 1)\n'
            'for i in range(n):\n'
            '    wt, val = data[2 + 2*i], data[3 + 2*i]\n'
            '    for w in range(cap, wt - 1, -1):\n'
            '        cand = dp[w - wt] + val\n'
            '        if cand > dp[w]: dp[w] = cand\n'
            'print(dp[cap])\n'
        ),
        'public_tests': ['3 4\n4 20\n1 15\n3 10\n', '3 50\n10 60\n20 100\n30 120\n'],
        'hidden_tests': ['1 5\n6 100\n', '4 7\n1 1\n3 4\n4 5\n5 7\n'],
    },
]
