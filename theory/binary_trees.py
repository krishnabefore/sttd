'''Article: Binary trees.'''

ARTICLE = {
    'slug': 'binary-tree',
    'title': 'Binary Tree',
    'unit': 'Linked Structures',
    'summary': 'Nodes with a left and a right child: height by recursion, sorted order from a search tree, and level-by-level walks with a queue.',
    'level': 'Intermediate',
    'minutes': 17,
    'blocks': [
        {'type': 'h2', 'text': 'What is a binary tree?'},
        {'type': 'p', 'text': 'A linked list node points to one next node. A **binary tree** node points to up to two: a **left child** and a **right child**. The first node is the **root**. A node with no children is a **leaf**. Family trees, folders on your computer and the structure of a web page are all trees.'},
        {'type': 'diagram', 'text': (
            '            5          <- root (height 3 counts the levels)\n'
            '          /   \\\n'
            '         3     8\n'
            '        / \\   / \\\n'
            '       1   4 7   9     <- leaves\n')},
        {'type': 'list', 'items': [
            '**Height**: the number of levels from the root down to the deepest leaf. The tree above has height 3.',
            '**Subtree**: any node together with everything below it. Every child is the root of a smaller tree, and that is why recursion fits trees so well.',
        ]},

        {'type': 'h2', 'text': 'A binary search tree'},
        {'type': 'p', 'text': 'A **binary search tree** (BST) adds one rule: for every node, everything in its left subtree is smaller and everything in its right subtree is larger. To insert a value, start at the root and go left or right by comparing, until you find an empty place.'},
        {'type': 'p', 'text': 'Two recursive functions then do a lot of work:'},
        {'type': 'list', 'items': [
            '`height(node)` is 0 for an empty tree, otherwise 1 plus the larger of the heights of the two children.',
            '`inorder(node)` visits the left subtree, then the node, then the right subtree. On a BST this prints the values in sorted order.',
        ]},
        {'type': 'code', 'title': 'Insert into a BST, print in order, find height', 'input': '7\n5 3 8 1 4 7 9\n', 'output': '1 3 4 5 7 8 9\n3\n', 'code': {
            'Python': r'''class Node:
    def __init__(self, val):
        self.val = val
        self.left = None
        self.right = None


def insert(node, v):
    if node is None:
        return Node(v)
    if v < node.val:
        node.left = insert(node.left, v)
    else:
        node.right = insert(node.right, v)
    return node


def inorder(node, out):
    if node is None:
        return
    inorder(node.left, out)
    out.append(str(node.val))
    inorder(node.right, out)


def height(node):
    if node is None:
        return 0
    return 1 + max(height(node.left), height(node.right))


n = int(input())
values = list(map(int, input().split()))
root = None
for v in values:
    root = insert(root, v)
out = []
inorder(root, out)
print(" ".join(out))
print(height(root))
''',
            'C++': r'''#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node* left;
    Node* right;
    Node(int v) : val(v), left(nullptr), right(nullptr) {}
};

Node* insert(Node* node, int v) {
    if (node == nullptr) return new Node(v);
    if (v < node->val) node->left = insert(node->left, v);
    else node->right = insert(node->right, v);
    return node;
}

void inorder(Node* node, vector<int>& out) {
    if (node == nullptr) return;
    inorder(node->left, out);
    out.push_back(node->val);
    inorder(node->right, out);
}

int height(Node* node) {
    if (node == nullptr) return 0;
    return 1 + max(height(node->left), height(node->right));
}

int main() {
    int n;
    cin >> n;
    Node* root = nullptr;
    for (int i = 0; i < n; i++) {
        int v;
        cin >> v;
        root = insert(root, v);
    }
    vector<int> out;
    inorder(root, out);
    for (size_t i = 0; i < out.size(); i++) {
        if (i > 0) cout << " ";
        cout << out[i];
    }
    cout << endl;
    cout << height(root) << endl;
    return 0;
}
''',
            'Java': r'''import java.util.ArrayList;
import java.util.List;
import java.util.Scanner;

public class Main {
    static class Node {
        int val;
        Node left, right;
        Node(int val) { this.val = val; }
    }

    static Node insert(Node node, int v) {
        if (node == null) return new Node(v);
        if (v < node.val) node.left = insert(node.left, v);
        else node.right = insert(node.right, v);
        return node;
    }

    static void inorder(Node node, List<Integer> out) {
        if (node == null) return;
        inorder(node.left, out);
        out.add(node.val);
        inorder(node.right, out);
    }

    static int height(Node node) {
        if (node == null) return 0;
        return 1 + Math.max(height(node.left), height(node.right));
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        Node root = null;
        for (int i = 0; i < n; i++) root = insert(root, sc.nextInt());
        List<Integer> out = new ArrayList<>();
        inorder(root, out);
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < out.size(); i++) {
            if (i > 0) sb.append(" ");
            sb.append(out.get(i));
        }
        System.out.println(sb);
        System.out.println(height(root));
    }
}
''',
            'JavaScript': r'''class Node {
  constructor(val) {
    this.val = val;
    this.left = null;
    this.right = null;
  }
}

function insert(node, v) {
  if (node === null) return new Node(v);
  if (v < node.val) node.left = insert(node.left, v);
  else node.right = insert(node.right, v);
  return node;
}

function inorder(node, out) {
  if (node === null) return;
  inorder(node.left, out);
  out.push(node.val);
  inorder(node.right, out);
}

function height(node) {
  if (node === null) return 0;
  return 1 + Math.max(height(node.left), height(node.right));
}

const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0];
let root = null;
for (let i = 1; i <= n; i++) root = insert(root, t[i]);
const out = [];
inorder(root, out);
console.log(out.join(' '));
console.log(height(root));
''',
        }},
        {'type': 'note', 'text': 'Why does the inorder walk give sorted output? Everything on the left is smaller than the node, everything on the right is larger, and the walk prints left, node, right. Apply the same argument to every subtree.'},
        {'type': 'warn', 'text': 'A BST can become a long chain. Inserting 1, 2, 3, 4, 5 in that order makes every node a right child, so the height is 5 and searching is as slow as in a list. Balanced trees avoid this, but that is a topic for later.'},

        {'type': 'h2', 'text': 'Level by level with a queue'},
        {'type': 'p', 'text': 'Recursion goes deep first. To visit a tree one level at a time, use a **queue** (first in, first out):'},
        {'type': 'list', 'ordered': True, 'items': [
            'Put the root in the queue.',
            'Take the front node out and record its value.',
            'Put its left child, then its right child, at the back of the queue (skip missing ones).',
            'Repeat until the queue is empty.',
        ]},
        {'type': 'p', 'text': 'Parents always go in before their children, so every level is finished before the next one starts. This is called **breadth-first** or **level-order** traversal, and it is also how the practice problem below writes its trees.'},
        {'type': 'code', 'title': 'Level-order traversal', 'input': '7\n5 3 8 1 4 7 9\n', 'output': '5 3 8 1 4 7 9\n', 'code': {
            'Python': r'''from collections import deque


class Node:
    def __init__(self, val):
        self.val = val
        self.left = None
        self.right = None


def insert(node, v):
    if node is None:
        return Node(v)
    if v < node.val:
        node.left = insert(node.left, v)
    else:
        node.right = insert(node.right, v)
    return node


n = int(input())
values = list(map(int, input().split()))
root = None
for v in values:
    root = insert(root, v)

out = []
queue = deque([root])
while queue:
    node = queue.popleft()
    out.append(str(node.val))
    if node.left:
        queue.append(node.left)
    if node.right:
        queue.append(node.right)
print(" ".join(out))
''',
            'C++': r'''#include <iostream>
#include <queue>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node* left;
    Node* right;
    Node(int v) : val(v), left(nullptr), right(nullptr) {}
};

Node* insert(Node* node, int v) {
    if (node == nullptr) return new Node(v);
    if (v < node->val) node->left = insert(node->left, v);
    else node->right = insert(node->right, v);
    return node;
}

int main() {
    int n;
    cin >> n;
    Node* root = nullptr;
    for (int i = 0; i < n; i++) {
        int v;
        cin >> v;
        root = insert(root, v);
    }
    vector<int> out;
    queue<Node*> q;
    q.push(root);
    while (!q.empty()) {
        Node* node = q.front();
        q.pop();
        out.push_back(node->val);
        if (node->left) q.push(node->left);
        if (node->right) q.push(node->right);
    }
    for (size_t i = 0; i < out.size(); i++) {
        if (i > 0) cout << " ";
        cout << out[i];
    }
    cout << endl;
    return 0;
}
''',
            'Java': r'''import java.util.ArrayDeque;
import java.util.Queue;
import java.util.Scanner;

public class Main {
    static class Node {
        int val;
        Node left, right;
        Node(int val) { this.val = val; }
    }

    static Node insert(Node node, int v) {
        if (node == null) return new Node(v);
        if (v < node.val) node.left = insert(node.left, v);
        else node.right = insert(node.right, v);
        return node;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        Node root = null;
        for (int i = 0; i < n; i++) root = insert(root, sc.nextInt());
        StringBuilder out = new StringBuilder();
        Queue<Node> queue = new ArrayDeque<>();
        queue.add(root);
        while (!queue.isEmpty()) {
            Node node = queue.poll();
            if (out.length() > 0) out.append(" ");
            out.append(node.val);
            if (node.left != null) queue.add(node.left);
            if (node.right != null) queue.add(node.right);
        }
        System.out.println(out);
    }
}
''',
            'JavaScript': r'''class Node {
  constructor(val) {
    this.val = val;
    this.left = null;
    this.right = null;
  }
}

function insert(node, v) {
  if (node === null) return new Node(v);
  if (v < node.val) node.left = insert(node.left, v);
  else node.right = insert(node.right, v);
  return node;
}

const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0];
let root = null;
for (let i = 1; i <= n; i++) root = insert(root, t[i]);

const out = [];
const queue = [root];
let head = 0;
while (head < queue.length) {
  const node = queue[head++];
  out.push(node.val);
  if (node.left) queue.push(node.left);
  if (node.right) queue.push(node.right);
}
console.log(out.join(' '));
''',
        }},
        {'type': 'note', 'text': 'In the JavaScript version, `head` is an index into the array. `queue.shift()` would also work but is slow on big arrays, because every item has to move one place.'},

        {'type': 'h2', 'text': 'Which walk for which job?'},
        {'type': 'table', 'head': ['Goal', 'Use'], 'rows': [
            ['Height, size, sum of all values, "does every node satisfy X?"', 'Recursion: solve both children, combine'],
            ['Sorted output from a BST', 'Inorder: left, node, right'],
            ['Level by level, shortest distance from the root', 'Queue (breadth-first)'],
            ['Mirror, copy or compare trees', 'Recursion or a queue, one node at a time'],
        ]},
        {'type': 'p', 'text': 'Mirroring a tree means swapping the left and right child of every node, and either walk can do it. The practice problem asks you to read a tree, mirror it and print it again.'},
    ],
    'takeaways': [
        'A binary tree node has a value and up to two children. The top node is the root and nodes without children are leaves.',
        'Trees are recursive: every child is the root of a smaller tree, so many answers are "solve both children, then combine".',
        'In a binary search tree, left is smaller and right is larger, so inorder gives sorted output.',
        'A queue visits a tree level by level (breadth-first).',
        'An empty tree (null) is the base case of nearly every tree function.',
    ],
    'practice': ['invert-binary-tree'],
}
