#!/bin/sh
# Just a reminder to myself: entrypoint script cause docker runs the last command and I need to do migrations THEN do runserver which is really stupid but whatever.

python manage.py migrate && exec python manage.py runserver 0.0.0.0:8000
