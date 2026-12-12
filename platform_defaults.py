"""Safe settings for Vercel. app.py imports this first, before anything reads the environment.

On Vercel (the VERCEL variable is set by Vercel itself) this:
  * switches code running off (no Docker there) and keeps it off even if a sandbox is installed later
  * makes login cookies https-only
  * reads the visitor address from X-Forwarded-For, which Vercel overwrites, so a visitor cannot invent it
  * uses MySQL, because a serverless disk is wiped, so SQLite would lose every account
  * refuses to start without STUDYPATH_SECRET_KEY, because each serverless copy would otherwise
    invent its own key and every login would break at random

Anything you set yourself in the Vercel dashboard wins over these defaults. Locally nothing changes."""
import os

DEFAULTS = {
    'DB_BACKEND': 'mysql',
    'STUDYPATH_SECURE_COOKIES': '1',
    'STUDYPATH_DISABLE_RUN': '1',
    'STUDYPATH_PUBLIC': '1',
    'STUDYPATH_CLIENT_IP_HEADER': 'X-Forwarded-For',
}


def apply(environ=None):
    env = os.environ if environ is None else environ
    if not env.get('VERCEL'):
        return
    for name, value in DEFAULTS.items():
        env.setdefault(name, value)
    if len(env.get('STUDYPATH_SECRET_KEY', '')) < 32:
        raise RuntimeError('Set STUDYPATH_SECRET_KEY in the Vercel project settings (Environment Variables) '
                           'to a random string of at least 32 characters. See DEPLOY.md.')


apply()
