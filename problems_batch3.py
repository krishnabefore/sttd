"""Problem bank, batch 3: two classic structure problems that the course dashboard used to send to LeetCode.

  * linked-list-cycle   a chain of links given as a "next" array (slow and fast pointers)
  * invert-binary-tree  a tree given in level order with 'null' for missing children

Same format as problems_seed.PROBLEMS. problems_seed.py appends this list to its own.
Every problem reads plain text from standard input, like the rest of the bank, so the learner builds
the structure from the input and prints the answer."""
import random
from collections import deque

_rng = random.Random(777)


# ---------------------------------------------------------------- chain tests

def _chain_input(nxt):
    return f'{len(nxt)}\n{" ".join(map(str, nxt))}\n'


def _walk_chain(n, loop_to=None):
    """A chain that visits every link once in shuffled order, starting at link 0. The last link ends the chain,
    or points back to the link at position loop_to of the walk."""
    order = [0] + _rng.sample(range(1, n), n - 1)
    nxt = [0] * n
    for a, b in zip(order, order[1:]):
        nxt[a] = b
    nxt[order[-1]] = -1 if loop_to is None else order[loop_to]
    return nxt


def _random_chain(n, p_end):
    return [(-1 if _rng.random() < p_end else _rng.randrange(n)) for _ in range(n)]


_CHAIN_LONG_END = _chain_input([i + 1 for i in range(99999)] + [-1])
_CHAIN_LONG_LOOP = _chain_input([(i + 1) % 100000 for i in range(100000)])
def _tail_then_small_loop(n, loop_len):
    nxt = [i + 1 for i in range(n)]
    nxt[n - 1] = n - loop_len
    return nxt


_CHAIN_TAIL_THEN_LOOP = _chain_input(_tail_then_small_loop(100000, 10))
_CHAIN_SHUFFLED_END = _chain_input(_walk_chain(100000))
_CHAIN_SHUFFLED_LOOP = _chain_input(_walk_chain(100000, loop_to=61234))


# ---------------------------------------------------------------- tree tests

def _tree_tokens(left, right, vals):
    """Level-order tokens for a tree stored in arrays (node 0 is the root), trailing nulls removed."""
    out, queue = [], deque([0])
    while queue:
        node = queue.popleft()
        if node == -1:
            out.append('null')
            continue
        out.append(str(vals[node]))
        queue.append(left[node])
        queue.append(right[node])
    while out and out[-1] == 'null':
        out.pop()
    return out


def _tree_input(tokens):
    return f'{len(tokens)}\n{" ".join(tokens)}\n'


def _make_tree(n, shape, lo=-1000, hi=1000):
    left, right = [-1] * n, [-1] * n
    vals = [_rng.randint(lo, hi) for _ in range(n)]
    if shape == 'left':
        for i in range(n - 1):
            left[i] = i + 1
    elif shape == 'right':
        for i in range(n - 1):
            right[i] = i + 1
    elif shape == 'zigzag':
        for i in range(n - 1):
            if i % 2 == 0:
                left[i] = i + 1
            else:
                right[i] = i + 1
    elif shape == 'full':
        for i in range(n):
            if 2 * i + 1 < n:
                left[i] = 2 * i + 1
            if 2 * i + 2 < n:
                right[i] = 2 * i + 2
    else:                                            # random: hang each new node on a random free slot
        slots = [(0, 'l'), (0, 'r')]
        for i in range(1, n):
            node, side = slots.pop(_rng.randrange(len(slots)))
            (left if side == 'l' else right)[node] = i
            slots += [(i, 'l'), (i, 'r')]
    return _tree_tokens(left, right, vals)


_TREE_RANDOM_10 = _tree_input(_make_tree(10, 'random'))
_TREE_RANDOM_60 = _tree_input(_make_tree(60, 'random'))
_TREE_RANDOM_300 = _tree_input(_make_tree(300, 'random'))
_TREE_LEFT_300 = _tree_input(_make_tree(300, 'left'))
_TREE_RIGHT_300 = _tree_input(_make_tree(300, 'right'))
_TREE_ZIGZAG_300 = _tree_input(_make_tree(300, 'zigzag'))
_TREE_FULL_127 = _tree_input(_make_tree(127, 'full'))
_TREE_SAME = _tree_input(_make_tree(40, 'random', lo=5, hi=5))


PROBLEMS = [
    # ------------------------------------------------------------ 1
    {
        'slug': 'linked-list-cycle',
        'title': 'Does the Chain Loop?',
        'difficulty': 'Easy',
        'pattern': 'Linked List',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (2, 2, 20)},
        'statement': (
            'A chain is made of N links numbered 0 to N-1. Link i points to the link next[i]. If next[i] is -1, '
            'the chain ends at link i.\n\n'
            'Start at link 0 and keep following the pointers. Print true if you would keep going forever, which '
            'happens when the pointers lead back to a link you have already visited. Print false if you reach an '
            'end.\n\n'
            'Links that cannot be reached from link 0 do not matter, even if they form a loop of their own.'),
        'input_format': 'The first line contains N.\nThe second line contains N integers: next[0], next[1], ..., next[N-1].',
        'output_format': 'The word true if the chain loops, otherwise the word false.',
        'constraints': ['1 <= N <= 100000', 'each next[i] is -1 or an integer from 0 to N-1'],
        'examples': [
            {'input': '4\n1 2 3 -1\n', 'output': 'false\n',
             'explanation': 'The path is 0, 1, 2, 3 and then the chain ends.'},
            {'input': '4\n1 2 3 1\n', 'output': 'true\n',
             'explanation': 'The path is 0, 1, 2, 3, 1, 2, 3, ... and never ends.'},
            {'input': '1\n0\n', 'output': 'true\n', 'explanation': 'Link 0 points at itself.'},
        ],
        'hints': [
            'You could remember every link you have visited and stop when you see one again. How much memory '
            'does that use, and can you avoid it?',
            'Use two walkers. The slow one moves one link at a time and the fast one moves two links at a time. '
            'If the chain ends, the fast walker reaches the end first.',
            'If there is a loop, the fast walker enters it and keeps circling, so it eventually lands on the same '
            'link as the slow walker. Stop with true when slow == fast, and with false when fast reaches -1. '
            'Remember that fast can fall off the end after one step as well as after two.',
        ],
        'discussion': [
            'Why must the two walkers meet if there is a loop? Think about the gap between them shrinking by one '
            'on every step once both are inside the loop.',
            'A visited set also solves this. What do you gain and lose by using two walkers instead?',
        ],
        'editorial': (
            'Walk the chain with two pointers. The slow pointer moves one link per step and the fast pointer '
            'moves two. If the chain ends, the fast pointer reaches -1 and the answer is false. If the chain has '
            'a loop, both pointers end up inside it. Inside a loop the fast pointer gains one link on the slow '
            'pointer every step, so the gap closes and they meet: the answer is true.\n\n'
            'Only the part reachable from link 0 matters, so loops elsewhere are never visited.\n\n'
            'Time: O(n). Space: O(1). A set of visited links also works in O(n) time but uses O(n) memory.'),
        'solution': (
            'import sys\n\n'
            'data = sys.stdin.read().split()\n'
            'n = int(data[0])\n'
            'nxt = list(map(int, data[1:1 + n]))\n'
            'slow = fast = 0\n'
            'loops = False\n'
            'while fast != -1 and nxt[fast] != -1:     # fast can take two steps\n'
            '    slow = nxt[slow]\n'
            '    fast = nxt[nxt[fast]]\n'
            '    if slow == fast:\n'
            '        loops = True\n'
            '        break\n'
            "print('true' if loops else 'false')\n"),
        'public_tests': ['4\n1 2 3 -1\n', '4\n1 2 3 1\n', '1\n0\n'],
        'hidden_tests': ['1\n-1\n', '2\n1 0\n', '2\n1 -1\n', '6\n1 2 3 4 5 2\n',
                         '4\n1 -1 3 2\n',                      # a loop exists, but link 0 never reaches it
                         '5\n0 1 2 3 4\n', '7\n3 0 1 2 6 4 5\n', _chain_input(_random_chain(60, 0.03)),
                         _CHAIN_LONG_END, _CHAIN_LONG_LOOP, _CHAIN_TAIL_THEN_LOOP, _CHAIN_SHUFFLED_END,
                         _CHAIN_SHUFFLED_LOOP],
    },

    # ------------------------------------------------------------ 2
    {
        'slug': 'invert-binary-tree',
        'title': 'Mirror the Tree',
        'difficulty': 'Easy',
        'pattern': 'Binary Tree',
        'est_minutes': 25,
        'levels': ['Intermediate', 'Advanced'],
        'companies': [],
        'placements': {'interview': (6, 2, 20), 'exam': (4, 2, 20)},
        'statement': (
            'A binary tree is written in level order: first the root, then the root\'s left and right children, '
            'then the children of those nodes, from left to right, one level after another. Where a node has no '
            'child, the word null is written in its place. Nothing is written for the children of a null, and '
            'nulls at the very end are left out.\n\n'
            'Mirror the tree, so that every node swaps its left and right child, and print the mirrored tree in '
            'the same format.'),
        'input_format': ('The first line contains M, the number of tokens.\n'
                         'The second line contains M tokens separated by spaces. Each token is an integer or the '
                         'word null. The first token is never null.'),
        'output_format': 'The mirrored tree in the same level-order format, tokens separated by single spaces, with trailing nulls removed.',
        'constraints': ['1 <= number of nodes <= 300', '-1000 <= each value <= 1000', '1 <= M <= 700'],
        'examples': [
            {'input': '7\n3 9 20 null null 15 7\n', 'output': '3 20 9 7 15\n',
             'explanation': 'Node 3 swaps 9 and 20, and node 20 swaps 15 and 7. Level by level the mirrored tree '
                            'reads 3, then 20 9, then 7 15, and the two trailing nulls are dropped.'},
            {'input': '2\n1 2\n', 'output': '1 null 2\n',
             'explanation': 'The left child 2 becomes the right child, so the left slot is null.'},
        ],
        'hints': [
            'Mirroring a tree means swapping the left and right child of every node. Start with the input: '
            'how do you turn the list of tokens into nodes that know their children?',
            'Read the tokens with a queue. Create the root and put it in the queue. For each node you take out of '
            'the queue, the next two tokens are its left and right child. A token that is not null becomes a new '
            'node that also goes into the queue.',
            'After building the tree, swap the two children of every node, in any order. To print it, walk the tree '
            'level by level with a queue again, writing null for a missing child, and then remove the nulls at the '
            'end of the list.',
        ],
        'discussion': [
            'Does the order in which you swap the nodes matter? What happens if you swap a node before or after '
            'swapping its children?',
            'The tree can be as deep as 300 nodes. How would a recursive solution behave on such a tree, and '
            'when would you prefer a queue or a stack?',
        ],
        'editorial': (
            'The work has three parts. First, build the tree from the level-order tokens with a queue: every '
            'non-null token becomes a node, and each node taken from the queue claims the next two tokens as '
            'its left and right child. Second, mirror the tree by swapping the two children of every node. '
            'Third, write the tree out with another queue, adding null for each missing child, and strip the '
            'nulls at the end.\n\n'
            'Swapping a node\'s children before or after swapping theirs gives the same result, because each '
            'swap touches only one node.\n\n'
            'Time: O(n). Space: O(n).'),
        'solution': (
            'import sys\n'
            'from collections import deque\n\n'
            'data = sys.stdin.read().split()\n'
            'm = int(data[0])\n'
            'tokens = data[1:1 + m]\n\n'
            'value, left, right = [], [], []\n\n\n'
            'def new_node(text):\n'
            '    value.append(int(text))\n'
            '    left.append(-1)\n'
            '    right.append(-1)\n'
            '    return len(value) - 1\n\n\n'
            'root = new_node(tokens[0])\n'
            'queue = deque([root])\n'
            'pos = 1\n'
            'while queue and pos < m:\n'
            '    node = queue.popleft()\n'
            '    for children in (left, right):          # the next two tokens: left child, then right child\n'
            '        if pos < m:\n'
            '            token = tokens[pos]\n'
            '            pos += 1\n'
            "            if token != 'null':\n"
            '                children[node] = new_node(token)\n'
            '                queue.append(children[node])\n\n'
            'for i in range(len(value)):                 # mirror: swap the two children of every node\n'
            '    left[i], right[i] = right[i], left[i]\n\n'
            'out = []\n'
            'queue = deque([root])\n'
            'while queue:\n'
            '    i = queue.popleft()\n'
            '    if i == -1:\n'
            "        out.append('null')\n"
            '        continue\n'
            '    out.append(str(value[i]))\n'
            '    queue.append(left[i])\n'
            '    queue.append(right[i])\n'
            "while out and out[-1] == 'null':\n"
            '    out.pop()\n'
            "print(' '.join(out))\n"),
        'public_tests': ['7\n3 9 20 null null 15 7\n', '2\n1 2\n', '5\n1 2 3 4 5\n'],
        'hidden_tests': ['1\n7\n', '3\n1 null 2\n', '7\n1 2 3 4 5 6 7\n', '5\n-5 -3 null -1 -9\n',
                         _TREE_SAME, _TREE_RANDOM_10, _TREE_RANDOM_60, _TREE_FULL_127, _TREE_RANDOM_300,
                         _TREE_LEFT_300, _TREE_RIGHT_300, _TREE_ZIGZAG_300],
    },
]
