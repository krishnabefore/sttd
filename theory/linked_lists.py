'''Article: Linked lists.'''

ARTICLE = {
    'slug': 'linked-list',
    'title': 'Linked List',
    'unit': 'Linked Structures',
    'summary': 'Nodes that point to the next node: how to build a chain, reverse it, and detect a loop with a slow and a fast pointer.',
    'level': 'Intermediate',
    'minutes': 15,
    'blocks': [
        {'type': 'h2', 'text': 'What is a linked list?'},
        {'type': 'p', 'text': 'An array keeps its items side by side in memory. A **linked list** does not. Each item lives in its own small box called a **node**, and each node holds two things: a value and a pointer to the next node. You only keep hold of the first node, the **head**, and reach everything else by following the pointers.'},
        {'type': 'diagram', 'text': (
            'head\n'
            ' |\n'
            ' v\n'
            '[ 1 | *]--->[ 2 | *]--->[ 3 | *]--->[ 4 | null ]\n'
            '\n'
            'The last node points to nothing (null / None).')},
        {'type': 'table', 'head': ['Operation', 'Array', 'Linked list'], 'rows': [
            ['Read item number i', 'O(1)', 'O(i): you must walk there'],
            ['Insert or remove at the front', 'O(n)', 'O(1)'],
            ['Insert or remove after a node you already hold', 'O(n)', 'O(1)'],
            ['Search for a value', 'O(n)', 'O(n)'],
        ]},
        {'type': 'p', 'text': 'Linked lists are slower for jumping to a position, but they allow cheap insertion and removal, and they teach the idea of following references, which trees and graphs also use.'},

        {'type': 'h2', 'text': 'Building and walking a list'},
        {'type': 'p', 'text': 'To add items at the end quickly, keep a second pointer called `tail`. To walk the list, start at the head and repeat `node = node.next` until you reach null. The program below reads numbers, builds a list, and prints it by walking it.'},
        {'type': 'code', 'title': 'Build a list and walk it', 'input': '5\n1 2 3 4 5\n', 'output': '1 2 3 4 5\n', 'code': {
            'Python': r'''class Node:
    def __init__(self, val):
        self.val = val
        self.next = None


n = int(input())
values = list(map(int, input().split()))
head = tail = None
for v in values:
    node = Node(v)
    if head is None:
        head = tail = node
    else:
        tail.next = node
        tail = node

out = []
cur = head
while cur is not None:
    out.append(str(cur.val))
    cur = cur.next
print(" ".join(out))
''',
            'C++': r'''#include <iostream>
using namespace std;

struct Node {
    int val;
    Node* next;
    Node(int v) : val(v), next(nullptr) {}
};

int main() {
    int n;
    cin >> n;
    Node* head = nullptr;
    Node* tail = nullptr;
    for (int i = 0; i < n; i++) {
        int v;
        cin >> v;
        Node* node = new Node(v);
        if (head == nullptr) {
            head = tail = node;
        } else {
            tail->next = node;
            tail = node;
        }
    }
    for (Node* cur = head; cur != nullptr; cur = cur->next) {
        if (cur != head) cout << " ";
        cout << cur->val;
    }
    cout << endl;
    return 0;
}
''',
            'Java': r'''import java.util.Scanner;

public class Main {
    static class Node {
        int val;
        Node next;
        Node(int val) { this.val = val; }
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        Node head = null, tail = null;
        for (int i = 0; i < n; i++) {
            Node node = new Node(sc.nextInt());
            if (head == null) {
                head = tail = node;
            } else {
                tail.next = node;
                tail = node;
            }
        }
        StringBuilder out = new StringBuilder();
        for (Node cur = head; cur != null; cur = cur.next) {
            if (cur != head) out.append(" ");
            out.append(cur.val);
        }
        System.out.println(out);
    }
}
''',
            'JavaScript': r'''class Node {
  constructor(val) {
    this.val = val;
    this.next = null;
  }
}

const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0];
let head = null, tail = null;
for (let i = 1; i <= n; i++) {
  const node = new Node(t[i]);
  if (head === null) {
    head = tail = node;
  } else {
    tail.next = node;
    tail = node;
  }
}
const out = [];
for (let cur = head; cur !== null; cur = cur.next) out.push(cur.val);
console.log(out.join(' '));
''',
        }},

        {'type': 'h2', 'text': 'Reversing a list'},
        {'type': 'p', 'text': 'Reversing is the classic pointer exercise. Walk along the list and turn every pointer around, so each node points to the one before it. You need three names: `prev` (the part already reversed), `cur` (the node you are on) and `nxt` (saved before you break the link).'},
        {'type': 'diagram', 'text': (
            'start:   prev=None   cur=1 -> 2 -> 3\n'
            'step 1:  save nxt=2, make 1 point to prev:   None <- 1     cur=2 -> 3\n'
            'step 2:  save nxt=3, make 2 point to 1:      None <- 1 <- 2     cur=3\n'
            'step 3:  make 3 point to 2:                  None <- 1 <- 2 <- 3     cur=None\n'
            'prev is now the new head: 3 -> 2 -> 1')},
        {'type': 'warn', 'text': 'Save `cur.next` in `nxt` before you overwrite it. If you change the pointer first, you lose the rest of the list.'},
        {'type': 'code', 'title': 'Reverse a linked list', 'input': '5\n1 2 3 4 5\n', 'output': '5 4 3 2 1\n', 'code': {
            'Python': r'''class Node:
    def __init__(self, val):
        self.val = val
        self.next = None


n = int(input())
values = list(map(int, input().split()))
head = tail = None
for v in values:
    node = Node(v)
    if head is None:
        head = tail = node
    else:
        tail.next = node
        tail = node

prev = None
cur = head
while cur is not None:
    nxt = cur.next
    cur.next = prev
    prev = cur
    cur = nxt
head = prev

out = []
cur = head
while cur is not None:
    out.append(str(cur.val))
    cur = cur.next
print(" ".join(out))
''',
            'C++': r'''#include <iostream>
using namespace std;

struct Node {
    int val;
    Node* next;
    Node(int v) : val(v), next(nullptr) {}
};

int main() {
    int n;
    cin >> n;
    Node* head = nullptr;
    Node* tail = nullptr;
    for (int i = 0; i < n; i++) {
        int v;
        cin >> v;
        Node* node = new Node(v);
        if (head == nullptr) {
            head = tail = node;
        } else {
            tail->next = node;
            tail = node;
        }
    }

    Node* prev = nullptr;
    Node* cur = head;
    while (cur != nullptr) {
        Node* nxt = cur->next;
        cur->next = prev;
        prev = cur;
        cur = nxt;
    }
    head = prev;

    for (Node* p = head; p != nullptr; p = p->next) {
        if (p != head) cout << " ";
        cout << p->val;
    }
    cout << endl;
    return 0;
}
''',
            'Java': r'''import java.util.Scanner;

public class Main {
    static class Node {
        int val;
        Node next;
        Node(int val) { this.val = val; }
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        Node head = null, tail = null;
        for (int i = 0; i < n; i++) {
            Node node = new Node(sc.nextInt());
            if (head == null) {
                head = tail = node;
            } else {
                tail.next = node;
                tail = node;
            }
        }

        Node prev = null;
        Node cur = head;
        while (cur != null) {
            Node nxt = cur.next;
            cur.next = prev;
            prev = cur;
            cur = nxt;
        }
        head = prev;

        StringBuilder out = new StringBuilder();
        for (Node p = head; p != null; p = p.next) {
            if (p != head) out.append(" ");
            out.append(p.val);
        }
        System.out.println(out);
    }
}
''',
            'JavaScript': r'''class Node {
  constructor(val) {
    this.val = val;
    this.next = null;
  }
}

const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0];
let head = null, tail = null;
for (let i = 1; i <= n; i++) {
  const node = new Node(t[i]);
  if (head === null) {
    head = tail = node;
  } else {
    tail.next = node;
    tail = node;
  }
}

let prev = null;
let cur = head;
while (cur !== null) {
  const nxt = cur.next;
  cur.next = prev;
  prev = cur;
  cur = nxt;
}
head = prev;

const out = [];
for (let p = head; p !== null; p = p.next) out.push(p.val);
console.log(out.join(' '));
''',
        }},

        {'type': 'h2', 'text': 'Finding a loop: slow and fast pointers'},
        {'type': 'p', 'text': 'What if some node points back to an earlier node? Walking the list would never end. To detect this without remembering every node, send two walkers from the head: a **slow** one that moves one node per step and a **fast** one that moves two.'},
        {'type': 'list', 'items': [
            'If the list ends, the fast walker reaches the end first. No loop.',
            'If there is a loop, both walkers end up inside it, and the fast one gains one node on the slow one every step. The gap closes, so they land on the same node. Loop found.',
        ]},
        {'type': 'p', 'text': 'Here the list is stored as an array: `next[i]` is the number of the node that node `i` points to, or `-1` for the end. This is the same input format as the practice problem below.'},
        {'type': 'code', 'title': 'Detect a loop (slow and fast pointers)', 'input': '4\n1 2 3 1\n', 'output': 'true\n', 'code': {
            'Python': r'''n = int(input())
nxt = list(map(int, input().split()))
slow = fast = 0
loops = False
while fast != -1 and nxt[fast] != -1:
    slow = nxt[slow]
    fast = nxt[nxt[fast]]
    if slow == fast:
        loops = True
        break
print("true" if loops else "false")
''',
            'C++': r'''#include <iostream>
#include <vector>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> nxt(n);
    for (int i = 0; i < n; i++) cin >> nxt[i];
    int slow = 0, fast = 0;
    bool loops = false;
    while (fast != -1 && nxt[fast] != -1) {
        slow = nxt[slow];
        fast = nxt[nxt[fast]];
        if (slow == fast) {
            loops = true;
            break;
        }
    }
    cout << (loops ? "true" : "false") << endl;
    return 0;
}
''',
            'Java': r'''import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int[] nxt = new int[n];
        for (int i = 0; i < n; i++) nxt[i] = sc.nextInt();
        int slow = 0, fast = 0;
        boolean loops = false;
        while (fast != -1 && nxt[fast] != -1) {
            slow = nxt[slow];
            fast = nxt[nxt[fast]];
            if (slow == fast) {
                loops = true;
                break;
            }
        }
        System.out.println(loops ? "true" : "false");
    }
}
''',
            'JavaScript': r'''const t = require('fs').readFileSync(0, 'utf8').split(/\s+/).filter(Boolean).map(Number);
const n = t[0];
const nxt = t.slice(1, 1 + n);
let slow = 0, fast = 0, loops = false;
while (fast !== -1 && nxt[fast] !== -1) {
  slow = nxt[slow];
  fast = nxt[nxt[fast]];
  if (slow === fast) {
    loops = true;
    break;
  }
}
console.log(loops ? 'true' : 'false');
''',
        }},
        {'type': 'note', 'text': 'The loop condition checks `fast` and `nxt[fast]` because the fast walker takes two steps. If either one is `-1`, the next step would fall off the end.'},

        {'type': 'h2', 'text': 'Common mistakes'},
        {'type': 'list', 'items': [
            'Using `node.next` when `node` is null (None). Always check before you follow a pointer.',
            'Losing the rest of the list by overwriting `next` before saving it.',
            'Forgetting the empty list and the one-node list.',
            'Returning the old head after reversing. The new head is `prev`.',
        ]},
    ],
    'takeaways': [
        'A linked list is a chain of nodes, each holding a value and a pointer to the next node.',
        'You can only reach a node by walking from the head, so reading item i costs O(i), but inserting after a known node is O(1).',
        'To reverse a list keep prev, cur and nxt, and save the next pointer before you change it.',
        'Slow and fast pointers find a loop in O(n) time and O(1) memory.',
        'Always handle the empty list, the one-node list and null pointers.',
    ],
    'practice': ['linked-list-cycle'],
}
