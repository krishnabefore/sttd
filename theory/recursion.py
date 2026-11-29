"""Article: Recursion."""

ARTICLE = {
    'slug': 'recursion',
    'title': 'Recursion',
    'unit': 'Recursion',
    'summary': 'Solve a problem by solving a smaller copy of it, and learn how to trace the calls by hand.',
    'level': 'Beginner',
    'minutes': 14,
    'blocks': [
        {'type': 'h2', 'text': 'What is recursion?'},
        {'type': 'p', 'text': 'A function is **recursive** when it calls itself. Each call works on a smaller version '
                              'of the same problem, until the problem is so small that the answer is obvious.'},
        {'type': 'p', 'text': 'Think of looking up a word in a dictionary where the definition uses another word. You '
                              'look up that word too, and keep going until you reach a word you already know.'},

        {'type': 'h2', 'text': 'The two parts of every recursive function'},
        {'type': 'table', 'head': ['Part', 'What it does', 'If you forget it'], 'rows': [
            ['Base case', 'Returns the answer directly for the smallest input', 'The function never stops (stack overflow)'],
            ['Recursive case', 'Calls itself on a smaller input and combines the result', 'The function does not solve the problem'],
        ]},
        {'type': 'note', 'text': 'Always write the base case first. Then check that every recursive call moves '
                                 'closer to it.'},

        {'type': 'h2', 'text': 'Example: factorial'},
        {'type': 'p', 'text': 'The factorial of n, written n!, is 1 x 2 x ... x n. It has a natural recursive form: '
                              '`n! = n x (n - 1)!`, and `1! = 1`. The second fact is the base case.'},
        {'type': 'code', 'title': 'Factorial of N', 'input': '5\n', 'output': '120\n', 'code': {
            'Python': (
                'def factorial(n):\n'
                '    if n <= 1:            # base case\n'
                '        return 1\n'
                '    return n * factorial(n - 1)   # recursive case\n'
                '\n'
                'n = int(input())\n'
                'print(factorial(n))\n'),
            'C++': (
                '#include <iostream>\n'
                'using namespace std;\n'
                '\n'
                'long long factorial(int n) {\n'
                '    if (n <= 1) return 1;              // base case\n'
                '    return n * factorial(n - 1);       // recursive case\n'
                '}\n'
                '\n'
                'int main() {\n'
                '    int n;\n'
                '    cin >> n;\n'
                '    cout << factorial(n) << endl;\n'
                '    return 0;\n'
                '}\n'),
            'Java': (
                'import java.util.Scanner;\n'
                '\n'
                'public class Main {\n'
                '    static long factorial(int n) {\n'
                '        if (n <= 1) return 1;              // base case\n'
                '        return n * factorial(n - 1);       // recursive case\n'
                '    }\n'
                '\n'
                '    public static void main(String[] args) {\n'
                '        Scanner sc = new Scanner(System.in);\n'
                '        int n = sc.nextInt();\n'
                '        System.out.println(factorial(n));\n'
                '    }\n'
                '}\n'),
            'JavaScript': (
                'function factorial(n) {\n'
                '  if (n <= 1) return 1;              // base case\n'
                '  return n * factorial(n - 1);       // recursive case\n'
                '}\n'
                '\n'
                "const n = parseInt(require('fs').readFileSync(0, 'utf8').trim());\n"
                'console.log(factorial(n));\n'),
        }},

        {'type': 'h2', 'text': 'The call stack'},
        {'type': 'p', 'text': 'Each call waits for the call below it to finish. The program remembers the waiting calls '
                              'in the **call stack**. Here is `factorial(4)` going down to the base case and then '
                              'coming back up with the answers.'},
        {'type': 'diagram', 'text': (
            'factorial(4)\n'
            '  = 4 * factorial(3)\n'
            '        = 3 * factorial(2)\n'
            '              = 2 * factorial(1)\n'
            '                    = 1            <- base case, start returning\n'
            '              = 2 * 1  = 2\n'
            '        = 3 * 2  = 6\n'
            '  = 4 * 6  = 24')},

        {'type': 'h2', 'text': 'Example: sum of the digits'},
        {'type': 'p', 'text': 'In the loops article we took digits off a number with `%` and integer division. The same '
                              'idea is recursive: the digit sum of n is its last digit plus the digit sum of the '
                              'rest. A number below 10 is its own digit sum, which is the base case.'},
        {'type': 'code', 'title': 'Sum of digits, recursively', 'input': '90817\n', 'output': '25\n', 'code': {
            'Python': (
                'def digit_sum(n):\n'
                '    if n < 10:                      # base case: one digit\n'
                '        return n\n'
                '    return n % 10 + digit_sum(n // 10)\n'
                '\n'
                'n = int(input())\n'
                'print(digit_sum(n))\n'),
            'C++': (
                '#include <iostream>\n'
                'using namespace std;\n'
                '\n'
                'int digitSum(long long n) {\n'
                '    if (n < 10) return (int)n;          // base case: one digit\n'
                '    return (int)(n % 10) + digitSum(n / 10);\n'
                '}\n'
                '\n'
                'int main() {\n'
                '    long long n;\n'
                '    cin >> n;\n'
                '    cout << digitSum(n) << endl;\n'
                '    return 0;\n'
                '}\n'),
            'Java': (
                'import java.util.Scanner;\n'
                '\n'
                'public class Main {\n'
                '    static int digitSum(long n) {\n'
                '        if (n < 10) return (int) n;          // base case: one digit\n'
                '        return (int) (n % 10) + digitSum(n / 10);\n'
                '    }\n'
                '\n'
                '    public static void main(String[] args) {\n'
                '        Scanner sc = new Scanner(System.in);\n'
                '        long n = sc.nextLong();\n'
                '        System.out.println(digitSum(n));\n'
                '    }\n'
                '}\n'),
            'JavaScript': (
                'function digitSum(n) {\n'
                '  if (n < 10) return n;                 // base case: one digit\n'
                '  return (n % 10) + digitSum(Math.floor(n / 10));\n'
                '}\n'
                '\n'
                "const n = parseInt(require('fs').readFileSync(0, 'utf8').trim());\n"
                'console.log(digitSum(n));\n'),
        }},
        {'type': 'table', 'head': ['Call', 'Last digit', 'Rest', 'Returns'], 'rows': [
            ['digit_sum(90817)', '7', '9081', '7 + digit_sum(9081)'],
            ['digit_sum(9081)', '1', '908', '1 + digit_sum(908)'],
            ['digit_sum(908)', '8', '90', '8 + digit_sum(90)'],
            ['digit_sum(90)', '0', '9', '0 + digit_sum(9)'],
            ['digit_sum(9)', '-', '-', '9 (base case)'],
        ], 'caption': 'Going back up: 9, then 0 + 9 = 9, then 8 + 9 = 17, then 1 + 17 = 18, then 7 + 18 = 25.'},

        {'type': 'h2', 'text': 'Common mistakes'},
        {'type': 'list', 'items': [
            '**No base case, or one that is never reached.** `factorial(-3)` with the check `n == 1` never stops.',
            '**Not shrinking the input.** Calling `factorial(n)` from inside `factorial(n)` loops forever.',
            '**Too deep.** Python stops at about 1000 nested calls by default. For very deep problems, use a loop.',
            '**Repeated work.** A naive recursive Fibonacci recomputes the same values again and again. '
            'Storing results is called memoization, and it comes later in the course.',
        ]},

        {'type': 'h2', 'text': 'Recursion or a loop?'},
        {'type': 'p', 'text': 'Anything you can do with recursion you can do with a loop, and the other way round. Choose '
                              'recursion when the problem is naturally made of smaller copies of itself, such as trees, '
                              'nested structures and backtracking. Choose a loop when the steps are simple and the '
                              'repeat count is large.'},
        {'type': 'p', 'text': 'Both versions of factorial take O(n) time. The recursive one also uses O(n) space for the '
                              'call stack, while the loop uses O(1).'},
    ],
    'takeaways': [
        'A recursive function has a base case that stops it and a recursive case that shrinks the problem.',
        'Write the base case first, and check that every call moves toward it.',
        'Trace recursion by writing out the calls going down and the answers coming back up.',
        'Each pending call costs stack space, so deep recursion can overflow.',
    ],
    'practice': ['factorial-recursive', 'sum-of-digits'],
}