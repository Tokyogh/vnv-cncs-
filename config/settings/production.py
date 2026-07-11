from .base import *  # noqa
DEBUG = False
SECURE_SSL_REDIRECT = env.bool('SECURE_SSL_REDIRECT', default=True)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = env.int('SECURE_HSTS_SECONDS', default=31536000)
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
if not SECRET_KEY or SECRET_KEY.startswith('unsafe-'):
    raise RuntimeError('SECRET_KEY debe configurarse en producción')

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https') if VINOVA_TRUST_PROXY_HEADERS else None
SECURE_CROSS_ORIGIN_OPENER_POLICY = 'same-origin'
