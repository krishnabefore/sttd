"""Point the course dashboard's practice questions at problems inside StudyPath.

The seed data lists some practice questions with a LeetCode address. When StudyPath has a problem
for the same question, the dashboard should open that problem in our own workspace instead. A
question is matched by its title (the table below), or by the last part of its LeetCode address.
Questions with no match keep their old external link, so nothing breaks while the problem bank grows.

To connect a new problem, add its title and slug here (the first slug that exists is used)."""
from db import query

QUESTION_SLUGS = {
    'Two Sum': ['two-sum'],
    'Best Time to Buy and Sell Stock': ['best-time-stock', 'best-time-to-buy-and-sell-stock'],
    'Contains Duplicate': ['contains-duplicate'],
    'Reverse Linked List': ['reverse-linked-list'],
    'Linked List Cycle': ['linked-list-cycle', 'has-cycle'],
    'Merge Two Sorted Lists': ['merge-sorted-lists', 'merge-two-sorted-lists'],
    'Maximum Depth of Binary Tree': ['max-depth-binary-tree', 'maximum-depth-of-binary-tree'],
    'Invert Binary Tree': ['invert-binary-tree'],
    'Validate Binary Search Tree': ['validate-bst', 'validate-binary-search-tree'],
}


def candidates(question):
    """Slugs that could be this question's problem, best guess first."""
    slugs = list(QUESTION_SLUGS.get(question['title'], []))
    url = (question.get('url') or '').rstrip('/')
    if '/problems/' in url:                       # https://leetcode.com/problems/two-sum/
        slugs.append(url.rsplit('/', 1)[-1])
    return slugs


def attach(questions):
    """Give each question dict a 'slug' key: the StudyPath problem to open, or None. Returns the list."""
    wanted = sorted({s for q in questions for s in candidates(q)})
    found = set()
    if wanted:
        marks = ','.join(['%s'] * len(wanted))
        found = {r['slug'] for r in query(f'SELECT slug FROM problems WHERE slug IN ({marks})', tuple(wanted))}
    for q in questions:
        q['slug'] = next((s for s in candidates(q) if s in found), None)
    return questions
