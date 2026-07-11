import os

from django.conf import settings
from django.core.checks import Error, Warning, register


@register("security")
def vinova_security_checks(app_configs, **kwargs):
    issues = []
    settings_module = os.environ.get("DJANGO_SETTINGS_MODULE", "")
    production_mode = settings_module.endswith(".production")
    if production_mode and str(settings.SECRET_KEY).startswith("unsafe-"):
        issues.append(Error("SECRET_KEY insegura en producción.", id="vinova_security.E001"))
    if production_mode and not getattr(settings, "SESSION_COOKIE_SECURE", False):
        issues.append(Error("SESSION_COOKIE_SECURE debe estar activo.", id="vinova_security.E002"))
    if production_mode and not getattr(settings, "CSRF_COOKIE_SECURE", False):
        issues.append(Error("CSRF_COOKIE_SECURE debe estar activo.", id="vinova_security.E003"))
    if not getattr(settings, "SECURE_CONTENT_TYPE_NOSNIFF", False):
        issues.append(Warning("SECURE_CONTENT_TYPE_NOSNIFF no está activo.", id="vinova_security.W001"))
    return issues
