from __future__ import annotations

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q
from django.utils import timezone


class EmailOrUsernameBackend(ModelBackend):
    """Autenticación propia de Vinova Pro por usuario o correo.

    También aplica bloqueo básico por intentos fallidos. No reemplaza medidas de
    producción como rate limiting por IP, pero deja una capa inicial sólida desde
    desarrollo.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        login = (username or kwargs.get(UserModel.USERNAME_FIELD) or "").strip()
        if not login or password is None:
            return None

        user = (
            UserModel._default_manager.filter(Q(username__iexact=login) | Q(email__iexact=login))
            .select_related("branch")
            .first()
        )
        if user is None:
            return None

        if user.is_locked:
            return None

        if user.check_password(password) and self.user_can_authenticate(user):
            if user.failed_login_count:
                user.failed_login_count = 0
                user.locked_until = None
                user.save(update_fields=["failed_login_count", "locked_until"])
            return user

        max_attempts = getattr(settings, "VINOVA_LOGIN_MAX_ATTEMPTS", 5)
        lock_minutes = getattr(settings, "VINOVA_LOGIN_LOCK_MINUTES", 15)
        user.failed_login_count = min(user.failed_login_count + 1, max_attempts)
        update_fields = ["failed_login_count"]
        if user.failed_login_count >= max_attempts:
            user.locked_until = timezone.now() + timezone.timedelta(minutes=lock_minutes)
            update_fields.append("locked_until")
        user.save(update_fields=update_fields)
        return None
