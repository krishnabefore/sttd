"""StudyPath - Flask server. The routes live in the blueprints."""
import accounts
import hardening
from flask import Flask, render_template
from problems import bp as problems_bp
from tutorials import bp as tutorials_bp
from dashboard import bp as dashboard_bp
from planner import bp as planner_bp

app = Flask(__name__)
hardening.init_app(app)
accounts.init_app(app)
app.register_blueprint(tutorials_bp)   # /learn, the theory articles
app.register_blueprint(problems_bp)    # /problems, the judge and the tutor
app.register_blueprint(dashboard_bp)   # /path/<id>/dashboard
app.register_blueprint(planner_bp)     # /start (the wizard) and /path/<id> (the roadmap)


@app.route('/')
def index():
    return render_template('home.html')


if __name__ == '__main__':
    app.run(debug=hardening.debug_enabled())
