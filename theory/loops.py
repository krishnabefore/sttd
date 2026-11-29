"""Article: Loops and Digit Extraction."""

ARTICLE = {
    'slug': 'loops-and-digits',
    'title': 'Loops and Digit Extraction',
    'unit': 'Loops',
    'summary': 'Repeat work with for and while loops, and take numbers apart with % and integer division.',
    'level': 'Beginner',
    'minutes': 12,
    'blocks': [
        {'type': 'h2', 'text': 'Why we need loops'},
        {'type': 'p', 'text': 'A loop repeats a block of code. Without loops, printing the numbers from 1 to 1000 '
                              'would take 1000 lines. With a loop it takes three.'},

        {'type': 'h2', 'text': 'for and while'},
        {'type': 'p', 'text': 'Use a `for` loop when you know how many times to repeat. Use a `while` loop when you '
                              'repeat until a condition stops being true.'},
        {'type': 'table', 'head': ['', 'for loop', 'while loop'], 'rows': [
            ['Best when', 'The number of repeats is known', 'You stop when something changes'],
            ['Typical use', 'Go through 1 to N, or through a list', 'Keep dividing, or keep reading until the input ends'],
            ['Main danger', 'Off-by-one at the start or the end', 'Forgetting to change the condition (an infinite loop)'],
        ]},

        {'type': 'h2', 'text': 'Example: the sum of 1 to N'},
        {'type': 'p', 'text': 'The loop below adds every number from 1 to N into a running total. The variable `total` '
                              'starts at 0 and grows on each pass.'},
        {'type': 'code', 'title': 'Sum of 1 to N', 'input': '5\n', 'output': '15\n', 'code': {
            'Python': (
                'n = int(input())\n'
                'total = 0\n'
                'for i in range(1, n + 1):\n'
                '    total += i\n'
                'print(total)\n'),
            'C++': (
                '#include <iostream>\n'
                'using namespace std;\n'
                '\n'
                'int main() {\n'
                '    int n;\n'
                '    cin >> n;\n'
                '    long long total = 0;\n'
                '    for (int i = 1; i <= n; i++) {\n'
                '        total += i;\n'
                '    }\n'
                '    cout << total << endl;\n'
                '    return 0;\n'
                '}\n'),
            'Java': (
                'import java.util.Scanner;\n'
                '\n'
                'public class Main {\n'
                '    public static void main(String[] args) {\n'
                '        Scanner sc = new Scanner(System.in);\n'
                '        int n = sc.nextInt();\n'
                '        long total = 0;\n'
                '        for (int i = 1; i <= n; i++) {\n'
                '            total += i;\n'
                '        }\n'
                '        System.out.println(total);\n'
                '    }\n'
                '}\n'),
            'JavaScript': (
                "const n = parseInt(require('fs').readFileSync(0, 'utf8').trim());\n"
                'let total = 0;\n'
                'for (let i = 1; i <= n; i++) {\n'
                '  total += i;\n'
                '}\n'
                'console.log(total);\n'),
        }},
        {'type': 'note', 'text': 'In Python, `range(1, n + 1)` stops just before `n + 1`, so it includes `n`. '
                                 'In C++, Java and JavaScript the same loop is written with `i <= n`.'},

        {'type': 'h2', 'text': 'Taking a number apart'},
        {'type': 'p', 'text': 'Two operations let you peel the digits off a number one at a time. The remainder '
                              '`n % 10` is the last digit, and dividing by 10 and throwing away the fraction removes it.'},
        {'type': 'table', 'head': ['Goal', 'Python', 'C++ and Java', 'JavaScript'], 'rows': [
            ['Last digit of n', 'n % 10', 'n % 10', 'n % 10'],
            ['Remove the last digit', 'n // 10', 'n / 10 (with int or long)', 'Math.floor(n / 10)'],
        ]},
        {'type': 'p', 'text': 'For example, 90817 % 10 is 7 and 90817 // 10 is 9081. Repeating this walks through the '
                              'digits 7, 1, 8, 0, 9 and ends at 0.'},

        {'type': 'h2', 'text': 'Example: count the digits'},
        {'type': 'p', 'text': 'We start the count at 1, because even the number 0 has one digit. Each time at least '
                              'two digits are left, we cut one off and count it.'},
        {'type': 'code', 'title': 'Count the digits of N', 'input': '90817\n', 'output': '5\n', 'code': {
            'Python': (
                'n = int(input())\n'
                'count = 1              # even 0 has one digit\n'
                'while n >= 10:\n'
                '    n //= 10          # cut off the last digit\n'
                '    count += 1\n'
                'print(count)\n'),
            'C++': (
                '#include <iostream>\n'
                'using namespace std;\n'
                '\n'
                'int main() {\n'
                '    int n;\n'
                '    cin >> n;\n'
                '    int count = 1;     // even 0 has one digit\n'
                '    while (n >= 10) {\n'
                '        n /= 10;       // cut off the last digit\n'
                '        count++;\n'
                '    }\n'
                '    cout << count << endl;\n'
                '    return 0;\n'
                '}\n'),
            'Java': (
                'import java.util.Scanner;\n'
                '\n'
                'public class Main {\n'
                '    public static void main(String[] args) {\n'
                '        Scanner sc = new Scanner(System.in);\n'
                '        int n = sc.nextInt();\n'
                '        int count = 1;     // even 0 has one digit\n'
                '        while (n >= 10) {\n'
                '            n /= 10;       // cut off the last digit\n'
                '            count++;\n'
                '        }\n'
                '        System.out.println(count);\n'
                '    }\n'
                '}\n'),
            'JavaScript': (
                "let n = parseInt(require('fs').readFileSync(0, 'utf8').trim());\n"
                'let count = 1;           // even 0 has one digit\n'
                'while (n >= 10) {\n'
                '  n = Math.floor(n / 10); // cut off the last digit\n'
                '  count++;\n'
                '}\n'
                'console.log(count);\n'),
        }},

        {'type': 'h2', 'text': 'Dry run: trace it by hand'},
        {'type': 'p', 'text': 'A dry run means following the program on paper, one step at a time, and writing down '
                              'every variable. Here is the digit-counting loop for n = 90817.'},
        {'type': 'table', 'head': ['After', 'n', 'count', 'Does the loop continue?'], 'rows': [
            ['before the loop', '90817', '1', 'yes (90817 >= 10)'],
            ['pass 1', '9081', '2', 'yes'],
            ['pass 2', '908', '3', 'yes'],
            ['pass 3', '90', '4', 'yes'],
            ['pass 4', '9', '5', 'no (9 < 10)'],
        ]},
        {'type': 'p', 'text': 'The loop stops with count = 5, and 90817 does have five digits.'},

        {'type': 'h2', 'text': 'Common mistakes'},
        {'type': 'list', 'items': [
            '**Off-by-one.** `range(1, n)` in Python stops at `n - 1`. Check the first and the last value your loop uses.',
            '**Infinite loop.** A `while` loop must change something that its condition depends on.',
            '**Overflow.** The sum of 1 to 100000 is 5,000,050,000, which does not fit in a 32-bit `int`. Use `long long` '
            'in C++ or `long` in Java when a total can grow large. Python integers never overflow.',
            '**Wrong division.** In Python, `/` gives a decimal number. Use `//` to cut off a digit.',
        ]},

        {'type': 'h2', 'text': 'How fast is it?'},
        {'type': 'p', 'text': 'A loop that runs N times does O(N) work. The digit loop runs once per digit, so for a '
                              'number N it takes about log10(N) steps. That is why it stays fast even for very large numbers.'},
    ],
    'takeaways': [
        'Use `for` when you know the number of repeats and `while` when you repeat until a condition changes.',
        '`n % 10` is the last digit. `n // 10` removes it (`Math.floor(n / 10)` in JavaScript).',
        'Dry-run a loop on paper: check the first pass, the last pass and the stopping condition.',
        'Watch for off-by-one errors, infinite loops and integer overflow.',
    ],
    'practice': ['fizzbuzz', 'sum-of-digits'],
}