"""WSGI entry point for production servers (gunicorn, uWSGI, etc.)."""

from app import app

# gunicorn looks for `app` by default:  gunicorn wsgi:app
