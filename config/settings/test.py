from .base import *  # noqa: F403

DEBUG = False
ALLOWED_HOSTS = ["testserver", "localhost", "127.0.0.1"]

TEST_DATABASE_URL = env("TEST_DATABASE_URL", default="")  # noqa: F405
if TEST_DATABASE_URL:
    DATABASES = {"default": env.db("TEST_DATABASE_URL")}  # noqa: F405
else:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "test.sqlite3"}}  # noqa: F405
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
VINOVA_BACKUP_SYNC_FALLBACK = False
VINOVA_REQUIRE_CELERY_READY = False
VINOVA_API_DOCS_PUBLIC = False
