import os
from django.core.exceptions import ImproperlyConfigured
from .base import *  # noqa: F403
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', '')
if len(SECRET_KEY) < 50 or SECRET_KEY.startswith('local-only'):
    raise ImproperlyConfigured('Set a strong DJANGO_SECRET_KEY')
if os.getenv('POSTGRES_PASSWORD', '') in ('', 'localdev'):
    raise ImproperlyConfigured('Set a non-default database password')
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True
