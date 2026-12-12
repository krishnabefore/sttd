# Putting CogniPath on Vercel

Vercel runs the site as a serverless function. Its disk is wiped between visits, so the data (accounts,
progress, problems) lives in a MySQL database somewhere else. Running learner code stays OFF on Vercel
(there is no Docker there); everything else works.

1. Make a MySQL database, for example TiDB Cloud Starter (free). Note host, port (4000), user, password.
2. From your computer, put the content into it (PowerShell):
       $env:DB_BACKEND="mysql"; $env:DB_HOST="..."; $env:DB_PORT="4000"
       $env:DB_USER="..."; $env:DB_PASSWORD="..."; $env:DB_NAME="studypath"
       python seed.py
3. In Vercel: Add New > Project > import the GitHub repository. Under Environment Variables add
   DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME and STUDYPATH_SECRET_KEY (random, 32+ characters).
   The other safe settings are filled in by platform_defaults.py.
4. After changing anything in static/, run  python sync_public.py  and commit public/.
