from pathlib import Path
import environ

BASE_DIR = Path(__file__).resolve().parent.parent.parent

env = environ.Env(
    DEBUG=(bool, False),
    SECRET_KEY=(str, 'unsafe-local-dev-key-change-me'),
    ALLOWED_HOSTS=(list, ['localhost', '127.0.0.1']),
    CSRF_TRUSTED_ORIGINS=(list, []),
    DATABASE_URL=(str, 'postgres://vinova:vinova@db:5432/vinova_pro'),
    REDIS_URL=(str, 'redis://redis:6379/0'),
    EMAIL_PORT=(int, 1025),
)
if (BASE_DIR / '.env').exists():
    environ.Env.read_env(BASE_DIR / '.env')

SECRET_KEY = env('SECRET_KEY')
DEBUG = env('DEBUG')
ALLOWED_HOSTS = env('ALLOWED_HOSTS')
CSRF_TRUSTED_ORIGINS = env('CSRF_TRUSTED_ORIGINS')

INSTALLED_APPS = [
    'django.contrib.admin', 'django.contrib.auth', 'django.contrib.contenttypes', 'django.contrib.sessions',
    'django.contrib.messages', 'django.contrib.staticfiles', 'rest_framework', 'django_filters', 'drf_spectacular',
    'apps.common.apps.CommonConfig', 'apps.accounts.apps.AccountsConfig', 'apps.companies.apps.CompaniesConfig', 'apps.branches.apps.BranchesConfig', 'apps.vehicles.apps.VehiclesConfig', 'apps.inventory.apps.InventoryConfig',
    'apps.customers.apps.CustomersConfig', 'apps.sales.apps.SalesConfig', 'apps.invoices.apps.InvoicesConfig', 'apps.documents.apps.DocumentsConfig', 'apps.notifications.apps.NotificationsConfig', 'apps.reports.apps.ReportsConfig',
    'apps.enterprise.apps.EnterpriseConfig', 'apps.sri_integration.apps.SriIntegrationConfig', 'apps.imports.apps.ImportsConfig',
    'apps.leads.apps.LeadsConfig', 'apps.analytics.apps.AnalyticsConfig', 'apps.audit.apps.AuditConfig',
    'apps.continuity.apps.ContinuityConfig', 'apps.privacy.apps.PrivacyConfig', 'apps.security_center.apps.SecurityCenterConfig', 'apps.dashboard.apps.DashboardConfig', 'apps.api.apps.ApiConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'apps.security_center.middleware.SecurityHeadersMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'apps.audit.middleware.AuditRequestMiddleware',
    'apps.security_center.middleware.SecurityEnforcementMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'
TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [BASE_DIR / 'templates'],
    'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.debug', 'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth', 'django.contrib.messages.context_processors.messages',
        'apps.enterprise.context_processors.enterprise_public_context',
    ]},
}]
WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'
DATABASES = {'default': env.db('DATABASE_URL')}
AUTH_USER_MODEL = 'accounts.User'
AUTHENTICATION_BACKENDS = ['apps.accounts.backends.EmailOrUsernameBackend']
VINOVA_LOGIN_MAX_ATTEMPTS = env.int('VINOVA_LOGIN_MAX_ATTEMPTS', default=5)
VINOVA_LOGIN_LOCK_MINUTES = env.int('VINOVA_LOGIN_LOCK_MINUTES', default=15)
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'accounts:profile'
LOGOUT_REDIRECT_URL = 'accounts:login'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
    {'NAME': 'apps.security_center.passwords.VinovaPasswordPolicyValidator'},
]

LANGUAGE_CODE = 'es-ec'
TIME_ZONE = 'America/Guayaquil'
USE_I18N = True
USE_TZ = True
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
PRIVATE_STORAGE_ROOT = Path(env('PRIVATE_STORAGE_ROOT', default=str(BASE_DIR / 'private')))
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = env('EMAIL_HOST', default='mailpit')
EMAIL_PORT = env('EMAIL_PORT')
EMAIL_HOST_USER = env('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = env('EMAIL_HOST_PASSWORD', default='')
EMAIL_USE_TLS = env.bool('EMAIL_USE_TLS', default=False)
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL', default='Vinova Pro <no-reply@localhost>')

CACHES = {'default': {'BACKEND': 'django.core.cache.backends.redis.RedisCache', 'LOCATION': env('REDIS_URL')}}
CELERY_BROKER_URL = env('REDIS_URL')
CELERY_RESULT_BACKEND = env('REDIS_URL')
CELERY_TIMEZONE = TIME_ZONE

REST_FRAMEWORK = {
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.IsAuthenticated'],
    'DEFAULT_AUTHENTICATION_CLASSES': ['rest_framework.authentication.SessionAuthentication'],
    'DEFAULT_FILTER_BACKENDS': ['django_filters.rest_framework.DjangoFilterBackend', 'rest_framework.filters.SearchFilter', 'rest_framework.filters.OrderingFilter'],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 25,
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {'anon': '60/hour', 'user': '1200/hour'},
}
SPECTACULAR_SETTINGS = {
    'TITLE': 'Vinova Pro API',
    'VERSION': '0.19.0',
    'ENUM_NAME_OVERRIDES': {
        'LeadStatusEnum': 'apps.leads.models.Lead.Status',
        'SaleStatusEnum': 'apps.sales.models.SaleRecord.Status',
        'InvoiceStatusEnum': 'apps.invoices.models.InvoiceRecord.Status',
    },
}

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SAMESITE = 'Lax'
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
X_FRAME_OPTIONS = 'DENY'
VINOVA_MAX_UPLOAD_MB = 25

VINOVA_TRUST_PROXY_HEADERS = env.bool("VINOVA_TRUST_PROXY_HEADERS", default=False)
