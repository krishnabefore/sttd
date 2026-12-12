"""CogniPath - Flask server. The routes live in the blueprints."""
import platform_defaults  # noqa: F401  (first on purpose: sets safe defaults on Vercel)
import accounts
import hardening
from flask import Flask, render_template
from problems import bp as problems_bp
from tutorials import bp as tutorials_bp
from dashboard import bp as dashboard_bp
from planner import bp as planner_bp

import theory
from curriculum import GOALS, LANGUAGES
from db import query

app = Flask(__name__)
hardening.init_app(app)
accounts.init_app(app)
app.register_blueprint(tutorials_bp)   # /learn, the theory articles
app.register_blueprint(problems_bp)    # /problems, the judge and the tutor
app.register_blueprint(dashboard_bp)   # /path/<id>/dashboard
app.register_blueprint(planner_bp)     # /start (the wizard) and /path/<id> (the roadmap)


def home_stats():
    """Real numbers for the landing page. Falls back to 0 if the database is not reachable."""
    try:
        problems = query('SELECT COUNT(*) AS n FROM problems', one=True)['n']
    except Exception:
        problems = 0
    articles = sum(len(sec['articles']) for sec in theory.SECTIONS)
    return {'problems': problems, 'articles': articles, 'languages': len(LANGUAGES), 'goals': len(GOALS)}


@app.route('/')
def index():
    return render_template('home.html', stats=home_stats())


if __name__ == '__main__':
    app.run(debug=hardening.debug_enabled())
