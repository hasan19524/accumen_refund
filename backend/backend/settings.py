"""
backend/settings.py
--------------------
Django project settings.
All sensitive values come from config.py (which reads .env).
"""
 
import sys
from pathlib import Path
 
# Fix: BASE_DIR = backend/ (where manage.py lives)
# sys.path.insert ensures `config` is found directly from backend/
BASE_DIR_TEMP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR_TEMP))
from config import config
 
BASE_DIR = Path(__file__).resolve().parent.parent
 
SECRET_KEY = config.SECRET_KEY
DEBUG = config.DEBUG
ALLOWED_HOSTS = config.ALLOWED_HOSTS
 
INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "chat",
]
 
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]
 
ROOT_URLCONF = "backend.urls"
 
TEMPLATES = []  # No Django templates — frontend is a separate SPA
 
WSGI_APPLICATION = "backend.wsgi.application"
 
# No database needed — all data comes from rules.json
DATABASES = {}
 
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_TZ = True
 
STATIC_URL = "/static/"
 
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
 
# ── CORS (optional — uncomment if calling from a browser frontend) ─
INSTALLED_APPS += ["corsheaders"]
MIDDLEWARE.insert(0, "corsheaders.middleware.CorsMiddleware")
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_HEADERS = [
    "content-type",
    "x-api-key",
]