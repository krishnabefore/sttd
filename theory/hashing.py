"""Article: Hash Maps and Sets."""

ARTICLE = {
    'slug': 'hash-maps-and-sets',
    'title': 'Hash Maps and Sets',
    'unit': 'Hashing',
    'summary': 'Find, count and look up items in constant time on average, and use it to speed up Two Sum.',
    'level': 'Beginner',
    'minutes': 15,
    'blocks': [
        {'type': 'h2', 'text': 'The problem with searching'},
        {'type': 'p', 'text': 'Suppose you have a list of N numbers and you keep asking "is 42 in the list?". Checking '
                              'the list from the start takes up to N steps every time. A **hash table** answers the same '
                              'question in about one step, however big the list is.'},

        {'type': 'h2', 'text': 'How a hash table works'},
        {'type': 'p', 'text': 'A hash table keeps items in an array of buckets. A **hash function** turns each key into a '
                              'bucket number. To look a key up, we compute its bucket number and look only there.'},
        {'type': 'diagram', 'text': (
            'key "apple"  --hash-->  bucket 3   [ apple -> 5 ]\n'
            'key "mango"  --hash-->  bucket 0   [ mango -> 2 ]\n'
            'key "plum"   --hash-->  bucket 3   [ apple -> 5 ] [ plum -> 9 ]   <- collision, same bucket')},
        {'type': 'p', 'text': 'When two keys land in the same bucket it is called a **collision**. The bucket then holds '
                              'a short list and we check each item in it. With a good hash function these lists stay '
                              'tiny, so a lookup is O(1) on average.'},

        {'type': 'h2', 'text': 'The two tools'},
        {'type': 'table', 'head': ['Tool', 'Stores', 'Use it to', 'Python', 'C++', 'Java', 'JavaScript'], 'rows': [
            ['Set', 'Keys only', 'Ask "have I seen this?"', 'set()', 'unordered_set', 'HashSet', 'Set'],
            ['Map', 'Key and value', 'Count things, or find a value by key', 'dict', 'unordered_map', 'HashMap', 'Map'],
        ]},
        {'type': 'table', 'head': ['Operation', 'Average time'], 'rows': [
            ['Insert a key', 'O(1)'],
            ['Check whether a key exists', 'O(1)'],
            ['Delete a key', 'O(1)'],
            ['Go through all keys', 'O(n), and the order is not guaranteed'],
        ]},

        {'type': 'h2', 'text': 'Example: is there a duplicate?'},
        {'type': 'p', 'text': 'Read the numbers one by one. Before adding a number to a set, check whether it is already '
                              'there. If it is, we have found a duplicate. Doing the same with two nested loops would '
                              'take O(n squared) time.'},
        {'type': 'code', 'title': 'Detect a duplicate', 'input': '5\n3 1 4 1 5\n', 'output': 'YES\n', 'code': {
            'Python': (
                'n = int(input())\n'
                'nums = list(map(int, input().split()))\n'
                'seen = set()\n'
                'found = False\n'
                'for x in nums:\n'
                '    if x in seen:\n'
                '        found = True\n'
                '        break\n'
                '    seen.add(x)\n'
                'print("YES" if found else "NO")\n'),
            'C++': (
                '#include <iostream>\n'
                '#include <unordered_set>\n'
                'using namespace std;\n'
                '\n'
                'int main() {\n'
                '    int n;\n'
                '    cin >> n;\n'
                '    unordered_set<int> seen;\n'
                '    bool found = false;\n'
                '    for (int i = 0; i < n; i++) {\n'
                '        int x;\n'
                '        cin >> x;\n'
                '        if (seen.count(x)) found = true;\n'
                '        seen.insert(x);\n'
                '    }\n'
                '    cout << (found ? "YES" : "NO") << endl;\n'
                '    return 0;\n'
                '}\n'),
            'Java': (
                'import java.util.HashSet;\n'
                'import java.util.Scanner;\n'
                'import java.util.Set;\n'
                '\n'
                'public class Main {\n'
                '    public static void main(String[] args) {\n'
                '        Scanner sc = new Scanner(System.in);\n'
                '        int n = sc.nextInt();\n'
                '        Set<Integer> seen = new HashSet<>();\n'
                '        boolean found = false;\n'
                '        for (int i = 0; i < n; i++) {\n'
                '            int x = sc.nextInt();\n'
                '            if (seen.contains(x)) found = true;\n'
                '            seen.add(x);\n'
                '        }\n'
                '        System.out.println(found ? "YES" : "NO");\n'
                '    }\n'
                '}\n'),
            'JavaScript': (
                "const t = require('fs').readFileSync(0, 'utf8').split(/\\s+/).filter(Boolean).map(Number);\n"
                'const n = t[0];\n'
                'const seen = new Set();\n'
                'let found = false;\n'
                'for (let i = 1; i <= n; i++) {\n'
                '  if (seen.has(t[i])) found = true;\n'
                '  seen.add(t[i]);\n'
                '}\n'
                "console.log(found ? 'YES' : 'NO');\n"),
        }},

        {'type': 'h2', 'text': 'Example: Two Sum with a map'},
        {'type': 'p', 'text': 'Given numbers and a target, find the positions of two numbers that add up to the target. '
                              'For each number x, the partner we need is `target - x`. The map remembers every number we '
                              'have passed, together with its position, so we can ask for the partner in one step.'},
        {'type': 'code', 'title': 'Two Sum', 'input': '4\n2 7 11 15\n9\n', 'output': '0 1\n', 'code': {
            'Python': (
                'n = int(input())\n'
                'nums = list(map(int, input().split()))\n'
                'target = int(input())\n'
                'seen = {}                      # value -> position\n'
                'for i, x in enumerate(nums):\n'
                '    need = target - x\n'
                '    if need in seen:\n'
                '        print(seen[need], i)\n'
                '        break\n'
                '    seen[x] = i\n'),
            'C++': (
                '#include <iostream>\n'
                '#include <unordered_map>\n'
                '#include <vector>\n'
                'using namespace std;\n'
                '\n'
                'int main() {\n'
                '    int n, target;\n'
                '    cin >> n;\n'
                '    vector<int> nums(n);\n'
                '    for (int i = 0; i < n; i++) cin >> nums[i];\n'
                '    cin >> target;\n'
                '    unordered_map<int, int> seen;      // value -> position\n'
                '    for (int i = 0; i < n; i++) {\n'
                '        int need = target - nums[i];\n'
                '        if (seen.count(need)) {\n'
                '            cout << seen[need] << " " << i << endl;\n'
                '            break;\n'
                '        }\n'
                '        seen[nums[i]] = i;\n'
                '    }\n'
                '    return 0;\n'
                '}\n'),
            'Java': (
                'import java.util.HashMap;\n'
                'import java.util.Map;\n'
                'import java.util.Scanner;\n'
                '\n'
                'public class Main {\n'
                '    public static void main(String[] args) {\n'
                '        Scanner sc = new Scanner(System.in);\n'
                '        int n = sc.nextInt();\n'
                '        int[] nums = new int[n];\n'
                '        for (int i = 0; i < n; i++) nums[i] = sc.nextInt();\n'
                '        int target = sc.nextInt();\n'
                '        Map<Integer, Integer> seen = new HashMap<>();   // value -> position\n'
                '        for (int i = 0; i < n; i++) {\n'
                '            int need = target - nums[i];\n'
                '            if (seen.containsKey(need)) {\n'
                '                System.out.println(seen.get(need) + " " + i);\n'
                '                break;\n'
                '            }\n'
                '            seen.put(nums[i], i);\n'
                '        }\n'
                '    }\n'
                '}\n'),
            'JavaScript': (
                "const t = require('fs').readFileSync(0, 'utf8').split(/\\s+/).filter(Boolean).map(Number);\n"
                'const n = t[0];\n'
                'const nums = t.slice(1, 1 + n);\n'
                'const target = t[1 + n];\n'
                'const seen = new Map();            // value -> position\n'
                'for (let i = 0; i < n; i++) {\n'
                '  const need = target - nums[i];\n'
                '  if (seen.has(need)) {\n'
                "    console.log(seen.get(need) + ' ' + i);\n"
                '    break;\n'
                '  }\n'
                '  seen.set(nums[i], i);\n'
                '}\n'),
        }},

        {'type': 'h2', 'text': 'Dry run: Two Sum'},
        {'type': 'p', 'text': 'Numbers 2, 7, 11, 15 and target 9.'},
        {'type': 'table', 'head': ['i', 'x', 'need = 9 - x', 'In the map?', 'Map afterwards'], 'rows': [
            ['0', '2', '7', 'no', '{2: 0}'],
            ['1', '7', '2', 'yes, at position 0', 'stop and print 0 1'],
        ]},
        {'type': 'p', 'text': 'We looked at each number once, so the time is O(n). The map can hold n numbers, so the '
                              'space is O(n). That is the usual trade: more memory for less time.'},

        {'type': 'h2', 'text': 'Common mistakes'},
        {'type': 'list', 'items': [
            '**Adding before checking.** In Two Sum, add `x` to the map after looking for its partner, or a number can '
            'pair with itself.',
            '**Relying on order.** A set or map does not promise any order. Sort the keys when the output must be ordered.',
            '**Missing keys.** Reading a missing key from a Python `dict` raises an error. Test with `in`, or use '
            '`d.get(key, 0)`.',
            '**Unhashable keys.** A Python list cannot be a key. Use a tuple instead.',
        ]},

        {'type': 'h2', 'text': 'When to reach for a hash table'},
        {'type': 'list', 'items': [
            'Have I seen this before? Use a set.',
            'How many times does each item appear? Use a map from item to count.',
            'What is the partner, position or label of this key? Use a map from key to value.',
        ]},
        {'type': 'warn', 'text': 'Worst case, when many keys collide, a lookup can take O(n). In practice and in '
                                 'interviews, treat lookups as O(1) on average.'},
    ],
    'takeaways': [
        'A hash table finds a key in O(1) on average by turning the key into a bucket number.',
        'Use a set to ask "seen before?" and a map to store a value for each key.',
        'Two Sum drops from O(n squared) to O(n) when a map remembers the numbers already passed.',
        'Hash tables spend memory to save time, and they do not keep order.',
    ],
    'practice': ['two-sum'],
}