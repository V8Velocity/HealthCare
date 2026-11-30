"""
WSGI config for swasthya_setu project.

Exposes the WSGI callable as:
  - `application` -- standard Django / Gunicorn name
  - `app`         -- required by Vercel @vercel/python runtime
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'swasthya_setu.settings')

application = get_wsgi_application()

# Vercel requires the callable to be named 'app'
app = application
