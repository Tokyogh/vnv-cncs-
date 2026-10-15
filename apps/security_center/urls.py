"""URL routing for the security center domain."""

from django.urls import path

from apps.security_center.views import AdminResetTwoFactorView, BackupCodesView, MySessionsView, RevokeSessionView, SecurePasswordChangeView, SecurityDashboardView, SecurityPolicyUpdateView, TwoFactorChallengeView, TwoFactorDisableView, TwoFactorSetupView

app_name = "security_center"
urlpatterns = [
    path("dashboard/security/", SecurityDashboardView.as_view(), name="dashboard"),
    path("dashboard/security/policy/", SecurityPolicyUpdateView.as_view(), name="policy"),
    path("security/2fa/setup/", TwoFactorSetupView.as_view(), name="two_factor_setup"),
    path("security/2fa/challenge/", TwoFactorChallengeView.as_view(), name="two_factor_challenge"),
    path("security/2fa/backup-codes/", BackupCodesView.as_view(), name="backup_codes"),
    path("security/2fa/disable/", TwoFactorDisableView.as_view(), name="two_factor_disable"),
    path("security/password/change/", SecurePasswordChangeView.as_view(), name="password_change"),
    path("security/sessions/", MySessionsView.as_view(), name="my_sessions"),
    path("security/sessions/<int:pk>/revoke/", RevokeSessionView.as_view(), name="revoke_session"),
    path("dashboard/security/users/<int:pk>/reset-2fa/", AdminResetTwoFactorView.as_view(), name="admin_reset_2fa"),
]
