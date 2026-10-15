"""Django admin registrations for the security center domain."""

from django.contrib import admin
from apps.security_center.models import ActiveSession, PasswordHistory, SecurityPolicy, UserSecurityProfile

@admin.register(SecurityPolicy)
class SecurityPolicyAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "min_password_length", "password_max_age_days", "session_idle_minutes")

@admin.register(UserSecurityProfile)
class UserSecurityProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "two_factor_enabled", "two_factor_confirmed_at", "last_two_factor_at")
    readonly_fields = ("encrypted_totp_secret", "backup_code_hashes")

@admin.register(ActiveSession)
class ActiveSessionAdmin(admin.ModelAdmin):
    list_display = ("user", "session_reference", "last_seen_at", "revoked_at")
    search_fields = ("user__username", "user__email")

    @admin.display(description="Referencia")
    def session_reference(self, obj):
        import hashlib
        return hashlib.sha256(obj.session_key.encode("utf-8")).hexdigest()[:12]

@admin.register(PasswordHistory)
class PasswordHistoryAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at")
    readonly_fields = ("encoded_password",)
