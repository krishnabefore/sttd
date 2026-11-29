"""Article: Stack."""

ARTICLE = {
    'slug': 'stack',
    'title': 'Stack',
    'unit': 'Stacks and Queues',
    'summary': 'Last in, first out: how a stack works, and how it checks that brackets are balanced.',
    'level': 'Beginner',
    'minutes': 13,
    'blocks': [
        {'type': 'h2', 'text': 'What is a stack?'},
        {'type': 'p', 'text': 'A stack is a pile where you only touch the top. The last item you put on is the first '
                              'one you take off. This rule is called **LIFO**: last in, first out. A pile of plates '
                              'works the same way.'},
        {'type': 'diagram', 'text': (
            'push 5      push 8      push 2      pop -> 2    pop -> 8\n'
            '\n'
            '            |   |       | 2 | <-top |   |       |   |\n'
            '            |   |       | 8 |       | 8 | <-top |   |\n'
            '  | 5 |     | 5 |       | 5 |       | 5 |       | 5 | <-top\n'
            '  -----     -----       -----       -----       -----')},

        {'type': 'h2', 'text': 'The operations'},
        {'type': 'table', 'head': ['Operation', 'What it does', 'Time'], 'rows': [
            ['push(x)', 'Put x on top', 'O(1)'],
            ['pop()', 'Remove and return the top item', 'O(1)'],
            ['peek()', 'Look at the top item without removing it', 'O(1)'],
            ['is empty?', 'Check whether the stack has no items', 'O(1)'],
        ]},
        {'type': 'table', 'head': ['', 'Python', 'C++', 'Java', 'JavaScript'], 'rows': [
            ['Create', 'stack = []', 'stack<char> st;', 'Deque<Character> st = new ArrayDeque<>();', 'const st = [];'],
            ['Push', 'stack.append(x)', 'st.push(x);', 'st.push(x);', 'st.push(x);'],
            ['Pop', 'stack.pop()', 'st.top(); st.pop();', 'st.pop();', 'st.pop();'],
            ['Peek', 'stack[-1]', 'st.top()', 'st.peek()', 'st[st.length - 1]'],
        ]},
        {'type': 'warn', 'text': 'Popping from an empty stack is an error in every language. Always check that the stack '
                                 'is not empty first.'},

        {'type': 'h2', 'text': 'Example: reverse a string'},
        {'type': 'p', 'text': 'Push every character, then pop them all. They come out in the opposite order, so the '
                              'string is reversed.'},
        {'type': 'code', 'title': 'Reverse a string with a stack', 'input': 'hello\n', 'output': 'olleh\n', 'code': {
            'Python': (
                's = input().strip()\n'
                'stack = []\n'
                'for ch in s:\n'
                '    stack.append(ch)\n'
                'out = []\n'
                'while stack:\n'
                '    out.append(stack.pop())\n'
                'print("".join(out))\n'),
            'C++': (
                '#include <iostream>\n'
                '#include <stack>\n'
                '#include <string>\n'
                'using namespace std;\n'
                '\n'
                'int main() {\n'
                '    string s;\n'
                '    cin >> s;\n'
                '    stack<char> st;\n'
                '    for (char ch : s) st.push(ch);\n'
                '    string out;\n'
                '    while (!st.empty()) {\n'
                '        out += st.top();\n'
                '        st.pop();\n'
                '    }\n'
                '    cout << out << endl;\n'
                '    return 0;\n'
                '}\n'),
            'Java': (
                'import java.util.ArrayDeque;\n'
                'import java.util.Deque;\n'
                'import java.util.Scanner;\n'
                '\n'
                'public class Main {\n'
                '    public static void main(String[] args) {\n'
                '        Scanner sc = new Scanner(System.in);\n'
                '        String s = sc.next();\n'
                '        Deque<Character> st = new ArrayDeque<>();\n'
                '        for (char ch : s.toCharArray()) st.push(ch);\n'
                '        StringBuilder out = new StringBuilder();\n'
                '        while (!st.isEmpty()) out.append(st.pop());\n'
                '        System.out.println(out);\n'
                '    }\n'
                '}\n'),
            'JavaScript': (
                "const s = require('fs').readFileSync(0, 'utf8').trim();\n"
                'const stack = [];\n'
                'for (const ch of s) stack.push(ch);\n'
                "let out = '';\n"
                'while (stack.length > 0) out += stack.pop();\n'
                'console.log(out);\n'),
        }},

        {'type': 'h2', 'text': 'Example: balanced brackets'},
        {'type': 'p', 'text': 'A string of `()`, `[]` and `{}` is balanced when every bracket is closed by the right '
                              'kind, in the right order. The rule is simple with a stack:'},
        {'type': 'list', 'ordered': True, 'items': [
            'When you see an opening bracket, push it.',
            'When you see a closing bracket, the top of the stack must be its matching opener. Pop it. If the stack '
            'is empty or the top does not match, the string is not balanced.',
            'At the end, the stack must be empty. Anything left over was never closed.',
        ]},
        {'type': 'code', 'title': 'Balanced brackets', 'input': '{[()]}\n', 'output': 'YES\n', 'code': {
            'Python': (
                's = input().strip()\n'
                'pairs = {")": "(", "]": "[", "}": "{"}\n'
                'stack = []\n'
                'ok = True\n'
                'for ch in s:\n'
                '    if ch in "([{":\n'
                '        stack.append(ch)\n'
                '    elif ch in pairs:\n'
                '        if not stack or stack.pop() != pairs[ch]:\n'
                '            ok = False\n'
                '            break\n'
                'print("YES" if ok and not stack else "NO")\n'),
            'C++': (
                '#include <iostream>\n'
                '#include <stack>\n'
                '#include <string>\n'
                'using namespace std;\n'
                '\n'
                'int main() {\n'
                '    string s;\n'
                '    cin >> s;\n'
                '    stack<char> st;\n'
                '    bool ok = true;\n'
                '    for (char ch : s) {\n'
                "        if (ch == '(' || ch == '[' || ch == '{') {\n"
                '            st.push(ch);\n'
                '        } else {\n'
                "            char open = ch == ')' ? '(' : ch == ']' ? '[' : '{';\n"
                '            if (st.empty() || st.top() != open) { ok = false; break; }\n'
                '            st.pop();\n'
                '        }\n'
                '    }\n'
                '    cout << (ok && st.empty() ? "YES" : "NO") << endl;\n'
                '    return 0;\n'
                '}\n'),
            'Java': (
                'import java.util.ArrayDeque;\n'
                'import java.util.Deque;\n'
                'import java.util.Scanner;\n'
                '\n'
                'public class Main {\n'
                '    public static void main(String[] args) {\n'
                '        Scanner sc = new Scanner(System.in);\n'
                '        String s = sc.next();\n'
                '        Deque<Character> st = new ArrayDeque<>();\n'
                '        boolean ok = true;\n'
                '        for (char ch : s.toCharArray()) {\n'
                "            if (ch == '(' || ch == '[' || ch == '{') {\n"
                '                st.push(ch);\n'
                '            } else {\n'
                "                char open = ch == ')' ? '(' : ch == ']' ? '[' : '{';\n"
                '                if (st.isEmpty() || st.peek() != open) { ok = false; break; }\n'
                '                st.pop();\n'
                '            }\n'
                '        }\n'
                '        System.out.println(ok && st.isEmpty() ? "YES" : "NO");\n'
                '    }\n'
                '}\n'),
            'JavaScript': (
                "const s = require('fs').readFileSync(0, 'utf8').trim();\n"
                "const pairs = { ')': '(', ']': '[', '}': '{' };\n"
                'const stack = [];\n'
                'let ok = true;\n'
                'for (const ch of s) {\n'
                "  if ('([{'.includes(ch)) {\n"
                '    stack.push(ch);\n'
                '  } else if (ch in pairs) {\n'
                '    if (stack.length === 0 || stack.pop() !== pairs[ch]) { ok = false; break; }\n'
                '  }\n'
                '}\n'
                "console.log(ok && stack.length === 0 ? 'YES' : 'NO');\n"),
        }},

        {'type': 'h2', 'text': 'Dry run: {[()]}'},
        {'type': 'table', 'head': ['Character', 'Action', 'Stack afterwards (bottom to top)'], 'rows': [
            ['{', 'push', '{'],
            ['[', 'push', '{ ['],
            ['(', 'push', '{ [ ('],
            [')', 'top is (, matches, pop', '{ ['],
            [']', 'top is [, matches, pop', '{'],
            ['}', 'top is {, matches, pop', '(empty)'],
        ]},
        {'type': 'p', 'text': 'The stack is empty at the end, so the string is balanced. Try `([)]`: when `)` arrives, '
                              'the top is `[`, which does not match, so the answer is NO.'},

        {'type': 'h2', 'text': 'Where stacks show up'},
        {'type': 'list', 'items': [
            'The **call stack** that makes recursion work (see the recursion article).',
            'The undo button in an editor, and the back button in a browser.',
            'Checking brackets, and evaluating expressions like `3 4 + 2 *`.',
            'Depth-first search, which you can write with a stack instead of recursion.',
        ]},

        {'type': 'h2', 'text': 'Common mistakes'},
        {'type': 'list', 'items': [
            '**Popping an empty stack.** Check for empty before `pop` or `peek`.',
            '**Forgetting the final check.** `((` never fails inside the loop, but the stack is not empty at the end.',
            '**Using a list as a queue.** A stack uses one end. Taking items from the other end is a queue, which is a '
            'different structure.',
        ]},
        {'type': 'p', 'text': 'Every stack operation is O(1). A single pass over a string of length n with a stack takes '
                              'O(n) time and up to O(n) space.'},
    ],
    'takeaways': [
        'A stack is last in, first out. You only push, pop and peek at the top, each in O(1).',
        'Reversal and matching problems are natural fits for a stack.',
        'For balanced brackets: push openers, match and pop on closers, and require an empty stack at the end.',
        'Never pop from an empty stack.',
    ],
    'practice': ['valid-parentheses'],
}