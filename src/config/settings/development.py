"""
Configurações para ambiente de desenvolvimento.
"""

from pathlib import Path

import dj_database_url
from decouple import config

from .base import *  # noqa: F403

DEBUG = config("DJANGO_DEBUG", default=True, cast=bool)

ALLOWED_HOSTS = config(
    "DJANGO_ALLOWED_HOSTS",
    default="localhost,127.0.0.1",
    cast=lambda v: [s.strip() for s in v.split(",")],
)

BASE_DIR = Path(__file__).resolve().parent.parent.parent

DATABASE_URL = config(
    "DATABASE_URL",
    default=f"sqlite:///{BASE_DIR}/db.sqlite3",
)

DATABASES = {"default": dj_database_url.config(default=DATABASE_URL)}

SECRET_KEY = config("DJANGO_SECRET_KEY")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
}
