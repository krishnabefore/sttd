'''Article: Graphs, BFS and DFS.'''

ARTICLE = {
    'slug': 'graphs',
    'title': 'Graphs: BFS and DFS',
    'unit': 'Graphs',
    'summary': 'Model roads, friendships and grids as a graph, store it as an adjacency list, then use BFS for shortest paths and DFS to count connected pieces.',
    'level': 'Intermediate',
    'minutes': 20,
    'blocks': [
        {'type': 'h2', 'text': 'What is a graph?'},
        {'type': 'p', 'text': 'A **graph** is a set of **vertices** (also called nodes) joined by **edges**. Cities and roads, people and friendships, web pages and links, rooms and doors: all of them are graphs. As soon as a problem says "connected", "reachable", "path" or "network", think graph.'},
        {'type': 'list', 'items': [
            '**Undirected**: an edge works both ways, like a friendship.',
            '**Directed**: an edge has a direction, like a one-way street or "course A must come before course B".',
            '**Weighted**: each edge has a cost, like a distance. In this article all edges cost the same, so the length of a path is its number of edges.',
        ]},

        {'type': 'h2', 'text': 'Storing a graph: the adjacency list'},
        {'type': 'p', 'text': 'Number the vertices 0 to n - 1 and keep, for each vertex, a list of its neighbours. This is the **adjacency list**. It uses O(n + m) memory for n vertices and m edges, and it lets you visit the neighbours of a vertex without scanning all the others.'},
        {'type': 'diagram', 'text': (
            'edges: 0-1  0-2  1-3  2-3  3-4  4-5\n'
            '\n'
            '      0 --- 1\n'
            '      |     |\n'
            '      2 --- 3 --- 4 --- 5\n'
            '\n'
            'adj[0] = [1, 2]\n'
            'adj[1] = [0, 3]\n'
            'adj[2] = [0, 3]\n'
            'adj[3] = [1, 2, 4]\n'
            'adj[4] = [3, 5]\n'
            'adj[5] = [4]')},
        {'type': 'note', 'text': 'For an undirected edge `u - v`, add `v` to the list of `u` **and** `u` to the list of `v`. Forgetting one of the two is a very common bug.'},

        {'type': 'h2', 'text': 'Breadth-first search (BFS): shortest paths'},
        {'type': 'p', 'text': 'BFS explores in rings. First the start vertex, then everything one edge away, then everything two edges away, and so on. It uses a **queue**: take a vertex from the front, add its unseen neighbours to the back. Because the nearest vertices are always processed first, the first time BFS reaches a vertex is by a **shortest path**.'},
        {'type': 'diagram', 'text': (
            'start at 0\n'
            'ring 0:  0                    dist 0\n'
            'ring 1:  1, 2                 dist 1\n'
            'ring 2:  3                    dist 2\n'
            'ring 3:  4                    dist 3\n'
            'ring 4:  5                    dist 4')},
        {'type': 'p', 'text': 'We use a `dist` array that starts at -1 for "not reached yet". That one array also acts as the visited marker, so no vertex is queued twice.'},
        {'type': 'code', 'title': 'BFS: distance from vertex 0 to every vertex', 'input': '6 6\n0 1\n0 2\n1 3\n2 3\n3 4\n4 5\n', 'output': '0 1 1 2 3 4\n', 'code': {
            'Python': r'''from collections import deque

n, m = map(int, input().split())
adj = [[] for _ in range(n)]
for _ in range(m):
    u, v = map(int, input().split())
    adj[u].append(v)
    adj[v].append(u)

dist = [-1] * n
dist[0] = 0
queue = deque([0])
while queue:
    u = queue.popleft()
    for v in adj[u]:
        if dist[v] == -1:
            dist[v] = dist[u] + 1
            queue.append(v)
print(*dist)
''',
            'C++': r'''#include <iostream>
#include <queue>
#include <vector>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> adj(n);
    for (int i = 0; i < m; i++) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }
    vector<int> dist(n, -1);
    dist[0] = 0;
    queue<int> q;
    q.push(0);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : adj[u]) {
            if (dist[v] == -1) {
                dist[v] = dist[u] + 1;
                q.push(v);
            }
        }
    }
    for (int i = 0; i < n; i++) cout << dist[i] << (i + 1 < n ? " " : "\n");
    return 0;
}
''',
            'Java': r'''import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int m = sc.nextInt();
        List<List<Integer>> adj = new ArrayList<>();
        for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
        for (int i = 0; i < m; i++) {
            int u = sc.nextInt();
            int v = sc.nextInt();
            adj.get(u).add(v);
            adj.get(v).add(u);
        }
        int[] dist = new int[n];
        Arrays.fill(dist, -1);
        dist[0] = 0;
        ArrayDeque<Integer> queue = new ArrayDeque<>();
        queue.add(0);
        while (!queue.isEmpty()) {
            int u = queue.poll();
            for (int v : adj.get(u)) {
                if (dist[v] == -1) {
                    dist[v] = dist[u] + 1;
                    queue.add(v);
                }
            }
        }
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < n; i++) sb.append(dist[i]).append(i + 1 < n ? " " : "");
        System.out.println(sb);
    }
}
''',
            'JavaScript': r'''const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0], m = t[1];
const adj = Array.from({ length: n }, () => []);
for (let i = 0; i < m; i++) {
  const u = t[2 + 2 * i], v = t[3 + 2 * i];
  adj[u].push(v);
  adj[v].push(u);
}
const dist = new Array(n).fill(-1);
dist[0] = 0;
const queue = [0];
for (let head = 0; head < queue.length; head++) {
  const u = queue[head];
  for (const v of adj[u]) {
    if (dist[v] === -1) {
      dist[v] = dist[u] + 1;
      queue.push(v);
    }
  }
}
console.log(dist.join(' '));
''',
        }},
        {'type': 'p', 'text': 'Every vertex enters the queue at most once and every edge is looked at a constant number of times, so BFS is **O(n + m)**. A vertex that BFS never reaches keeps the distance -1: it is not connected to the start.'},

        {'type': 'h2', 'text': 'Depth-first search (DFS): go deep, then back up'},
        {'type': 'p', 'text': 'DFS follows one path as far as it can, then backs up and tries the next option. It uses a **stack** (or recursion, which is a stack in disguise). It does not give shortest paths, but it is perfect for the question "which vertices can I reach from here?"'},
        {'type': 'p', 'text': 'A group of vertices that can all reach each other is a **connected component**. To count them: go through the vertices, and every time you meet one you have not visited yet, you have found a new component. Run a search from it to mark everything in that component, then continue.'},
        {'type': 'diagram', 'text': (
            '0 - 1 - 2        3 - 4        5 - 6        7\n'
            '  component 1      component 2   component 3  component 4\n'
            '\n'
            'scan 0: new -> mark 0, 1, 2\n'
            'scan 1, 2: already seen\n'
            'scan 3: new -> mark 3, 4          and so on: 4 components')},
        {'type': 'code', 'title': 'DFS: count connected components', 'input': '8 4\n0 1\n1 2\n3 4\n5 6\n', 'output': '4\n', 'code': {
            'Python': r'''n, m = map(int, input().split())
adj = [[] for _ in range(n)]
for _ in range(m):
    u, v = map(int, input().split())
    adj[u].append(v)
    adj[v].append(u)

seen = [False] * n
count = 0
for start in range(n):
    if seen[start]:
        continue
    count += 1
    seen[start] = True
    stack = [start]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                stack.append(v)
print(count)
''',
            'C++': r'''#include <iostream>
#include <vector>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> adj(n);
    for (int i = 0; i < m; i++) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }
    vector<bool> seen(n, false);
    int count = 0;
    for (int start = 0; start < n; start++) {
        if (seen[start]) continue;
        count++;
        seen[start] = true;
        vector<int> stack = {start};
        while (!stack.empty()) {
            int u = stack.back();
            stack.pop_back();
            for (int v : adj[u]) {
                if (!seen[v]) {
                    seen[v] = true;
                    stack.push_back(v);
                }
            }
        }
    }
    cout << count << endl;
    return 0;
}
''',
            'Java': r'''import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int m = sc.nextInt();
        List<List<Integer>> adj = new ArrayList<>();
        for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
        for (int i = 0; i < m; i++) {
            int u = sc.nextInt();
            int v = sc.nextInt();
            adj.get(u).add(v);
            adj.get(v).add(u);
        }
        boolean[] seen = new boolean[n];
        int count = 0;
        for (int start = 0; start < n; start++) {
            if (seen[start]) continue;
            count++;
            seen[start] = true;
            ArrayDeque<Integer> stack = new ArrayDeque<>();
            stack.push(start);
            while (!stack.isEmpty()) {
                int u = stack.pop();
                for (int v : adj.get(u)) {
                    if (!seen[v]) {
                        seen[v] = true;
                        stack.push(v);
                    }
                }
            }
        }
        System.out.println(count);
    }
}
''',
            'JavaScript': r'''const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0], m = t[1];
const adj = Array.from({ length: n }, () => []);
for (let i = 0; i < m; i++) {
  const u = t[2 + 2 * i], v = t[3 + 2 * i];
  adj[u].push(v);
  adj[v].push(u);
}
const seen = new Array(n).fill(false);
let count = 0;
for (let start = 0; start < n; start++) {
  if (seen[start]) continue;
  count++;
  seen[start] = true;
  const stack = [start];
  while (stack.length) {
    const u = stack.pop();
    for (const v of adj[u]) {
      if (!seen[v]) {
        seen[v] = true;
        stack.push(v);
      }
    }
  }
}
console.log(count);
''',
        }},
        {'type': 'warn', 'text': 'Mark a vertex as seen when you **add** it to the stack or queue, not when you take it out. Otherwise the same vertex can be added many times and a large graph becomes very slow.'},
        {'type': 'note', 'text': 'Recursive DFS is shorter to write, but a long chain of 100000 vertices can overflow the call stack in Python and Java. An explicit stack, as above, is safe.'},

        {'type': 'h2', 'text': 'A grid is a graph too'},
        {'type': 'p', 'text': 'You do not always get a list of edges. In a map made of land (`1`) and water (`0`), every cell is a vertex and its neighbours are the cells above, below, left and right. You never build an adjacency list: you just compute the four neighbours on the fly and check that they are inside the grid.'},
        {'type': 'p', 'text': 'Counting islands is then the same as counting connected components: scan every cell, and each time you meet unvisited land, count one island and flood it. Here we flood by turning visited land into water.'},
        {'type': 'code', 'title': 'Count islands in a grid', 'input': '4 5\n11000\n11000\n00100\n00011\n', 'output': '3\n', 'code': {
            'Python': r'''r, c = map(int, input().split())
grid = [list(input().strip()) for _ in range(r)]
count = 0
for i in range(r):
    for j in range(c):
        if grid[i][j] != '1':
            continue
        count += 1
        grid[i][j] = '0'
        stack = [(i, j)]
        while stack:
            x, y = stack.pop()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < r and 0 <= ny < c and grid[nx][ny] == '1':
                    grid[nx][ny] = '0'
                    stack.append((nx, ny))
print(count)
''',
            'C++': r'''#include <iostream>
#include <string>
#include <utility>
#include <vector>
using namespace std;

int main() {
    int r, c;
    cin >> r >> c;
    vector<string> grid(r);
    for (int i = 0; i < r; i++) cin >> grid[i];
    int dx[4] = {1, -1, 0, 0};
    int dy[4] = {0, 0, 1, -1};
    int count = 0;
    for (int i = 0; i < r; i++) {
        for (int j = 0; j < c; j++) {
            if (grid[i][j] != '1') continue;
            count++;
            grid[i][j] = '0';
            vector<pair<int, int>> stack = {{i, j}};
            while (!stack.empty()) {
                pair<int, int> cur = stack.back();
                stack.pop_back();
                for (int d = 0; d < 4; d++) {
                    int nx = cur.first + dx[d], ny = cur.second + dy[d];
                    if (nx >= 0 && nx < r && ny >= 0 && ny < c && grid[nx][ny] == '1') {
                        grid[nx][ny] = '0';
                        stack.push_back({nx, ny});
                    }
                }
            }
        }
    }
    cout << count << endl;
    return 0;
}
''',
            'Java': r'''import java.util.ArrayDeque;
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int r = sc.nextInt();
        int c = sc.nextInt();
        char[][] grid = new char[r][];
        for (int i = 0; i < r; i++) grid[i] = sc.next().toCharArray();
        int[] dx = {1, -1, 0, 0};
        int[] dy = {0, 0, 1, -1};
        int count = 0;
        for (int i = 0; i < r; i++) {
            for (int j = 0; j < c; j++) {
                if (grid[i][j] != '1') continue;
                count++;
                grid[i][j] = '0';
                ArrayDeque<int[]> stack = new ArrayDeque<>();
                stack.push(new int[]{i, j});
                while (!stack.isEmpty()) {
                    int[] cur = stack.pop();
                    for (int d = 0; d < 4; d++) {
                        int nx = cur[0] + dx[d], ny = cur[1] + dy[d];
                        if (nx >= 0 && nx < r && ny >= 0 && ny < c && grid[nx][ny] == '1') {
                            grid[nx][ny] = '0';
                            stack.push(new int[]{nx, ny});
                        }
                    }
                }
            }
        }
        System.out.println(count);
    }
}
''',
            'JavaScript': r'''const lines = require('fs').readFileSync(0, 'utf8').trim().split('\n');
const [r, c] = lines[0].split(' ').map(Number);
const grid = [];
for (let i = 1; i <= r; i++) grid.push(lines[i].trim().split(''));
const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
let count = 0;
for (let i = 0; i < r; i++) {
  for (let j = 0; j < c; j++) {
    if (grid[i][j] !== '1') continue;
    count++;
    grid[i][j] = '0';
    const stack = [[i, j]];
    while (stack.length) {
      const [x, y] = stack.pop();
      for (const [dx, dy] of dirs) {
        const nx = x + dx, ny = y + dy;
        if (nx >= 0 && nx < r && ny >= 0 && ny < c && grid[nx][ny] === '1') {
          grid[nx][ny] = '0';
          stack.push([nx, ny]);
        }
      }
    }
  }
}
console.log(count);
''',
        }},

        {'type': 'h2', 'text': 'BFS or DFS?'},
        {'type': 'table', 'head': ['The problem asks for', 'Use', 'Why'], 'rows': [
            ['Fewest steps / shortest path with equal costs', 'BFS', 'It reaches the nearest vertices first.'],
            ['Is B reachable from A? How many components?', 'DFS or BFS', 'Both visit everything reachable; pick the easier one.'],
            ['Flood a region of a grid', 'DFS or BFS', 'Both work; use an explicit stack or queue for big grids.'],
            ['Order tasks so prerequisites come first', 'Topological sort', 'A BFS on in-degrees (Kahn) or a DFS; fails if there is a cycle.'],
        ]},
    ],
    'takeaways': [
        'Many problems are graphs in disguise: look for "connected", "reachable", "path" or "network".',
        'Store a graph as an adjacency list: one list of neighbours per vertex, O(n + m) memory. For undirected edges, add both directions.',
        'BFS uses a queue and finds shortest paths when every edge costs the same. Initialise dist to -1 so it doubles as the visited marker.',
        'DFS uses a stack and answers reachability questions, such as counting connected components.',
        'Mark a vertex as seen when you add it to the queue or stack, never later.',
        'A grid is a graph: the neighbours of a cell are computed on the fly, and an island count is a component count.',
    ],
    'practice': ['count-islands', 'connected-components', 'shortest-path-unweighted', 'course-schedule'],
}
