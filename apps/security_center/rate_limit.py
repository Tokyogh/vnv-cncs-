"""Rate limiting helpers for the security center domain."""

from __future__ import annotations

import hashlib

from django.conf import settings
from django.core.cache import cache

from apps.security_center.models import SecurityPolicy


def _hash(value: str) -> str:
    return hashlib.sha256(f"{settings.SECRET_KEY}:{value}".encode("utf-8")).hexdigest()


def client_ip(request) -> str:
    if request is None:
        return "unknown"
    if getattr(settings, "VINOVA_TRUST_PROXY_HEADERS", False):
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if forwarded:
            return forwarded.split(",", 1)[0].strip()
    return request.META.get("REMOTE_ADDR", "") or "unknown"


def _keys(request, login: str):
    ip = client_ip(request)
    return [f"vinova:login:ip:{_hash(ip)}", f"vinova:login:pair:{_hash(ip + '|' + login.lower())}"]


def is_blocked(request, login: str) -> bool:
    policy = SecurityPolicy.current()
    return any(int(cache.get(key, 0) or 0) >= policy.login_attempts_per_ip for key in _keys(request, login))


def register_failure(request, login: str) -> None:
    policy = SecurityPolicy.current()
    timeout = max(60, policy.login_window_minutes * 60)
    for key in _keys(request, login):
        try:
            cache.incr(key)
        except ValueError:
            cache.set(key, 1, timeout=timeout)
        else:
            cache.touch(key, timeout=timeout)


def clear_failures(request, login: str) -> None:
    cache.delete_many(_keys(request, login))
