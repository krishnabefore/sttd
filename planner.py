"""Onboarding wizard and roadmap pages (a Flask blueprint).

  GET  /start          the wizard: role, level, goal, time available, language
  POST /start          check the answers, build the roadmap, save it, redirect to it
  GET  /path/<id>      the roadmap: today's work first, then week by week

The scheduling itself lives in roadmap.py (pure Python). This file only checks the form, reads
and writes the database, and prepares data for the templates.

There are no accounts yet: like /plan/<id>, a roadmap is reached through its own link, so the
learner should bookmark it."""
from datetime import date, timedelta

from flask import Blueprint, abort, redirect, render_template, request, url_for

import accounts
import progress
import roadmap
from curriculum import (DAILY_MINUTES, GOALS, LANGUAGES, LEVELS, MAX_DAILY_MINUTES,
                        MAX_DEADLINE_DAYS, MIN_DAILY_MINUTES, MIN_DEADLINE_DAYS,
                        PRIORITY_LABELS, ROLES, TIMELINES, TRACKS)
from db import query

bp = Blueprint('planner', __name__)

LEVEL_BLURBS = {
    'Absolute Beginner': 'I am new to programming, or I only know the very basics.',
    'Intermediate': 'I can write loops and functions, and work with strings and arrays.',
    'Advanced': 'I am comfortable with data structures and want a challenge.',
}
ROLE_BLURBS = {
    ROLES[0]: 'Board exams, school projects, a first step into coding.',
    ROLES[1]: 'University courses, placements, building real skill.',
    ROLES[2]: 'Switching careers, upskilling, or getting interview-ready.',
}


# ---------------------------------------------------------------- reading the form

def parse_whole_number(raw, low, high):
    """An integer from text, only if it is plain digits and within [low, high]. Otherwise None."""
    text = str(raw or '').strip()
    if not (text.isascii() and text.isdigit()):
        return None
    number = int(text)
    return number if low <= number <= high else None


def choose_number(form, field, presets, low, high):
    """The value of a 'preset or custom' question, or None if the answer is not usable."""
    raw = form.get(field)
    if raw in {str(value) for value, _ in presets}:
        return int(raw)
    if raw == 'custom':
        return parse_whole_number(form.get(field + '_custom'), low, high)
    return None


def read_answers(form):
    """(answers, None) when the form is complete and valid, otherwise (None, message for the learner)."""
    name = ' '.join(str(form.get('name', '')).split())[:100] or 'Learner'
    role, level, goal = form.get('role'), form.get('level'), form.get('goal')
    language = form.get('language')
    if role not in ROLES:
        return None, 'Please choose who you are (school student, college student or working professional).'
    if level not in LEVELS:
        return None, 'Please choose your level.'
    if goal not in GOALS:
        return None, 'Please choose what you are preparing for.'
    days = choose_number(form, 'deadline', TIMELINES, MIN_DEADLINE_DAYS, MAX_DEADLINE_DAYS)
    if days is None:
        return None, f'Please choose how long you have, or type a number of days from {MIN_DEADLINE_DAYS} to {MAX_DEADLINE_DAYS}.'
    minutes = choose_number(form, 'minutes', DAILY_MINUTES, MIN_DAILY_MINUTES, MAX_DAILY_MINUTES)
    if minutes is None:
        return None, f'Please choose your daily time, or type a number of minutes from {MIN_DAILY_MINUTES} to {MAX_DAILY_MINUTES}.'
    if language not in LANGUAGES:
        return None, 'Please choose a programming language.'
    return {'name': name, 'role': role, 'level': level, 'goal': goal, 'track': GOALS[goal],
            'deadline_days': days, 'minutes_per_day': minutes, 'language': language}, None


# ---------------------------------------------------------------- saving a roadmap

class NoProblems(Exception):
    """The database has no problems for the chosen track (the seed script has not been run)."""


def load_candidates(track):
    rows = query('SELECT p.problem_id, p.est_minutes, p.levels, t.priority '
                 'FROM problem_tracks t JOIN problems p ON p.problem_id = t.problem_id '
                 'WHERE t.track=%s ORDER BY t.unit_no, t.seq, p.problem_id', (track,))
    return [dict(r, levels=set(r['levels'].split(','))) for r in rows]


def plural(count, word):
    return f'{count} {word}' + ('' if count == 1 else 's')


def describe(plan, answers):
    """A short note about what the engine had to leave out, shown at the top of the roadmap."""
    notes = []
    if plan['skipped_for_level']:
        notes.append(f"{plural(plan['skipped_for_level'], 'problem')} that suit other levels better "
                     f"were left out.")
    if plan['backlog']:
        notes.append(f"{plural(len(plan['backlog']), 'problem')} did not fit in "
                     f"{plural(answers['deadline_days'], 'day')} at {answers['minutes_per_day']} minutes a day, "
                     f"so they are parked in your backlog.")
    return ' '.join(notes)


def create_path(answers, today=None):
    """Build the roadmap, store it, and return the new path_id."""
    candidates = load_candidates(answers['track'])
    if not candidates:
        raise NoProblems(answers['track'])
    plan = roadmap.build_roadmap(candidates, answers['level'], answers['deadline_days'],
                                 answers['minutes_per_day'])
    order = {c['problem_id']: i for i, c in enumerate(candidates)}
    rows = [(pid, order[pid], day) for pid, day in plan['assignment'].items()]
    rows += [(pid, order[pid], None) for pid in plan['backlog']]
    if not rows:
        raise NoProblems(answers['track'])

    path_id = query(
        'INSERT INTO paths (name, role, level, goal, track, language, deadline_days, minutes_per_day, '
        'start_date, plan_note) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
        (answers['name'], answers['role'], answers['level'], answers['goal'], answers['track'],
         answers['language'], answers['deadline_days'], answers['minutes_per_day'],
         (today or date.today()).isoformat(), describe(plan, answers)), commit=True)
    try:
        marks = ','.join(['(%s,%s,%s,%s)'] * len(rows))
        params = [value for pid, order_no, day in rows for value in (path_id, pid, order_no, day)]
        query(f'INSERT INTO path_items (path_id, problem_id, curriculum_order, day_no) VALUES {marks}',
              tuple(params), commit=True)
    except Exception:
        query('DELETE FROM paths WHERE path_id=%s', (path_id,), commit=True)   # no half-built roadmaps
        raise
    return path_id


# ---------------------------------------------------------------- pages

@bp.app_template_filter('duration')
def duration(minutes):
    """90 -> '1 h 30 min', 45 -> '45 min', 120 -> '2 h'."""
    minutes = int(minutes or 0)
    hours, rest = divmod(minutes, 60)
    if hours and rest:
        return f'{hours} h {rest} min'
    return f'{hours} h' if hours else f'{rest} min'


def wizard_options():
    return {
        'roles': [{'name': r, 'blurb': ROLE_BLURBS[r]} for r in ROLES],
        'levels': [{'name': l, 'blurb': LEVEL_BLURBS[l]} for l in LEVELS],
        'goals': [{'name': g, 'track': t, 'blurb': TRACKS[t]['blurb']} for g, t in GOALS.items()],
        'timelines': TIMELINES, 'daily': DAILY_MINUTES, 'languages': LANGUAGES,
        'min_days': MIN_DEADLINE_DAYS, 'max_days': MAX_DEADLINE_DAYS,
        'min_minutes': MIN_DAILY_MINUTES, 'max_minutes': MAX_DAILY_MINUTES,
    }


@bp.route('/start', methods=['GET', 'POST'])
def start():
    if request.method == 'GET':
        return render_template('start.html', form={}, error=None, **wizard_options())
    answers, error = read_answers(request.form)
    if not error:
        try:
            path_id = create_path(answers)
        except NoProblems:
            error = 'There are no practice problems for that goal yet. Run "python seed.py" and try again.'
        else:
            accounts.attach_path(path_id)
            return redirect(url_for('planner.roadmap_page', path_id=path_id))
    return render_template('start.html', form=request.form, error=error, **wizard_options()), 400


def load_items(path):
    return query(
        'SELECT i.item_id, i.day_no, i.status, i.curriculum_order, p.slug, p.title, p.difficulty, '
        'p.pattern, p.est_minutes, t.unit_name, t.priority '
        'FROM path_items i JOIN problems p ON p.problem_id = i.problem_id '
        'LEFT JOIN problem_tracks t ON t.problem_id = p.problem_id AND t.track = %s '
        'WHERE i.path_id=%s ORDER BY i.curriculum_order', (path['track'], path['path_id']))


def build_view(path, items, today):
    """Everything the roadmap template shows, as plain data."""
    has_review = path['deadline_days'] >= roadmap.MIN_REVIEW_PLAN_DAYS
    start_day = roadmap.to_date(path['start_date'])
    for it in items:
        it['priority_label'] = PRIORITY_LABELS.get(it['priority'], '')
    weeks, last_day = roadmap.group_by_week(items, has_review)
    today_no = roadmap.day_index(start_day, today)

    for week in weeks:
        week_items = [e for d in week['days'] for e in d['entries']]
        week['minutes'] = sum(e['est_minutes'] for e in week_items)
        week['count'] = len(week_items)
        week['solved'] = sum(1 for e in week_items if e['status'] == 'solved')
        week['current'] = any(d['day'] == today_no for d in week['days'])
        for d in week['days']:
            d['date'] = start_day + timedelta(days=d['day'] - 1)
            d['minutes'] = sum(e['est_minutes'] for e in d['entries'])
            d['today'] = d['day'] == today_no
    if not any(w['current'] for w in weeks) and weeks:
        weeks[-1 if today_no > last_day else 0]['current'] = True

    today_entries = [e for e in items if e['day_no'] == today_no]
    if today_entries:
        state = 'work'
    elif roadmap.is_review_day(today_no, has_review):
        state = 'review'
    elif today_no > last_day:
        state = 'finished'
    else:
        state = 'free'
    solved = sum(1 for e in items if e['status'] == 'solved')
    return {
        'weeks': weeks, 'last_day': last_day, 'today_no': today_no, 'today': state,
        'today_entries': today_entries, 'today_minutes': sum(e['est_minutes'] for e in today_entries),
        'backlog': [e for e in items if not e['day_no']],
        'solved': solved, 'total': len(items),
        'percent': round(100 * solved / len(items)) if items else 0,
        'planned_minutes': sum(e['est_minutes'] for e in items if e['day_no']),
        'has_review': has_review, 'track': TRACKS.get(path['track'], {'title': path['track'], 'blurb': ''}),
        'end_date': start_day + timedelta(days=path['deadline_days'] - 1),
    }


@bp.route('/path/<int:path_id>')
def roadmap_page(path_id):
    path = query('SELECT * FROM paths WHERE path_id=%s', (path_id,), one=True)
    if not path or not accounts.can_access(path_id):
        abort(404)
    today = date.today()
    path = progress.refresh(path, today)          # re-plans once per day, so missed work moves forward
    view = build_view(path, load_items(path), today)
    view['streak'] = progress.streak_for(path_id, today)
    return render_template('path.html', path=path, view=view)