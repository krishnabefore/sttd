"""Topics, GeeksforGeeks-style theory articles, and topic quizzes blueprint."""
import json
from datetime import datetime
from flask import Blueprint, abort, jsonify, redirect, render_template, request, session, url_for

from content_render import render_article_markdown
from db import query
from recommender import grade_quiz

bp = Blueprint('topics', __name__)


def _active_path_id():
    """Return active path_id from ?path= query arg or signed session, verified to exist."""
    raw = request.args.get('path') or session.get('path_id')
    try:
        pid = int(raw)
    except (TypeError, ValueError):
        return None
    row = query('SELECT path_id FROM paths WHERE path_id=%s', (pid,), one=True)
    if row:
        session['path_id'] = pid
        return pid
    session.pop('path_id', None)
    return None


def _progress_maps(path_id):
    """Return (read_topic_ids, solved_problem_ids, quiz_map) for a path_id (or empty)."""
    if not path_id:
        return set(), set(), {}
    reads = {r['topic_id'] for r in query('SELECT topic_id FROM article_progress WHERE path_id=%s', (path_id,))}
    solved = {r['problem_id'] for r in query(
        "SELECT problem_id FROM path_items WHERE path_id=%s AND status='done'", (path_id,))}
    solved |= {r['problem_id'] for r in query(
        "SELECT DISTINCT problem_id FROM submissions WHERE path_id=%s AND verdict='Accepted'", (path_id,))}
    quizzes = {r['topic_id']: r for r in query(
        'SELECT * FROM path_topic_progress WHERE path_id=%s', (path_id,))}
    return reads, solved, quizzes


def _sidebar_subjects(path_id):
    subjects = query('SELECT * FROM subjects ORDER BY sort_order, subject_id')
    topics = query('SELECT * FROM topics ORDER BY subject_id, sequence_order, topic_id')
    reads, solved, quizzes = _progress_maps(path_id)
    prob_rows = query('SELECT problem_id, topic_id FROM problems WHERE topic_id IS NOT NULL')
    probs_by_topic = {}
    for p in prob_rows:
        probs_by_topic.setdefault(p['topic_id'], []).append(p['problem_id'])

    by_subj = {}
    for t in topics:
        tid = t['topic_id']
        pids = probs_by_topic.get(tid, [])
        t_dict = dict(t)
        t_dict['is_read'] = tid in reads
        t_dict['total_problems'] = len(pids)
        t_dict['solved_problems'] = sum(1 for pid in pids if pid in solved)
        t_dict['quiz'] = quizzes.get(tid)
        by_subj.setdefault(t['subject_id'], []).append(t_dict)

    result = []
    for s in subjects:
        s_dict = dict(s)
        s_dict['topics'] = by_subj.get(s['subject_id'], [])
        result.append(s_dict)
    return result, reads, solved, quizzes


@bp.route('/topics')
def topic_index():
    path_id = _active_path_id()
    subjects, reads, _, quizzes = _sidebar_subjects(path_id)
    article_meta = {
        r['topic_id']: r['reading_minutes']
        for r in query('SELECT topic_id, reading_minutes FROM articles')
    }
    quiz_counts = {
        r['topic_id']: r['n']
        for r in query('SELECT topic_id, COUNT(*) AS n FROM quiz_questions GROUP BY topic_id')
    }
    for s in subjects:
        for t in s['topics']:
            t['reading_minutes'] = article_meta.get(t['topic_id'], 8)
            t['quiz_count'] = quiz_counts.get(t['topic_id'], 0)
    return render_template(
        'topics.html',
        subjects=subjects,
        active_path_id=path_id,
        read_count=len(reads),
        quiz_passed_count=sum(1 for q in quizzes.values() if q['passed']),
    )


@bp.route('/topics/<slug>')
def topic_detail(slug):
    path_id = _active_path_id()
    topic = query(
        'SELECT t.*, s.name AS subject_name, s.slug AS subject_slug '
        'FROM topics t JOIN subjects s ON s.subject_id = t.subject_id '
        'WHERE t.slug=%s',
        (slug,), one=True,
    )
    if not topic:
        abort(404)

    article = query('SELECT * FROM articles WHERE topic_id=%s', (topic['topic_id'],), one=True)
    if not article:
        abort(404)

    body_html, toc = render_article_markdown(article['body_markdown'])
    complexity = json.loads(article['complexity_json'] or '[]')
    code_examples = json.loads(article['code_examples_json'] or '{}')
    takeaways = json.loads(article['key_takeaways_json'] or '[]')

    subjects, reads, solved, quizzes = _sidebar_subjects(path_id)
    problems = query(
        'SELECT problem_id, slug, title, difficulty, pattern, est_minutes '
        'FROM problems WHERE topic_id=%s ORDER BY problem_id',
        (topic['topic_id'],),
    )
    for p in problems:
        p['solved'] = p['problem_id'] in solved

    quiz_count = query(
        'SELECT COUNT(*) AS n FROM quiz_questions WHERE topic_id=%s',
        (topic['topic_id'],), one=True,
    )['n']

    # Flat ordered topic list for Prev / Next navigation
    flat_topics = [t for s in subjects for t in s['topics']]
    idx = next((i for i, t in enumerate(flat_topics) if t['topic_id'] == topic['topic_id']), -1)
    prev_topic = flat_topics[idx - 1] if idx > 0 else None
    next_topic = flat_topics[idx + 1] if 0 <= idx < len(flat_topics) - 1 else None

    return render_template(
        'topic.html',
        topic=topic,
        article=article,
        body_html=body_html,
        toc=toc,
        complexity=complexity,
        code_examples=code_examples,
        takeaways=takeaways,
        problems=problems,
        quiz_count=quiz_count,
        quiz_progress=quizzes.get(topic['topic_id']),
        is_read=topic['topic_id'] in reads,
        subjects=subjects,
        active_path_id=path_id,
        prev_topic=prev_topic,
        next_topic=next_topic,
    )


@bp.route('/api/topics/<slug>/read', methods=['POST'])
def api_toggle_read(slug):
    topic = query('SELECT topic_id FROM topics WHERE slug=%s', (slug,), one=True)
    if not topic:
        return jsonify(error='Topic not found'), 404
    path_id = _active_path_id()
    if not path_id:
        return jsonify(read=True, persisted=False)

    existing = query(
        'SELECT id FROM article_progress WHERE path_id=%s AND topic_id=%s',
        (path_id, topic['topic_id']), one=True,
    )
    if existing:
        query('DELETE FROM article_progress WHERE id=%s', (existing['id'],), commit=True)
        return jsonify(read=False, persisted=True, path_id=path_id)

    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    query(
        'INSERT INTO article_progress (path_id, topic_id, read_at) VALUES (%s,%s,%s)',
        (path_id, topic['topic_id'], now), commit=True,
    )
    return jsonify(read=True, persisted=True, path_id=path_id)


@bp.route('/topics/<slug>/quiz', methods=['GET', 'POST'])
def topic_quiz(slug):
    path_id = _active_path_id()
    topic = query(
        'SELECT t.*, s.name AS subject_name '
        'FROM topics t JOIN subjects s ON s.subject_id = t.subject_id '
        'WHERE t.slug=%s',
        (slug,), one=True,
    )
    if not topic:
        abort(404)
    questions = query(
        'SELECT * FROM quiz_questions WHERE topic_id=%s ORDER BY quiz_id',
        (topic['topic_id'],),
    )
    if not questions:
        return redirect(url_for('topics.topic_detail', slug=slug))

    if request.method == 'GET':
        return render_template(
            'topic_quiz.html',
            topic=topic,
            questions=questions,
            result=None,
            review={},
            active_path_id=path_id,
        )

    answers = {q['quiz_id']: request.form.get(f"q_{q['quiz_id']}") for q in questions}
    result = grade_quiz(questions, answers)

    if path_id:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        existing = query(
            'SELECT id, best_score, passed, completed_at FROM path_topic_progress '
            'WHERE path_id=%s AND topic_id=%s',
            (path_id, topic['topic_id']), one=True,
        )
        if existing:
            best = max(int(existing['best_score']), int(result['percent']))
            passed = bool(existing['passed']) or bool(result['passed'])
            completed_at = existing['completed_at'] or (now if result['passed'] else None)
            query(
                'UPDATE path_topic_progress SET best_score=%s, passed=%s, completed_at=%s WHERE id=%s',
                (best, int(passed), completed_at, existing['id']), commit=True,
            )
        else:
            query(
                'INSERT INTO path_topic_progress (path_id, topic_id, best_score, passed, completed_at) '
                'VALUES (%s,%s,%s,%s,%s)',
                (path_id, topic['topic_id'], result['percent'], int(result['passed']),
                 now if result['passed'] else None),
                commit=True,
            )

    review = {r['quiz_id']: r for r in result['review']}
    return render_template(
        'topic_quiz.html',
        topic=topic,
        questions=questions,
        result=result,
        review=review,
        active_path_id=path_id,
    )
