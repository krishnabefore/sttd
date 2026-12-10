"""Progress on a roadmap: saving attempts, marking problems solved, re-planning, streaks.

A learner reaches a problem from their roadmap through a link like /problems/two-sum?path=7.
The workspace sends that path id along with a Submit. If the problem really is on that roadmap:
  * every attempt is saved in the `submissions` table;
  * an Accepted verdict marks the problem solved ('solved' in path_items.status);
  * the rest of the plan is re-planned, so missed work moves forward and, when the learner is
    ahead of schedule, the plan moves up (the rules live in roadmap.replan).
A new day also triggers a re-plan the first time the roadmap page is opened (refresh()).

Nothing here can make a submission fail: if saving goes wrong, the verdict is still returned."""
import logging
from datetime import date, datetime

from flask import url_for

import accounts
import roadmap
from db import query

log = logging.getLogger(__name__)


def parse_path_id(raw):
    """A positive integer from a query string or JSON value, otherwise None."""
    if isinstance(raw, bool):
        return None
    if isinstance(raw, int):
        return raw if raw > 0 else None
    text = str(raw or '').strip()
    if text.isascii() and text.isdigit() and len(text) <= 9:
        return int(text) or None
    return None


def find_item(path_id, problem_id):
    """The roadmap entry for this problem, together with its roadmap's settings. None if not on it."""
    if not accounts.can_access(path_id):
        return None                                  # somebody else's private roadmap
    return query(
        'SELECT i.item_id, i.problem_id, i.day_no, i.status, a.path_id, a.name, a.language, a.track, '
        'a.start_date, a.deadline_days, a.minutes_per_day, a.last_replan_day '
        'FROM path_items i JOIN paths a ON a.path_id = i.path_id '
        'WHERE i.path_id=%s AND i.problem_id=%s', (path_id, problem_id), one=True)


def workspace_context(problem, raw_path):
    """What the workspace page needs to show 'part of your roadmap', or None."""
    path_id = parse_path_id(raw_path)
    item = find_item(path_id, problem['problem_id']) if path_id else None
    if not item:
        return None
    return {'path_id': item['path_id'], 'name': item['name'], 'language': item['language'],
            'day_no': item['day_no'], 'solved': item['status'] == 'solved',
            'url': url_for('planner.roadmap_page', path_id=item['path_id'])}


# ---------------------------------------------------------------- streak

def streak_for(path_id, today):
    """Consecutive days (ending today, or yesterday) on which something was solved on this roadmap."""
    rows = query("SELECT solved_at FROM path_items WHERE path_id=%s AND status='solved' "
                 'AND solved_at IS NOT NULL', (path_id,))
    return roadmap.streak([r['solved_at'][:10] for r in rows], today)


# ---------------------------------------------------------------- re-planning

def replan_path(path, today):
    """Re-plan everything not solved yet, starting from today. Saves the new days. Returns the summary."""
    today_no = roadmap.day_index(roadmap.to_date(path['start_date']), today)
    rows = query(
        'SELECT i.item_id, i.problem_id, i.day_no, i.status, i.curriculum_order, i.solved_at, '
        'p.est_minutes, t.priority '
        'FROM path_items i JOIN problems p ON p.problem_id = i.problem_id '
        'LEFT JOIN problem_tracks t ON t.problem_id = p.problem_id AND t.track = %s '
        'WHERE i.path_id=%s ORDER BY i.curriculum_order', (path['track'], path['path_id']))

    items, solved_minutes_today = [], 0
    for r in rows:
        if r['status'] == 'solved':
            state = 'done'
            if (r['solved_at'] or '')[:10] == today.isoformat():
                solved_minutes_today += r['est_minutes']
        elif r['day_no'] is None:
            state = 'backlog'
        else:
            state = 'pending'
        items.append({'problem_id': r['problem_id'], 'est_minutes': r['est_minutes'],
                      'priority': r['priority'] or 2, 'order': r['curriculum_order'],
                      'status': state, 'day_no': r['day_no']})

    has_review = path['deadline_days'] >= roadmap.MIN_REVIEW_PLAN_DAYS
    plan = roadmap.replan(items, today_no, path['deadline_days'], path['minutes_per_day'],
                          has_review, solved_minutes_today)
    by_problem = {r['problem_id']: r for r in rows}
    for problem_id, day in plan['assignment'].items():
        if by_problem[problem_id]['day_no'] != day:
            query('UPDATE path_items SET day_no=%s WHERE item_id=%s',
                  (day, by_problem[problem_id]['item_id']), commit=True)

    summary = plan['summary']
    note = summary['note'] if summary['status'] != 'on_track' else None   # keep the old note when nothing changed
    query('UPDATE paths SET last_replan_day=%s, plan_note=COALESCE(%s, plan_note) WHERE path_id=%s',
          (today_no, note, path['path_id']), commit=True)
    return summary


def refresh(path, today=None):
    """Called when the roadmap page opens. Re-plans once per day. Returns the (possibly updated) path row."""
    today = today or date.today()
    try:
        today_no = roadmap.day_index(roadmap.to_date(path['start_date']), today)
        if path['last_replan_day'] == today_no:
            return path
        unsolved = query("SELECT COUNT(*) AS n FROM path_items WHERE path_id=%s AND status<>'solved'",
                         (path['path_id'],), one=True)['n']
        if unsolved and not (path['last_replan_day'] == 0 and today_no == 1):   # a brand-new plan is already right
            replan_path(path, today)
        else:
            query('UPDATE paths SET last_replan_day=%s WHERE path_id=%s', (today_no, path['path_id']), commit=True)
        return query('SELECT * FROM paths WHERE path_id=%s', (path['path_id'],), one=True) or path
    except Exception:
        log.exception('could not re-plan roadmap %s', path.get('path_id'))
        return path


# ---------------------------------------------------------------- recording a submission

def record(problem, raw_path, language, code, result, today=None, now=None):
    """Save a judged submission against a roadmap. Returns a dict for the workspace, or None when there
    is no (valid) roadmap or saving failed."""
    path_id = parse_path_id(raw_path)
    if not path_id:
        return None
    try:
        return _record(problem, path_id, language, code, result, today, now)
    except Exception:
        log.exception('could not record a submission')
        return None


def _record(problem, path_id, language, code, result, today, now):
    item = find_item(path_id, problem['problem_id'])
    if not item:
        return None
    now = now or datetime.now()
    today = today or now.date()
    accepted = result.get('verdict') == 'Accepted'
    query('INSERT INTO submissions (path_id, problem_id, language, code, verdict, passed, total, '
          'runtime_ms, memory_mb, created_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
          (path_id, problem['problem_id'], language, code, str(result.get('verdict', ''))[:30],
           int(result.get('passed') or 0), int(result.get('total') or 0), result.get('runtime_ms'),
           result.get('memory_mb'), now.strftime('%Y-%m-%d %H:%M:%S')), commit=True)

    already = item['status'] == 'solved'
    note = ''
    if accepted and not already:
        today_no = roadmap.day_index(roadmap.to_date(item['start_date']), today)
        day = item['day_no'] or today_no            # a problem solved from the backlog lands on today
        query("UPDATE path_items SET status='solved', solved_at=%s, day_no=%s WHERE item_id=%s",
              (now.strftime('%Y-%m-%d %H:%M:%S'), day, item['item_id']), commit=True)
        summary = replan_path(item, today)
        note = summary['note'] if summary['status'] != 'on_track' else ''
    return {'path_id': path_id, 'url': url_for('planner.roadmap_page', path_id=path_id),
            'accepted': accepted, 'already': already and accepted, 'note': note,
            'streak': streak_for(path_id, today)}
