"""Coding practice pages and their JSON API (a Flask blueprint).

  GET  /problems                          list of problems
  GET  /problems/<slug>                   the workspace (problem on the left, editor on the right)
  POST /api/problems/<slug>/run           run the code on the learner's own input
  POST /api/problems/<slug>/samples       run the code on the public examples
  POST /api/problems/<slug>/submit        judge the code on every public and hidden case
  GET  /api/problems/<slug>/hint/<n>      the n-th hint (1..3), fetched when the learner asks
  GET  /api/problems/<slug>/editorial     editorial text and reference solution, on request

Expected outputs and hidden inputs never leave the server."""
import json
import threading
import time
from collections import defaultdict, deque

from flask import Blueprint, abort, jsonify, render_template, request
from markupsafe import Markup, escape

import executor
import judge
import progress
import tutor
from curriculum import LANGUAGES
from db import query
from hardening import client_ip

bp = Blueprint('problems', __name__)

RATE_LIMIT_PER_MINUTE = 20          # runs + submissions per visitor (IP address)
_hits = defaultdict(deque)
_hits_lock = threading.Lock()


# ---------------------------------------------------------------- helpers

def rate_limited():
    """True if this visitor has used up their runs for the last minute."""
    ip = client_ip()
    now = time.monotonic()
    with _hits_lock:
        q = _hits[ip]
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= RATE_LIMIT_PER_MINUTE:
            return True
        q.append(now)
        if len(_hits) > 5000:                       # forget visitors who went away
            for key in [k for k, v in _hits.items() if not v or now - v[-1] > 60]:
                _hits.pop(key, None)
    return False


@bp.app_template_filter('rich')
def rich(text):
    """Plain text -> safe HTML: blank lines split paragraphs, `code` becomes <code>."""
    out = []
    for para in str(text or '').strip().split('\n\n'):
        parts = escape(para.strip()).split('`')
        html = ''.join(f'<code>{p}</code>' if i % 2 else str(p) for i, p in enumerate(parts))
        out.append('<p>' + html.replace('\n', '<br>') + '</p>')
    return Markup(''.join(out))


def get_problem(slug):
    p = query('SELECT * FROM problems WHERE slug=%s', (slug,), one=True)
    if not p:
        abort(404)
    return p


def load_tests(problem_id, public_only=False):
    sql = ('SELECT ordinal, is_public, input_text, expected_text FROM test_cases '
           'WHERE problem_id=%s' + (' AND is_public=1' if public_only else '') + ' ORDER BY ordinal')
    return [{'input_text': t['input_text'], 'expected_text': t['expected_text'],
             'is_public': bool(t['is_public'])} for t in query(sql, (problem_id,))]


def read_submission():
    data = request.get_json(silent=True) or {}
    language, code = data.get('language', ''), data.get('code', '')
    if not isinstance(language, str) or not isinstance(code, str):
        abort(400)
    return language, code, data


def coached(p, language, code, data, result):
    """Add the tutor's reply to a judge result (or None when there is nothing to say)."""
    try:
        tries = int(data.get('tries', 0))
    except (TypeError, ValueError):
        tries = 0
    info = {'pattern': p['pattern'], 'constraints_text': p['constraints_text'],
            'hint_count': len(json.loads(p['hints_json']))}
    result['tutor'] = tutor.coach(info, language, code, result, tries)
    return result


def guarded(fn):
    """Run a judge call and turn its known problems into clean JSON errors."""
    try:
        return jsonify(fn())
    except judge.BadRequest as e:
        return jsonify(error=str(e)), 400
    except executor.LanguageUnavailable as e:
        return jsonify(error=str(e)), 400
    except executor.SlotTimeout as e:
        return jsonify(error=str(e)), 503


def too_many():
    return jsonify(error='You are running code very quickly. Wait a few seconds and try again.'), 429


# ---------------------------------------------------------------- pages

@bp.route('/problems')
def problem_list():
    rows = query('SELECT problem_id, slug, title, difficulty, pattern, est_minutes, companies '
                 'FROM problems ORDER BY problem_id')
    tracks = {}
    for t in query('SELECT problem_id, track FROM problem_tracks ORDER BY track'):
        tracks.setdefault(t['problem_id'], []).append(t['track'])
    for r in rows:
        r['tracks'] = tracks.get(r['problem_id'], [])
    return render_template('problems.html', problems=rows)


@bp.route('/problems/<slug>')
def workspace(slug):
    p = get_problem(slug)
    tests = query('SELECT COUNT(*) AS n FROM test_cases WHERE problem_id=%s', (p['problem_id'],), one=True)
    available = executor.available_languages()
    return render_template(
        'problem.html', p=p,
        constraints=[c for c in p['constraints_text'].split('\n') if c.strip()],
        examples=json.loads(p['examples_json']),
        hint_count=len(json.loads(p['hints_json'])),
        discussion=json.loads(p['discussion_json']),
        companies=[c.strip() for c in p['companies'].split(',') if c.strip()],
        test_count=tests['n'],
        roadmap=progress.workspace_context(p, request.args.get('path')),
        languages=[{'name': name, 'available': bool(available.get(name))} for name in LANGUAGES],
        sandbox=executor.sandbox_info())


# ---------------------------------------------------------------- JSON API

@bp.route('/api/problems/<slug>/run', methods=['POST'])
def api_run(slug):
    p = get_problem(slug)
    language, code, data = read_submission()
    stdin = data.get('stdin', '')
    if not isinstance(stdin, str):
        abort(400)
    if rate_limited():
        return too_many()
    return guarded(lambda: coached(p, language, code, data, judge.run_custom(
        language, code, stdin, p['time_limit_ms'], p['memory_limit_mb'])))


@bp.route('/api/problems/<slug>/samples', methods=['POST'])
def api_samples(slug):
    p = get_problem(slug)
    language, code, data = read_submission()
    if rate_limited():
        return too_many()
    tests = load_tests(p['problem_id'], public_only=True)
    return guarded(lambda: coached(p, language, code, data, judge.judge(
        language, code, tests, p['time_limit_ms'], p['memory_limit_mb'], stop_at_first_failure=False)))


@bp.route('/api/problems/<slug>/submit', methods=['POST'])
def api_submit(slug):
    p = get_problem(slug)
    language, code, data = read_submission()
    if rate_limited():
        return too_many()
    tests = load_tests(p['problem_id'])

    def judge_and_record():
        result = judge.judge(language, code, tests, p['time_limit_ms'], p['memory_limit_mb'])
        result['roadmap'] = progress.record(p, data.get('path'), language, code, result)
        return coached(p, language, code, data, result)
    return guarded(judge_and_record)


@bp.route('/api/problems/<slug>/hint/<int:n>')
def api_hint(slug, n):
    hints = json.loads(get_problem(slug)['hints_json'])
    if not 1 <= n <= len(hints):
        abort(404)
    return jsonify(n=n, total=len(hints), hint=hints[n - 1])


@bp.route('/api/problems/<slug>/editorial')
def api_editorial(slug):
    p = get_problem(slug)
    return jsonify(editorial=p['editorial'], solution=p['solution_code'], language='Python')