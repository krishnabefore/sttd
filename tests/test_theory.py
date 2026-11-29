"""Tests for the theory section (theory/ package and tutorials.py).

  * the article data is well formed,
  * every code block is compiled and run in every installed language and must print what the
    article says it prints (so the theory can never contain broken code),
  * the pages load.
Run:  python -m unittest tests.test_theory -v"""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import executor
import judge
import problems_seed
import theory

ARTICLES = [(s, a) for s in theory.SECTIONS for a in s['articles']]
PROBLEM_SLUGS = {p['slug'] for p in problems_seed.PROBLEMS}
LANGS = executor.available_languages()
SLUG_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')


class Structure(unittest.TestCase):
    def test_there_are_articles(self):
        self.assertTrue(ARTICLES)

    def test_slugs_are_valid_and_unique(self):
        self.assertEqual(len({s['slug'] for s in theory.SECTIONS}), len(theory.SECTIONS))
        for section in theory.SECTIONS:
            slugs = [a['slug'] for a in section['articles']]
            self.assertEqual(len(slugs), len(set(slugs)), section['slug'])
            for slug in slugs + [section['slug']]:
                self.assertRegex(slug, SLUG_RE)

    def test_required_fields(self):
        for _, a in ARTICLES:
            for key in ('slug', 'title', 'unit', 'summary', 'level', 'minutes', 'blocks', 'takeaways', 'practice'):
                self.assertIn(key, a, f"{a.get('slug')} is missing {key}")
            self.assertIn(a['level'], ('Beginner', 'Intermediate', 'Advanced'))
            self.assertTrue(a['takeaways'])
            self.assertTrue(any(b['type'] == 'h2' for b in a['blocks']), a['slug'])

    def test_block_shapes(self):
        for _, a in ARTICLES:
            for b in a['blocks']:
                self.assertIn(b['type'], theory.BLOCK_TYPES, a['slug'])
                if b['type'] in ('h2', 'p', 'note', 'warn', 'diagram'):
                    self.assertTrue(b['text'].strip(), a['slug'])
                if b['type'] == 'list':
                    self.assertTrue(b['items'])
                if b['type'] == 'table':
                    for row in b['rows']:
                        self.assertEqual(len(row), len(b['head']), f"{a['slug']}: ragged table row {row}")
                if b['type'] == 'code':
                    self.assertEqual(set(b['code']), set(theory.CODE_LANGUAGES), f"{a['slug']}: {b['title']}")
                    self.assertTrue(b['output'].strip())

    def test_practice_problems_exist(self):
        for _, a in ARTICLES:
            for slug in a['practice']:
                self.assertIn(slug, PROBLEM_SLUGS, f"{a['slug']} links to unknown problem {slug}")

    def test_heading_ids_are_unique(self):
        for _, a in ARTICLES:
            _, toc = theory.with_heading_ids(a)
            ids = [t['id'] for t in toc]
            self.assertEqual(len(ids), len(set(ids)))

    def test_duplicate_headings_get_distinct_ids(self):
        art = {'blocks': [{'type': 'h2', 'text': 'Same'}, {'type': 'h2', 'text': 'Same'}]}
        _, toc = theory.with_heading_ids(art)
        self.assertEqual([t['id'] for t in toc], ['same', 'same-2'])


def code_cases():
    for _, a in ARTICLES:
        for b in a['blocks']:
            if b['type'] == 'code':
                for lang in theory.CODE_LANGUAGES:
                    yield a['slug'], b['title'], lang, b


class CodeBlocksRun(unittest.TestCase):
    def test_every_example_prints_what_the_article_says(self):
        ran = 0
        for slug, title, lang, b in code_cases():
            if not LANGS.get(lang):
                continue
            with self.subTest(article=slug, example=title, language=lang):
                verdict = judge.judge(lang, b['code'][lang],
                                      [{'input_text': b.get('input', ''), 'expected_text': b['output'], 'is_public': True}])
                self.assertEqual(verdict['verdict'], 'Accepted',
                                 f"{verdict['message']} {verdict['compile_output']} {verdict['cases'][0].get('got', '')}")
                ran += 1
        self.assertGreater(ran, 0)


class Pages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app import app
        app.testing = True
        cls.client = app.test_client()

    def test_learn_index_lists_every_article(self):
        r = self.client.get('/learn')
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        for _, a in ARTICLES:
            self.assertIn(a['title'], html)

    def test_every_article_page_loads_with_all_four_languages(self):
        for s, a in ARTICLES:
            r = self.client.get(f"/learn/{s['slug']}/{a['slug']}")
            self.assertEqual(r.status_code, 200, a['slug'])
            html = r.get_data(as_text=True)
            self.assertIn(a['title'], html)
            for lang in theory.CODE_LANGUAGES:
                self.assertIn(f'data-lang="{lang}"', html)
            self.assertIn('On this page', html)
            self.assertIn('Key takeaways', html)

    def test_section_url_redirects_to_first_article(self):
        s = theory.SECTIONS[0]
        r = self.client.get(f"/learn/{s['slug']}")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers['Location'].endswith(f"/learn/{s['slug']}/{s['articles'][0]['slug']}"))

    def test_unknown_pages_are_404(self):
        self.assertEqual(self.client.get('/learn/nope').status_code, 404)
        s = theory.SECTIONS[0]
        self.assertEqual(self.client.get(f"/learn/{s['slug']}/nope").status_code, 404)

    def test_inline_filter_escapes_html_and_formats(self):
        from tutorials import inline
        out = str(inline('Use `a < b` and **bold** <script>x</script>'))
        self.assertIn('<code>a &lt; b</code>', out)
        self.assertIn('<strong>bold</strong>', out)
        self.assertNotIn('<script>', out)

    def test_header_links_on_every_page(self):
        for path in ('/', '/learn', '/problems'):
            html = self.client.get(path).get_data(as_text=True)
            self.assertIn('href="/learn"', html, path)
            self.assertIn('href="/problems"', html, path)


if __name__ == '__main__':
    unittest.main()