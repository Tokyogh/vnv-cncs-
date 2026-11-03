"""ES: Ajustes seguros y exclusivamente locales para VINOVA PRO DEMO en Windows.

EN: Safe, local-only settings for VINOVA PRO DEMO on Windows.

Este módulo vive en el paquete del instalador y no modifica los ajustes de
producción. El lanzador proporciona secretos y rutas mediante variables de
entorno creadas en el equipo de demostración.

This module lives in the installer package and does not modify production
settings. The launcher provides secrets and paths through environment variables
created on the demonstration computer.
"""

from __future__ import annotations

import os
from pathlib import Path

from celery.schedules import crontab

from config.settings.base import *  # noqa: F403

DEBUG = False
ALLOWED_HOSTS = ["127.0.0.1", "localhost", "testserver"]
CSRF_TRUSTED_ORIGINS = [
    f"http://127.0.0.1:{os.environ['VINOVA_DEMO_APP_PORT']}",
    f"http://localhost:{os.environ['VINOVA_DEMO_APP_PORT']}",
]

# HTTP is intentionally limited to loopback for the offline presentation.
# HTTP se limita intencionalmente a loopback para la presentación offline.
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SESSION_COOKIE_NAME = "vinova_demo_session"
CSRF_COOKIE_NAME = "vinova_demo_csrf"
VINOVA_COOKIE_CONSENT_NAME = "vinova_demo_cookie_preferences"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"

DEMO_DATA_ROOT = Path(os.environ["VINOVA_DEMO_DATA_ROOT"]).resolve()
STATIC_ROOT = DEMO_DATA_ROOT / "staticfiles"
MEDIA_ROOT = DEMO_DATA_ROOT / "media"
PRIVATE_STORAGE_ROOT = DEMO_DATA_ROOT / "private"
VINOVA_QA_REPORT_ROOT = PRIVATE_STORAGE_ROOT / "qa_reports"
STORAGE_BACKEND = "local"
PRIVATE_STORAGE_BACKEND = "local"

# No demo action may send mail or telemetry to an external service.
# Ninguna acción demo puede enviar correo o telemetría a un servicio externo.
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
SENTRY_DSN = ""
CLOUDINARY_CLOUD_NAME = ""
CLOUDINARY_API_KEY = ""
CLOUDINARY_API_SECRET = ""
S3_ENDPOINT_URL = ""
S3_ACCESS_KEY_ID = ""
S3_SECRET_ACCESS_KEY = ""
S3_BUCKET_NAME = ""
MAPTILER_PUBLIC_KEY = ""
VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS = False

VINOVA_ENVIRONMENT = "demo"
VINOVA_REQUIRE_CELERY_READY = False
VINOVA_BACKUP_SYNC_FALLBACK = False
VINOVA_AUTOMATED_BACKUPS_ENABLED = False
VINOVA_QA_EXECUTION_ENABLED = False
VINOVA_QA_AUTOMATED_ENABLED = False
VINOVA_API_DOCS_PUBLIC = False

# Only local, non-destructive periodic work runs in the demo. Dedicated webhook,
# backup and QA queues are intentionally not consumed by the packaged worker.
# La demo solo ejecuta tareas periódicas locales y no destructivas. El worker
# incluido no consume las colas dedicadas de webhooks, backups ni QA.
CELERY_BEAT_SCHEDULE = {
    "vinova-sales-expiry-scheduler": {
        "task": "apps.sales.tasks.expire_overdue_sales",
        "schedule": 300,
    },
    "vinova-system-heartbeat": {
        "task": "apps.common.tasks.system_heartbeat",
        "schedule": 60,
    },
    "vinova-daily-operational-checkpoint": {
        "task": "apps.common.tasks.system_heartbeat",
        "schedule": crontab(hour=3, minute=0),
    },
}
