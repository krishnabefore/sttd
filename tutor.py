"""The CogniPath tutor: a rule-based coach that reads a judge result and answers with questions, not solutions.

coach(problem, language, code, result, tries) returns None when there is nothing to say, otherwise
  {'tone': 'help' | 'good', 'headline': str, 'observations': [str], 'questions': [str], 'next': str}

It never shows the reference solution, a hidden test, or a hidden expected output. Everything it says comes
from what the learner can already see: the error text, an example they failed, their own code, and the
problem's constraints. The rules are plain Python so they are easy to read, test and extend.

`problem` is a dict with 'pattern', 'constraints_text' and optionally 'hint_count'.
`result` is either a judge.judge() verdict or a judge.run_custom() result.
`tries` is how many unsuccessful attempts the learner has made in this browser session."""
import re

MAX_QUESTIONS = 3
RUN_STATUS = {'compile_error': 'Compilation Error', 'runtime_error': 'Runtime Error', 'timeout': 'Time Limit Exceeded',
              'memory': 'Memory Limit Exceeded', 'output_limit': 'Output Limit Exceeded'}

PATTERN_IDEAS = {
    'Hash Map': 'Which question does your code ask again and again? Could a lookup table answer it at once?',
    'Hash Set': 'Do you need to remember what you have already seen? What is the cheapest way to check whether you have seen something before?',
    'Hash Map + Sorting': 'Which things should count as "the same" here? What could you turn each item into so that equal things look equal?',
    'Arrays': 'Draw the array on paper and move through it with your finger. What do you need to remember as you go?',
    'Strings': 'Treat the string as a list of characters. What do you need to know about the characters seen so far?',
    'Two Pointers': 'Where could two markers start, and what tells you which one to move?',
    'Sliding Window': 'What does the stretch between your two markers have to satisfy, and what changes when you move one end?',
    'Binary Search': 'What question can you ask about the middle item that tells you which half to throw away?',
    'Stack': 'Which item do you need to look at first: the newest one or the oldest one?',
    'Monotonic Stack': 'Which earlier items can never be the answer once a newer item arrives?',
    'Dynamic Programming': 'What small version of this problem can you already answer, and how does the next answer use it?',
    'Kadane / DP': 'At each position, is it better to extend what you had or to start fresh?',
    'Recursion': 'What is the smallest input you can answer directly, and how does a bigger input reduce to a smaller one?',
    'Graph Traversal (BFS/DFS)': 'How do you avoid visiting the same place twice, and what do you do at each place?',
    'Sorting': 'What becomes easy once the items are in order?',
    'Linked List': 'On paper, draw the arrows. Which arrow do you change first, and what could you lose by changing it?',
    'Binary Tree': 'What would you do for a tree with a single node? How does a bigger tree reduce to its children?',
    'Loops': 'Write out the first three passes of your loop by hand. What does each variable hold?',
    'Loops & Conditions': 'Write out the first three passes of your loop by hand. Which branch runs each time?',
    'Loops & Math': 'Write out the first three passes of your loop by hand. What does each variable hold?',
}


# ---------------------------------------------------------------- small helpers

def _numbers(text):
    """All the numbers in a constraints text, understanding 10^5 and '2 * 10^5'."""
    text = text or ''
    found = [int(a) ** int(b) for a, b in re.findall(r'(\d+)\s*\^\s*(\d+)', text) if int(b) <= 18]
    text = re.sub(r'\d+\s*\^\s*\d+', ' ', text)
    found += [int(x) for x in re.findall(r'\d+', text.replace(',', '')) if len(x) <= 18]
    return found


def biggest_limit(constraints_text):
    """The largest number the constraints mention (about how big the input can get), or 0."""
    nums = _numbers(constraints_text)
    return max(nums) if nums else 0


def line_number(language, text):
    """The first line number mentioned in a compiler or interpreter message, or None."""
    patterns = {
        'Python': r'line (\d+)',
        'C++': r':(\d+):\d+:\s*(?:fatal )?error',
        'Java': r'\.java:(\d+):',
        'JavaScript': r':(\d+)\s*\n',
    }
    m = re.search(patterns.get(language, r'line (\d+)'), text or '')
    return int(m.group(1)) if m else None


def has_nested_loop(language, code):
    """A rough check: is there a for/while loop inside another one? (A hint, not a proof.)"""
    lines = [ln for ln in (code or '').replace('\t', '    ').split('\n') if ln.strip()]
    loop = re.compile(r'^\s*(?:\}\s*)?(for|while)\b')
    if language == 'Python':
        stack = []                                   # indentation of the loops we are inside
        for ln in lines:
            indent = len(ln) - len(ln.lstrip())
            while stack and indent <= stack[-1]:
                stack.pop()
            if loop.match(ln):
                if stack:
                    return True
                stack.append(indent)
        return False
    depth, stack = 0, []                             # brace depth at which each open loop started
    for ln in lines:
        code_part = re.sub(r'//.*$', '', ln)
        if loop.match(code_part) or re.search(r'[;{)]\s*(for|while)\s*\(', code_part):
            if stack:
                return True
            if '{' in code_part:
                stack.append(depth)
        depth += code_part.count('{') - code_part.count('}')
        while stack and depth <= stack[-1]:
            stack.pop()
    return False


def _first_failed(result):
    for c in result.get('cases') or []:
        if c.get('status') == 'failed':
            return c
    return None


def _next_step(tries, hint_count):
    if tries <= 1:
        return 'Take one more careful look at the statement and the example before you change anything.'
    if tries <= 3:
        if hint_count:
            return 'Stuck for a while? Open the Hints tab and read hint 1 only. It is meant to nudge, not to solve.'
        return 'Try explaining your idea out loud, line by line. The step that is hard to explain is often the bug.'
    return ('You have tried several times, which is how learning happens. Read the Discussion tab, and when you '
            'are ready use the Hints. The Editorial is there too, and looking at it is not cheating.')


def _result(tone, headline, observations, questions, nxt):
    return {'tone': tone, 'headline': headline, 'observations': observations[:3],
            'questions': questions[:MAX_QUESTIONS], 'next': nxt}


# ---------------------------------------------------------------- compile errors

COMPILE_RULES = [
    # (language or None, regex, observation, question)
    ('Python', r'IndentationError|unexpected indent|unindent',
     'Python found lines that are indented differently from what it expected.',
     'Do the lines inside each if, for, while or def start with the same number of spaces?'),
    ('Python', r'SyntaxError: (?:expected|invalid syntax).*|SyntaxError',
     'Python could not read a line as valid code.',
     'Look at the line it points to and the line just above it. Is there a missing colon, bracket or quote?'),
    ('Python', r'NameError',
     'You used a name Python does not know yet.',
     'Is the name spelled exactly the same everywhere, and is it created before the line that uses it?'),
    ('C++', r"was not declared|not declared in this scope|'cin'|'cout'|'vector'|'string'",
     'The compiler does not know one of the names you used.',
     'Did you include the header that provides it, and write `using namespace std;` or `std::`?'),
    ('C++', r"expected ';'|expected '\)'|expected '\}'|expected primary-expression",
     'The compiler expected a symbol that is missing.',
     'Look at the line it points to and the one before it. Is a semicolon or bracket missing?'),
    ('Java', r'class .* is public, should be declared|should be declared in a file named',
     'The class name does not match what the judge expects.',
     'Is the class called `Main`?'),
    ('Java', r'cannot find symbol',
     'Java does not know one of the names you used.',
     'Is it spelled and capitalised exactly the same, imported if needed, and declared before you use it?'),
    ('Java', r"';' expected|\) expected|illegal start of expression|reached end of file",
     'A bracket or semicolon is missing or in the wrong place.',
     'Do your { } and ( ) pairs match up? Is there a semicolon at the end of the statement before the error line?'),
    ('JavaScript', r'SyntaxError',
     'JavaScript could not read a line as valid code.',
     'Check the line it points to and the one above: a missing bracket, comma or quote is the usual cause.'),
    ('JavaScript', r'ReferenceError',
     'You used a name JavaScript does not know.',
     'Is it spelled exactly the same everywhere, and declared with let or const before this line?'),
    (None, r'.*',
     'Your code did not compile, so none of it ran yet.',
     'Read the first error message only. Later errors are often caused by the first one.'),
]


def _compile_help(language, text, tries, hint_count):
    obs, questions = [], []
    for lang, pattern, observation, question in COMPILE_RULES:
        if lang in (None, language) and re.search(pattern, text or ''):
            obs.append(observation)
            questions.append(question)
            break
    n = line_number(language, text)
    if n:
        questions.insert(0, f'What does line {n} (and the line before it) say? Read it slowly, one symbol at a time.')
    return _result('help', 'The code did not compile', obs, questions,
                   'Fix the first message, then press Run again. Repeat until it compiles.' if tries < 3
                   else _next_step(tries, hint_count))


# ---------------------------------------------------------------- runtime errors

RUNTIME_RULES = [
    (r'IndexError|ArrayIndexOutOfBounds|StringIndexOutOfBounds|IndexOutOfBounds|out_of_range|vector::_M_range_check',
     'Your program used a position that does not exist in a list, array or string.',
     ['For the smallest and the largest input, what is the first and the last valid index?',
      'Does any loop go one step too far, or does a calculation like `i + 1` or `i - 1` leave the list?']),
    (r'ZeroDivision|ArithmeticException|division by zero|Floating point exception',
     'Your program divided or took a remainder by zero.',
     ['Which value is on the bottom of that division, and can it ever be 0?',
      'Is there an input, like an empty case or all zeros, where it is?']),
    (r'RecursionError|StackOverflow|maximum recursion',
     'Your function called itself too many times without stopping.',
     ['What is the base case, the input where the function stops calling itself?',
      'Does every call move closer to that base case?']),
    (r'KeyError',
     'You looked up a key that is not in the dictionary.',
     ['What should happen when the key is missing? Do you check first, or give a default?']),
    (r'ValueError|NumberFormat|InputMismatch|invalid literal',
     'Your program tried to read something as a number (or another type) and could not.',
     ['How exactly is the input laid out: on one line or on several, and separated by what?',
      'Does your reading code split the input the same way?']),
    (r'EOFError|NoSuchElement|End of file',
     'Your program tried to read more input than there is.',
     ['How many numbers or lines does the input format promise?',
      'Does your code read exactly that many?']),
    (r'NameError|ReferenceError',
     'Your program used a name that does not exist (yet).',
     ['Is the name spelled exactly the same everywhere, and created before the line that uses it?']),
    (r'NullPointer|TypeError|undefined|Cannot read prop|None',
     'Your program used a value that is empty (null, None or undefined).',
     ['Which variable is empty on the line that failed?',
      'Where does it get its value, and is there a path where that never happens?']),
    (r'MemoryError|bad_alloc|OutOfMemory',
     'Your program ran out of memory.',
     ['Are you storing more than you need, such as a huge list or table?']),
]


def _runtime_help(problem, language, text, signal, tries, hint_count):
    obs, questions = [], []
    for pattern, observation, qs in RUNTIME_RULES:
        if re.search(pattern, text or ''):
            obs.append(observation)
            questions += qs
            break
    else:
        if signal == 11 or 'egmentation' in (text or ''):
            obs.append('Your program crashed, which in C++ usually means it touched memory it should not.')
            questions += ['Does any index or pointer go outside the array or vector, or is a pointer still empty?']
        else:
            obs.append('Your program stopped with an error.')
            questions += ['Read the last line of the error output. Which line of your code does it mention?']
    n = line_number(language, text)
    if n:
        questions.insert(0, f'The error points at line {n}. What are the values of the variables on that line?')
    questions.append('Try the smallest input you can think of with Run. Does it crash there too?')
    return _result('help', 'Your program crashed', obs, questions, _next_step(tries, hint_count))


# ---------------------------------------------------------------- time limit

def _time_help(problem, language, code, tries, hint_count):
    big = biggest_limit(problem.get('constraints_text', ''))
    obs, questions = [], []
    if big >= 1000 and has_nested_loop(language, code):
        steps = big * big
        obs.append(f'Your code has a loop inside a loop. If both run up to {big:,}, that is about {steps:,} steps, '
                   f'and a computer manages roughly a hundred million simple steps per second.')
        questions.append('Which of the two loops is repeating work it already did? What could you remember instead of recomputing?')
    elif big >= 1000:
        obs.append(f'The input can be as large as {big:,}, so the program has about that many items to handle in a '
                   f'fraction of a second.')
        questions.append('How many times does your code touch each item? Is anything hidden in a built-in call, such as a search in a list, a slice or a sort inside a loop?')
    else:
        obs.append('Your program did not finish in time.')
        questions.append('Could it be stuck in a loop that never ends? Which condition should make it stop?')
    idea = PATTERN_IDEAS.get(problem.get('pattern'))
    if idea:
        questions.append(idea)
    return _result('help', 'Too slow', obs, questions, _next_step(tries, hint_count))


# ---------------------------------------------------------------- wrong answer

def _wrong_answer_public(case, hint_count, tries, problem):
    exp, got = (case.get('expected') or '').strip(), (case.get('got') or '').strip()
    obs, questions = [], []
    if not got:
        obs.append('Your program printed nothing for this example.')
        questions.append('Does your code actually print the answer, and is the print outside any branch that did not run?')
    elif exp.lower() == got.lower() and exp != got:
        obs.append('Your answer has the right letters but the wrong capitals.')
        questions.append('Compare the expected output and yours character by character. Which letter differs?')
    elif exp.split() == got.split():
        obs.append('You print the right words, but laid out differently (spaces or line breaks).')
        questions.append('Does the statement want the items on one line or several, and separated by a space or something else?')
    elif re.search(r'[\[\]{}\(\)]|, ', got) and not re.search(r'[\[\]{}\(\)]|, ', exp):
        obs.append('Your output contains brackets or commas that the expected output does not have.')
        questions.append('Did you print a whole list or tuple directly? How can you print just the items, separated by spaces?')
    elif re.fullmatch(r'-?\d+', exp) and re.fullmatch(r'-?\d+', got) and abs(int(exp) - int(got)) == 1:
        obs.append('Your number is exactly one away from the expected one. That is often an off-by-one error.')
        questions.append('Does your loop start and stop at the right places: should it include or exclude the first and the last item?')
        questions.append('Does your counter start at 0 or 1, and does the problem count from the same place?')
    elif len(got.splitlines()) != len(exp.splitlines()):
        obs.append(f'The expected output has {len(exp.splitlines())} line(s) and yours has {len(got.splitlines())}.')
        questions.append('Which lines does the output format ask for, and in what order?')
    else:
        obs.append('Your answer is different from the expected one for this example.')
        questions.append('Work through this exact input by hand. After each step, write down what your variables hold.')
        questions.append('At which step does your hand trace stop matching the expected output?')
    idea = PATTERN_IDEAS.get(problem.get('pattern'))
    if idea and len(questions) < MAX_QUESTIONS and 'hand' not in ' '.join(questions):
        questions.append(idea)
    return _result('help', 'The answer is not what we expected', obs, questions, _next_step(tries, hint_count))


def _wrong_answer_hidden(result, problem, language, tries, hint_count):
    passed, total = result.get('passed', 0), result.get('total', 0)
    obs = [f'You passed {passed} of {total} tests, including the examples. The failing test is hidden, which usually '
           f'means an edge case that the examples do not show.']
    text = problem.get('constraints_text', '')
    big = biggest_limit(text)
    questions = []
    if re.search(r'(?<![\w.])[01N]\s*(?:<=|≤)', text) or re.search(r'[Nn]\s*>=\s*[01]', text):
        questions.append('What does your program do for the smallest allowed input: one item, or none at all?')
    else:
        questions.append('What does your program do for the smallest input you can imagine?')
    if re.search(r'-\s*\d+\s*(?:<=|≤)|-\s*10\^', text):
        questions.append('Values can be negative. Does your starting value, like a best of 0, still make sense then?')
    questions.append('What if all items are equal, or some repeat? Does your code still count them the way the problem wants?')
    if big >= 10 ** 9 and language in ('C++', 'Java'):
        questions.append('The numbers can be huge. Could a result or a sum not fit in an `int`? Which type holds it?')
    elif big >= 1000:
        questions.append('Try the largest allowed input with Run. Does the answer still look right, and is it quick?')
    return _result('help', 'Passes the examples, fails a hidden test', obs, questions, _next_step(tries, hint_count))


# ---------------------------------------------------------------- accepted

def _accepted(problem, tries):
    obs = []
    if tries:
        obs.append(f'Solved after {tries} unsuccessful {"try" if tries == 1 else "tries"}. Debugging is the real skill here.')
    else:
        obs.append('Solved on the first try. Nice.')
    questions = ['What is the time complexity of your solution? Which loop or call dominates it?',
                 'How large could the input get before it becomes too slow?']
    if tries:
        questions.append('What was the bug, and which test would have caught it earlier? Write it in My notes.')
    else:
        questions.append('Can you think of a second approach? What would it cost in time or memory?')
    return _result('good', 'Accepted', obs, questions,
                   'Open the Discussion tab for follow-up questions, or compare with the Editorial.')


# ---------------------------------------------------------------- entry point

def coach(problem, language, code, result, tries=0):
    tries = max(0, min(int(tries or 0), 50))
    hint_count = int(problem.get('hint_count') or 0)
    verdict = result.get('verdict') or RUN_STATUS.get(result.get('status'))
    if verdict is None:
        return None
    if verdict == 'Accepted':
        return _accepted(problem, tries)
    if verdict == 'Compilation Error':
        return _compile_help(language, result.get('compile_output', ''), tries, hint_count)
    case = _first_failed(result) or {}
    stderr = case.get('stderr') or result.get('stderr') or ''
    if verdict == 'Runtime Error' and language == 'Python' and re.search(r'SyntaxError|IndentationError|TabError', stderr):
        return _compile_help(language, stderr, tries, hint_count)       # Python reports these when it starts up
    if verdict == 'Runtime Error':
        return _runtime_help(problem, language, stderr, result.get('signal') or case.get('signal'), tries, hint_count)
    if verdict == 'Time Limit Exceeded':
        return _time_help(problem, language, code, tries, hint_count)
    if verdict == 'Memory Limit Exceeded':
        return _result('help', 'Too much memory',
                       ['Your program used more memory than allowed.'],
                       ['What are you storing that you could compute on the fly or throw away?',
                        'Is there a list, table or string that grows with the input size more than you need?'],
                       _next_step(tries, hint_count))
    if verdict == 'Output Limit Exceeded':
        return _result('help', 'Printing too much',
                       ['Your program printed far more than any answer should need.'],
                       ['Is a print statement inside a loop that runs more often than you meant?',
                        'Could a loop never stop and keep printing?'],
                       _next_step(tries, hint_count))
    if verdict == 'Wrong Answer':
        if case.get('public') and 'expected' in case:
            return _wrong_answer_public(case, hint_count, tries, problem)
        return _wrong_answer_hidden(result, problem, language, tries, hint_count)
    return None
