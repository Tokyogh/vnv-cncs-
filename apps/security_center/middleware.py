"""Request and response middleware for the security center domain."""

from __future__ import annotations

import secrets

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.utils import timezone

from apps.security_center.models import SecurityPolicy
from apps.security_center.services import get_security_profile, password_is_expired, register_session


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.csp_nonce = secrets.token_urlsafe(18)
        response = self.get_response(request)
        response.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
        response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        response.setdefault("Cross-Origin-Resource-Policy", "same-site")
        response.setdefault("X-Permitted-Cross-Domain-Policies", "none")
        response.setdefault(
            "Content-Security-Policy",
            "; ".join(
                [
                    "default-src 'self'",
                    "script-src 'self' https://unpkg.com",
                    f"style-src 'self' https://unpkg.com 'nonce-{request.csp_nonce}'",
                    "style-src-attr 'unsafe-inline'",
                    "img-src 'self' data: blob: https://api.maptiler.com",
                    "font-src 'self'",
                    "connect-src 'self' https://api.maptiler.com",
                    "media-src 'self' blob:",
                    "worker-src 'self' blob:",
                    "object-src 'none'",
                    "frame-src 'none'",
                    "frame-ancestors 'none'",
                    "base-uri 'self'",
                    "form-action 'self'",
                ]
            ),
        )
        return response


class SecurityEnforcementMiddleware:
    EXEMPT_PREFIXES = (
        "/static/",
        "/media/",
        "/accounts/login/",
        "/accounts/logout/",
        "/security/2fa/challenge/",
        "/security/2fa/setup/",
        "/security/password/change/",
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (
            not getattr(request, "user", None)
            or not request.user.is_authenticated
            or request.path.startswith(self.EXEMPT_PREFIXES)
        ):
            return self.get_response(request)

        policy = SecurityPolicy.current()
        now = timezone.now()
        last_activity = request.session.get("vinova_last_activity")
        if last_activity:
            try:
                previous = timezone.datetime.fromisoformat(last_activity)
                if timezone.is_naive(previous):
                    previous = timezone.make_aware(previous)
                if previous <= now - timezone.timedelta(minutes=policy.session_idle_minutes):
                    logout(request)
                    messages.warning(request, "Tu sesión terminó por inactividad.")
                    return redirect("accounts:login")
            except (TypeError, ValueError):
                pass
        request.session["vinova_last_activity"] = now.isoformat()

        tracked = register_session(request=request, user=request.user)
        if tracked.revoked_at:
            logout(request)
            messages.warning(request, "Esta sesión fue revocada por seguridad.")
            return redirect("accounts:login")
        absolute_minutes = max(1, int(getattr(settings, "VINOVA_SESSION_ABSOLUTE_MINUTES", 480)))
        if tracked.created_at <= now - timezone.timedelta(minutes=absolute_minutes):
            logout(request)
            messages.warning(request, "Tu sesión alcanzó su duración máxima.")
            return redirect("accounts:login")

        if request.user.must_change_password or password_is_expired(request.user, policy):
            messages.warning(request, "Debes actualizar tu contraseña antes de continuar.")
            return redirect("security_center:password_change")

        profile = get_security_profile(request.user)
        required = profile.is_two_factor_required(policy)
        if required and not profile.two_factor_enabled:
            messages.warning(request, "Tu cuenta administrativa debe configurar autenticación en dos pasos.")
            return redirect("security_center:two_factor_setup")
        if profile.two_factor_enabled and not request.session.get("vinova_2fa_verified"):
            request.session["vinova_2fa_next"] = request.get_full_path()
            return redirect("security_center:two_factor_challenge")

        return self.get_response(request)
