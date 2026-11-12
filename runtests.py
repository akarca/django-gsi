"""python runtests.py  — runs the tests against an in-memory SQLite database."""
import sys

import django
from django.conf import settings

settings.configure(
    DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
    INSTALLED_APPS=[
        "django.contrib.auth",
        "django.contrib.contenttypes",
        "django.contrib.sessions",
        "django.contrib.messages",
        "gsi",
    ],
    MIDDLEWARE=[
        "django.contrib.sessions.middleware.SessionMiddleware",
        "django.contrib.auth.middleware.AuthenticationMiddleware",
        "django.contrib.messages.middleware.MessageMiddleware",
    ],
    ROOT_URLCONF="tests.urls",
    SECRET_KEY="test",
    USE_TZ=True,
)
django.setup()

from django.test.utils import get_runner  # noqa: E402

sys.exit(bool(get_runner(settings)().run_tests(["tests"])))
