"""Persistent domain models and database constraints for the security center domain."""

from __future__ import annotations

from django.db import models
from django.utils import timezone

from apps.common.models import TimeStampedModel


class SecurityPolicy(TimeStampedModel):
    name = models.CharField(max_length=120, default="Política principal")
    is_active = models.BooleanField(default=True, db_index=True)
    min_password_length = models.PositiveSmallIntegerField(default=12)
    require_uppercase = models.BooleanField(default=False)
    require_lowercase = models.BooleanField(default=False)
    require_digit = models.BooleanField(default=False)
    require_symbol = models.BooleanField(default=False)
    password_max_age_days = models.PositiveSmallIntegerField(default=0)
    password_history_count = models.PositiveSmallIntegerField(default=5)
    session_idle_minutes = models.PositiveSmallIntegerField(default=30)
    max_active_sessions = models.PositiveSmallIntegerField(default=3)
    login_attempts_per_ip = models.PositiveSmallIntegerField(default=10)
    login_window_minutes = models.PositiveSmallIntegerField(default=15)
    require_2fa_for_superusers = models.BooleanField(default=False)
    require_2fa_for_admin_roles = models.BooleanField(default=False)
    admin_role_level_threshold = models.PositiveSmallIntegerField(default=10)

    class Meta:
        verbose_name = "Política de seguridad"
        verbose_name_plural = "Políticas de seguridad"
        ordering = ["-is_active", "name"]

    def __str__(self):
        return self.name

    @classmethod
    def current(cls):
        policy = cls.objects.filter(is_active=True).order_by("pk").first()
        if policy:
            return policy
        return cls.objects.create()


class UserSecurityProfile(TimeStampedModel):
    user = models.OneToOneField("accounts.User", on_delete=models.CASCADE, related_name="security_profile")
    two_factor_enabled = models.BooleanField(default=False, db_index=True)
    encrypted_totp_secret = models.TextField(blank=True)
    backup_code_hashes = models.JSONField(default=list, blank=True)
    two_factor_confirmed_at = models.DateTimeField(null=True, blank=True)
    last_two_factor_at = models.DateTimeField(null=True, blank=True)
    backup_codes_generated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Perfil de seguridad"
        verbose_name_plural = "Perfiles de seguridad"

    def __str__(self):
        return f"Seguridad de {self.user}"

    def is_two_factor_required(self, policy=None):
        policy = policy or SecurityPolicy.current()
        if self.user.is_superuser and policy.require_2fa_for_superusers:
            return True
        if policy.require_2fa_for_admin_roles:
            return self.user.user_roles.filter(
                is_active=True,
                role__is_active=True,
                role__level__lte=policy.admin_role_level_threshold,
            ).exists()
        return False


class PasswordHistory(TimeStampedModel):
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="password_history")
    encoded_password = models.CharField(max_length=255)

    class Meta:
        verbose_name = "Historial de contraseña"
        verbose_name_plural = "Historial de contraseñas"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "-created_at"])]


class ActiveSession(TimeStampedModel):
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="tracked_sessions")
    session_key = models.CharField(max_length=64, unique=True, db_index=True)
    ip_hash = models.CharField(max_length=64, blank=True, db_index=True)
    user_agent = models.CharField(max_length=500, blank=True)
    last_seen_at = models.DateTimeField(default=timezone.now, db_index=True)
    two_factor_verified_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True, db_index=True)
    revoke_reason = models.CharField(max_length=180, blank=True)

    class Meta:
        verbose_name = "Sesión activa"
        verbose_name_plural = "Sesiones activas"
        ordering = ["-last_seen_at"]
        indexes = [models.Index(fields=["user", "revoked_at", "-last_seen_at"])]

    @property
    def is_active(self):
        return self.revoked_at is None
