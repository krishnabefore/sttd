"""Entry point for a public server (PythonAnywhere, gunicorn, uWSGI...). It sets safe settings, then loads the app.

  * DB_BACKEND=sqlite             the database is one file, so no MySQL server is needed
  * STUDYPATH_SECURE_COOKIES=1    login cookies only travel over https
  * STUDYPATH_DISABLE_RUN=1       running learner code is switched off (see README: Running code safely on a public server)
  * STUDYPATH_PUBLIC=1            once sandbox.py is installed, code only runs if the docker sandbox is on
  * STUDYPATH_CLIENT_IP_HEADER    the header holding the real visitor address (X-Real-IP on PythonAnywhere)

Each setting can still be overridden by a real environment variable of the same name."""
import os

DEFAULTS = {
    'DB_BACKEND': 'sqlite',
    'STUDYPATH_SECURE_COOKIES': '1',
    'STUDYPATH_DISABLE_RUN': '1',
    'STUDYPATH_PUBLIC': '1',
    'STUDYPATH_CLIENT_IP_HEADER': 'X-Real-IP',
}
for _name, _value in DEFAULTS.items():
    os.environ.setdefault(_name, _value)

from app import app as application  # noqa: E402
