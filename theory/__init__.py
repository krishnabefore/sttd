"""The theory section: tutorials made of articles.

An article is a plain Python dict in its own file (see theory/loops.py). To add one:
  1. create theory/<name>.py that defines ARTICLE,
  2. import it below and add it to the right section's 'articles' list.
Nothing else needs to change; pages, sidebar, previous/next links and the table of contents are
built from this data.

Article fields
  slug, title, unit (sidebar group), summary, level, minutes,
  blocks      list of blocks (below),
  takeaways   list of short sentences shown at the end,
  practice    slugs of problems (see problems_seed.py) shown as "Practice this".

Block types (text supports `code` and **bold**; everything is escaped)
  {'type': 'h2', 'text': ...}
  {'type': 'p', 'text': ...}
  {'type': 'list', 'items': [...], 'ordered': False}
  {'type': 'note' | 'warn', 'text': ...}
  {'type': 'table', 'head': [...], 'rows': [[...], ...], 'caption': optional}
  {'type': 'diagram', 'text': ...}                      (monospace, spacing kept)
  {'type': 'code', 'title': ..., 'input': ..., 'output': ...,
   'code': {'Python': ..., 'C++': ..., 'Java': ..., 'JavaScript': ...}}
Every code block must have all four languages. tests/test_theory.py compiles and runs each one
and checks that it prints `output` for `input`."""
import re

from . import binary_search, binary_trees, dynamic_programming, graphs, hashing, linked_lists, loops, recursion, sorting, stacks, two_pointers

CODE_LANGUAGES = ['Python', 'C++', 'Java', 'JavaScript']
BLOCK_TYPES = {'h2', 'p', 'list', 'note', 'warn', 'table', 'diagram', 'code'}

SECTIONS = [
    {
        'slug': 'programming-basics',
        'title': 'Programming Fundamentals',
        'blurb': 'Loops, recursion and the habits every programmer needs, with exam-style dry runs.',
        'articles': [loops.ARTICLE, recursion.ARTICLE],
    },
    {
        'slug': 'dsa',
        'title': 'Data Structures',
        'blurb': 'Hash tables, stacks and the patterns behind the most common interview problems.',
        'articles': [hashing.ARTICLE, stacks.ARTICLE, linked_lists.ARTICLE, binary_trees.ARTICLE,
                     binary_search.ARTICLE, two_pointers.ARTICLE,
                     sorting.ARTICLE, graphs.ARTICLE, dynamic_programming.ARTICLE],
    },
]


def get_section(slug):
    return next((s for s in SECTIONS if s['slug'] == slug), None)


def get_article(section_slug, article_slug):
    """(section, article, position) or (None, None, None)."""
    section = get_section(section_slug)
    if not section:
        return None, None, None
    for i, art in enumerate(section['articles']):
        if art['slug'] == article_slug:
            return section, art, i
    return section, None, None


def neighbours(section, position):
    arts = section['articles']
    return (arts[position - 1] if position > 0 else None,
            arts[position + 1] if position + 1 < len(arts) else None)


def slugify(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-') or 'section'


def with_heading_ids(article):
    """The article's blocks, with a unique 'id' added to every h2, plus the table of contents."""
    seen, blocks, toc = {}, [], []
    for b in article['blocks']:
        if b['type'] == 'h2':
            base = slugify(b['text'])
            seen[base] = seen.get(base, 0) + 1
            hid = base if seen[base] == 1 else f'{base}-{seen[base]}'
            b = dict(b, id=hid)
            toc.append({'id': hid, 'text': b['text']})
        blocks.append(b)
    return blocks, toc


def sidebar(section):
    """Articles grouped by consecutive 'unit' for the sidebar."""
    groups = []
    for art in section['articles']:
        if not groups or groups[-1]['unit'] != art['unit']:
            groups.append({'unit': art['unit'], 'articles': []})
        groups[-1]['articles'].append(art)
    return groups