"""ES: Configuración cerrada para la distribución local VINOVA Portable.

EN: Closed configuration for the local VINOVA Portable distribution.

Mantiene DEBUG desactivado y todos los controles de aplicación, pero permite
HTTP exclusivamente en loopback porque el laboratorio no dispone de una PKI.
It keeps DEBUG disabled and every application control, but permits HTTP only
on loopback because the lab has no PKI.
"""
from __future__ import annotations

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403


DEBUG = False
if VINOVA_ENVIRONMENT != "portable":  # noqa: F405
    raise ImproperlyConfigured("config.settings.portable exige VINOVA_ENVIRONMENT=portable.")

_PORTABLE_HOSTS = {"localhost", "127.0.0.1", "[::1]"}
if not ALLOWED_HOSTS or not set(ALLOWED_HOSTS).issubset(_PORTABLE_HOSTS):  # noqa: F405
    raise ImproperlyConfigured("VINOVA Portable solo permite hosts loopback explícitos.")

# ES: El tráfico queda publicado únicamente en 127.0.0.1 por Docker Compose.
# EN: Docker Compose publishes traffic only on 127.0.0.1.
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
SESSION_COOKIE_NAME = "vinova_portable_session"
SESSION_COOKIE_PATH = "/"
SESSION_COOKIE_DOMAIN = None
CSRF_COOKIE_SECURE = False
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_NAME = "vinova_portable_csrf"
CSRF_COOKIE_PATH = "/"
CSRF_COOKIE_DOMAIN = None
VINOVA_COOKIE_CONSENT_NAME = "vinova_portable_cookie_preferences"
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
SECURE_PROXY_SSL_HEADER = None
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"

# ES: Conserva nombres estáticos con hash y servicios operativos completos.
# EN: Preserve hashed static names and complete operational services.
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage",
    },
}
VINOVA_BACKUP_SYNC_FALLBACK = False
VINOVA_REQUIRE_CELERY_READY = True
VINOVA_API_DOCS_PUBLIC = False
SENTRY_DSN = ""

if not SECRET_KEY or SECRET_KEY.startswith("unsafe-"):  # noqa: F405
    raise ImproperlyConfigured("SECRET_KEY debe conservarse en VINOVA Portable.")
if (
    len(VINOVA_API_TOKEN_PEPPER) < 32  # noqa: F405
    or VINOVA_API_TOKEN_PEPPER.startswith("change-me")  # noqa: F405
    or VINOVA_API_TOKEN_PEPPER == SECRET_KEY  # noqa: F405
):
    raise ImproperlyConfigured("VINOVA_API_TOKEN_PEPPER debe conservar un secreto independiente.")
if VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS:  # noqa: F405
    raise ImproperlyConfigured("VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS debe permanecer desactivado.")
