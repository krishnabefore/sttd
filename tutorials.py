"""Theory pages (a Flask blueprint).

  GET /learn                          all tutorials
  GET /learn/<section>                redirects to the section's first article
  GET /learn/<section>/<article>      one article, with sidebar, contents, code tabs and practice links

The content itself lives in the theory/ package."""
import re

from flask import Blueprint, abort, redirect, render_template, url_for
from markupsafe import Markup, escape

import theory
from db import query

bp = Blueprint('tutorials', __name__)


@bp.app_template_filter('inline')
def inline(text):
    """Escape, then turn `code` into <code> and **bold** into <strong>."""
    parts = escape(str(text or '')).split('`')
    out = []
    for i, part in enumerate(parts):
        if i % 2:
            out.append(f'<code>{part}</code>')
        else:
            out.append(re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', str(part)))
    return Markup(''.join(out))


def practice_problems(slugs):
    """Title and difficulty of the practice problems that exist in the database.
    The article still works if the database is down or a problem is not loaded."""
    if not slugs:
        return []
    try:
        marks = ','.join(['%s'] * len(slugs))
        rows = query(f'SELECT slug, title, difficulty, pattern, est_minutes FROM problems '
                     f'WHERE slug IN ({marks})', tuple(slugs))
    except Exception:
        return []
    by_slug = {r['slug']: r for r in rows}
    return [by_slug[s] for s in slugs if s in by_slug]


@bp.route('/learn')
def learn_index():
    return render_template('learn.html', sections=theory.SECTIONS)


@bp.route('/learn/<section>')
def section_home(section):
    sec = theory.get_section(section)
    if not sec or not sec['articles']:
        abort(404)
    return redirect(url_for('tutorials.article', section=section, slug=sec['articles'][0]['slug']))


@bp.route('/learn/<section>/<slug>')
def article(section, slug):
    sec, art, pos = theory.get_article(section, slug)
    if not art:
        abort(404)
    blocks, toc = theory.with_heading_ids(art)
    prev_art, next_art = theory.neighbours(sec, pos)
    return render_template(
        'article.html', section=sec, art=art, blocks=blocks, toc=toc,
        groups=theory.sidebar(sec), prev_art=prev_art, next_art=next_art,
        position=pos + 1, total=len(sec['articles']),
        practice=practice_problems(art.get('practice', [])),
        languages=theory.CODE_LANGUAGES)