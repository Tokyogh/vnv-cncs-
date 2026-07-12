from rest_framework.permissions import BasePermission


def can_view_quality(user) -> bool:
    return bool(
        user
        and user.is_authenticated
        and (user.is_superuser or user.has_perm_code("quality.view") or user.has_perm_code("quality.run"))
    )


def can_run_quality(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_superuser or user.has_perm_code("quality.run")))


class CanViewQuality(BasePermission):
    def has_permission(self, request, view):
        return can_view_quality(request.user)


class SessionQualityRunnerOnly(BasePermission):
    """QA nunca se dispara con clientes API de servicio ni comandos arbitrarios."""

    def has_permission(self, request, view):
        return not getattr(request, "api_client", None) and can_run_quality(request.user)
