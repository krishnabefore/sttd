"""The learner's dashboard for one roadmap (a Flask blueprint).

  GET /path/<id>/dashboard    progress, streak, today's plan, weak topics, recent attempts

The numbers are worked out by build_dashboard(), a plain function that takes the roadmap's items and
submissions as lists of dicts, so it can be tested without a database. The route only loads rows.

There are no accounts: like the roadmap itself, the dashboard is reached through its own link."""
from collections import OrderedDict
from datetime import date, datetime, timedelta

from flask import Blueprint, abort, render_template

import accounts
import planner
import progress
from db import query

bp = Blueprint('dashboard', __name__)

DIFFICULTIES = ('Easy', 'Medium', 'Hard')
ACTIVITY_DAYS = 14
WEAK_MIN_ATTEMPTS = 3        # a topic needs this many attempts before its success rate means anything
WEAK_BELOW = 0.5             # ...and is flagged when fewer than half of them were accepted
STUCK_FAILED_TRIES = 2       # an unsolved problem with this many failed tries is "stuck"


# ---------------------------------------------------------------- pure calculations

def to_day(text):
    """'2026-11-30 10:15:00' (or just a date) -> datetime.date, or None."""
    try:
        return datetime.strptime(str(text)[:10], '%Y-%m-%d').date()
    except ValueError:
        return None


def best_streak(dates):
    """The longest run of consecutive days in a collection of dates."""
    days = sorted({d for d in dates if d})
    best = run = 0
    previous = None
    for d in days:
        run = run + 1 if previous is not None and d - previous == timedelta(days=1) else 1
        best = max(best, run)
        previous = d
    return best


def nice_time(text):
    """'2026-11-30 10:15:00' -> '30 Nov, 10:15'."""
    try:
        return datetime.strptime(str(text)[:19], '%Y-%m-%d %H:%M:%S').strftime('%d %b, %H:%M')
    except ValueError:
        return str(text or '')


def percent(part, whole):
    return round(100 * part / whole) if whole else 0


def build_dashboard(items, subs, today):
    """items: dicts with problem_id, slug, title, difficulty, pattern, unit_name, status, solved_at.
    subs: dicts with problem_id, verdict, created_at, ... in any order.
    Returns everything the template shows."""
    subs = sorted(subs, key=lambda s: (s['created_at'], s.get('submission_id', 0)))
    by_problem = {}
    for s in subs:
        by_problem.setdefault(s['problem_id'], []).append(s)

    solved_items = [i for i in items if i['status'] == 'solved']

    # overall numbers
    attempts = len(subs)
    accepted = sum(1 for s in subs if s['verdict'] == 'Accepted')
    first_try = sum(1 for tries in by_problem.values() if tries[0]['verdict'] == 'Accepted')
    solve_days = [to_day(i['solved_at']) for i in solved_items if i.get('solved_at')]
    overall = {'solved': len(solved_items), 'total': len(items), 'percent': percent(len(solved_items), len(items)),
               'attempts': attempts, 'accepted': accepted,
               'accuracy': percent(accepted, attempts) if attempts else None,
               'first_try': first_try, 'tried': len(by_problem),
               'best_streak': best_streak(solve_days)}

    # difficulty split
    difficulty = []
    for name in DIFFICULTIES:
        group = [i for i in items if i['difficulty'] == name]
        if group:
            done = sum(1 for i in group if i['status'] == 'solved')
            difficulty.append({'name': name, 'solved': done, 'total': len(group), 'percent': percent(done, len(group))})

    # topics (the unit a problem belongs to on this roadmap, or its pattern)
    topics = OrderedDict()
    for i in items:
        name = i.get('unit_name') or i['pattern']
        t = topics.setdefault(name, {'name': name, 'total': 0, 'solved': 0, 'attempts': 0, 'accepted': 0, 'stuck': []})
        t['total'] += 1
        t['solved'] += i['status'] == 'solved'
        tries = by_problem.get(i['problem_id'], [])
        t['attempts'] += len(tries)
        t['accepted'] += sum(1 for s in tries if s['verdict'] == 'Accepted')
        failed = sum(1 for s in tries if s['verdict'] != 'Accepted')
        if i['status'] != 'solved' and failed >= STUCK_FAILED_TRIES:
            t['stuck'].append({'slug': i['slug'], 'title': i['title'], 'failed': failed})
    topic_list = []
    for t in topics.values():
        t['percent'] = percent(t['solved'], t['total'])
        t['rate'] = percent(t['accepted'], t['attempts']) if t['attempts'] else None
        reasons = []
        unfinished = t['solved'] < t['total']          # a finished topic needs no attention
        if unfinished and t['attempts'] >= WEAK_MIN_ATTEMPTS and t['accepted'] / t['attempts'] < WEAK_BELOW:
            reasons.append(f"{t['attempts'] - t['accepted']} of {t['attempts']} attempts were not accepted")
        for s in sorted(t['stuck'], key=lambda s: -s['failed']):
            reasons.append(f"stuck on {s['title']} ({s['failed']} failed tries)")
        t['reasons'] = reasons
        t['weak'] = bool(reasons)
        topic_list.append(t)
    weak = sorted((t for t in topic_list if t['weak']),
                  key=lambda t: -(t['attempts'] - t['accepted']))
    stuck = sorted((s for t in topic_list for s in t['stuck']), key=lambda s: -s['failed'])[:5]

    # the last two weeks
    solved_per_day, tries_per_day = {}, {}
    for d in solve_days:
        solved_per_day[d] = solved_per_day.get(d, 0) + 1
    for s in subs:
        d = to_day(s['created_at'])
        tries_per_day[d] = tries_per_day.get(d, 0) + 1
    activity = []
    for back in range(ACTIVITY_DAYS - 1, -1, -1):
        day = today - timedelta(days=back)
        solved = solved_per_day.get(day, 0)
        activity.append({'date': day, 'label': day.strftime('%d %b'), 'solved': solved,
                         'attempts': tries_per_day.get(day, 0), 'level': min(solved, 3)})

    recent = [dict(s, when=nice_time(s['created_at'])) for s in reversed(subs[-8:])]
    return {'overall': overall, 'difficulty': difficulty, 'topics': topic_list, 'weak': weak,
            'stuck': stuck, 'activity': activity, 'recent': recent,
            'active_days_14': sum(1 for a in activity if a['solved'] or a['attempts'])}


# ---------------------------------------------------------------- the page

@bp.route('/path/<int:path_id>/dashboard')
def path_dashboard(path_id):
    path = query('SELECT * FROM paths WHERE path_id=%s', (path_id,), one=True)
    if not path or not accounts.can_access(path_id):
        abort(404)
    today = date.today()
    path = progress.refresh(path, today)                    # the plan is current before it is shown
    view = planner.build_view(path, planner.load_items(path), today)
    items = query(
        'SELECT i.problem_id, i.status, i.solved_at, p.slug, p.title, p.difficulty, p.pattern, t.unit_name '
        'FROM path_items i JOIN problems p ON p.problem_id = i.problem_id '
        'LEFT JOIN problem_tracks t ON t.problem_id = p.problem_id AND t.track = %s '
        'WHERE i.path_id=%s ORDER BY i.curriculum_order', (path['track'], path_id))
    subs = query(
        'SELECT s.submission_id, s.problem_id, s.language, s.verdict, s.runtime_ms, s.created_at, '
        'p.slug, p.title FROM submissions s JOIN problems p ON p.problem_id = s.problem_id '
        'WHERE s.path_id=%s', (path_id,))
    data = build_dashboard(items, subs, today)
    data['streak'] = progress.streak_for(path_id, today)
    data['today_done'] = sum(1 for e in view['today_entries'] if e['status'] == 'solved')
    return render_template('path_dashboard.html', path=path, view=view, d=data)
