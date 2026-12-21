"""Entry point for both the flask command and Gunicorn (wsgi:app)."""

import os

from app import create_app

app = create_app(os.getenv("APP_CONFIG", "development"))
