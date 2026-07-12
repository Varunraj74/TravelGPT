"""
WSGI entry point for gunicorn.

gunicorn reads this file as:  gunicorn wsgi:app

The sys.path patch in app.py handles bare local imports (models,
extensions, routes, utils) when gunicorn's CWD is not this directory.
"""
from app import app  # noqa: F401  — 'app' is the WSGI callable

if __name__ == "__main__":
    app.run()
