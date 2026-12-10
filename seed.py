"""Creates the database + tables and loads subjects, 19 theory articles, quizzes, and 70 coding problems.
Works on MySQL (if reachable) or local SQLite automatically.
Run:  python seed.py"""
import json
import os
from urllib.parse import quote

from content.curriculum_data import SUBJECTS, TOPICS
import db
from problems_seed import load_problems

SEARCH = {
    'YouTube': 'https://www.youtube.com/results?search_query=',
    'Coursera': 'https://www.coursera.org/search?query=',
    'Udemy': 'https://www.udemy.com/courses/search/?q=',
    'edX': 'https://www.edx.org/search?q=',
    'freeCodeCamp': 'https://www.freecodecamp.org/news/search/?query=',
    'Khan Academy': 'https://www.khanacademy.org/search?page_search_query=',
}


def load_curriculum(cur):
    """Idempotently load subjects, topics, theory articles, and topic quizzes."""
    subject_ids = {}
    for s in SUBJECTS:
        cur.execute('SELECT subject_id FROM subjects WHERE slug=%s OR name=%s', (s['slug'], s['name']))
        row = cur.fetchone()
        if row:
            sid = row['subject_id']
            cur.execute(
                'UPDATE subjects SET slug=%s, description=%s, sort_order=%s WHERE subject_id=%s',
                (s['slug'], s['description'], s['sort_order'], sid),
            )
        else:
            cur.execute(
                'INSERT INTO subjects (slug, name, description, sort_order) VALUES (%s,%s,%s,%s)',
                (s['slug'], s['name'], s['description'], s['sort_order']),
            )
            sid = cur.lastrowid
        subject_ids[s['slug']] = sid

    added_topics = 0
    for t in TOPICS:
        sid = subject_ids[t['subject_slug']]
        cur.execute('SELECT topic_id FROM topics WHERE slug=%s', (t['slug'],))
        row = cur.fetchone()
        if row:
            tid = row['topic_id']
            cur.execute(
                'UPDATE topics SET subject_id=%s, name=%s, summary=%s, difficulty=%s, '
                'sequence_order=%s, est_hours=%s WHERE topic_id=%s',
                (sid, t['name'], t['summary'], t['difficulty'],
                 t['sequence_order'], t['est_hours'], tid),
            )
        else:
            cur.execute(
                'INSERT INTO topics (subject_id, slug, name, summary, difficulty, sequence_order, est_hours) '
                'VALUES (%s,%s,%s,%s,%s,%s,%s)',
                (sid, t['slug'], t['name'], t['summary'], t['difficulty'],
                 t['sequence_order'], t['est_hours']),
            )
            tid = cur.lastrowid
            added_topics += 1

        art = t['article']
        cur.execute('SELECT article_id FROM articles WHERE topic_id=%s', (tid,))
        art_row = cur.fetchone()
        art_params = (
            art['title'],
            art['reading_minutes'],
            art['overview'],
            art['body_markdown'],
            json.dumps(art['complexity']),
            json.dumps(art['code_examples']),
            json.dumps(art['key_takeaways']),
        )
        if art_row:
            cur.execute(
                'UPDATE articles SET title=%s, reading_minutes=%s, overview=%s, body_markdown=%s, '
                'complexity_json=%s, code_examples_json=%s, key_takeaways_json=%s WHERE article_id=%s',
                art_params + (art_row['article_id'],),
            )
        else:
            cur.execute(
                'INSERT INTO articles (topic_id, title, reading_minutes, overview, body_markdown, '
                'complexity_json, code_examples_json, key_takeaways_json) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)',
                (tid,) + art_params,
            )

        cur.execute('SELECT COUNT(*) AS n FROM quiz_questions WHERE topic_id=%s', (tid,))
        if not cur.fetchone()['n']:
            for prompt, opts, right, expl in t['quiz']:
                cur.execute(
                    'INSERT INTO quiz_questions (topic_id, prompt, option_a, option_b, option_c, '
                    'option_d, correct_option, explanation) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)',
                    (tid, prompt, *opts, right, expl),
                )

    return added_topics


def _ensure_mysql_schema():
    import mysql.connector
    cfg = {k: v for k, v in db.DB.items() if k != 'database'}
    conn = mysql.connector.connect(**cfg)
    cur = conn.cursor()
    with open(os.path.join(os.path.dirname(__file__), 'schema.sql'), encoding='utf-8') as f:
        for stmt in f.read().split(';'):
            if stmt.strip():
                cur.execute(stmt)
    conn.commit()
    conn.close()


def main_sqlite():
    """DB_BACKEND=sqlite: the same loading into a local file, so no MySQL server is needed (used on a public host)."""
    import db
    conn = db.connect_for_setup()
    cur = conn.cursor()
    for stmt in db.schema_statements():
        cur.execute(stmt)
    cur.execute('SELECT COUNT(*) FROM subjects')
    if cur.fetchone()[0]:
        print('Course data already loaded.')
    else:
        load(cur)
        conn.commit()
        print('Course data loaded.')
    added = load_problems(cur)
    conn.commit()
    print(f'Coding problems added: {added}')
    conn.close()


def main():
    import db
    return main_sqlite() if db.BACKEND == 'sqlite' else main_mysql()


def main_mysql():
    if db.backend() == 'mysql':
        _ensure_mysql_schema()
    conn, is_sqlite = db.connect()
    try:
        cur = db.DictCursorWrapper(conn, is_sqlite)
        added_topics = load_curriculum(cur)
        conn.commit()
        added_problems = load_problems(cur)
        conn.commit()
        print(f'Backend: {db.backend()} | Topics added: {added_topics} | Coding problems added: {added_problems}')
    finally:
        conn.close()


if __name__ == '__main__':
    main()
