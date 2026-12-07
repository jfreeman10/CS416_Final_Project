Ticketmaster Final Project - CS 416

LOCAL SETUP (Fedora/Linux, Python 3.10 or newer)
Open this directory in PyCharm and use its terminal:
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export TICKETMASTER_API_KEY='YOUR_EXISTING_HW4_API_KEY'
python manage.py migrate
python manage.py test
python manage.py runserver
Open http://127.0.0.1:8000/

Search Music / Hartford or Sports / Hartford. Open Comments on an event,
post a comment, read it, edit it and delete it. Comments are stored in SQLite.
The same browser session can edit or delete its own comments; other visitors
can read them. Clearing browser cookies removes access to editing old comments.
Existing progress-report admin comments have no browser owner.
Dark mode is saved in localStorage. No optional account system is included.

PYTHONANYWHERE DEPLOYMENT (general setup; use course deployment slides)
Push the source to a GitHub repository without secrets or database files.
In a PythonAnywhere Bash console clone the repository, then cd to the directory
containing manage.py. Create a virtual environment using the Python version
selected in the Web tab, activate it, and install requirements.txt.
Set TICKETMASTER_API_KEY, DJANGO_SECRET_KEY (a unique random secret),
DJANGO_DEBUG=False and DJANGO_ALLOWED_HOSTS=YOURUSERNAME.pythonanywhere.com
in the console before running migrate and collectstatic --noinput.
Create a manual Python web app in the Web tab. Set the virtualenv path.
Edit its WSGI configuration to add the project directory to sys.path, set
DJANGO_SETTINGS_MODULE to ticketmaster.settings, set the four environment
variables above (before get_wsgi_application), and load the WSGI application.
Map /static/ to the absolute project/staticfiles directory in the Web tab.
Reload the app and test search, dark mode, and all four comment operations.
Use HTTPS. Do not commit the WSGI secrets. Hosting access to Ticketmaster
must be tested; if outbound requests are blocked, consult the hosting provider
or use another supported host. No deployment has been performed here.

AI assistance: ChatGPT generated the Django progress-report conversion and
final-project additions, including comment views/forms, templates, dark mode,
settings and tests. Review and disclose the actual assistance in your own report.
The report, recording and self-evaluation are separate submissions.
