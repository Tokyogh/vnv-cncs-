"""ES: Este módulo implementa el componente rate limit para el dominio de infraestructura compartida.

EN: This module implements the rate limit component for the common domain.

Contexto existente / Existing context:
Rate limiting helpers for the common domain.
"""

import hashlib
import logging

from django.conf import settings
from django.core.cache import cache
from django.shortcuts import render


logger = logging.getLogger(__name__)


def _client_ip(request):
    if getattr(settings, "VINOVA_TRUST_PROXY_HEADERS", False):
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if forwarded:
            return forwarded.split(",", 1)[0].strip()
    return request.META.get("REMOTE_ADDR", "") or "unknown"


def _rate_limit_key(*, scope: str, client_ip: str, client_identity: str = "") -> str:
    identity = hashlib.sha256(
        f"{settings.SECRET_KEY}:{scope}:{client_ip}:{client_identity}".encode()
    ).hexdigest()
    return f"vinova:public-form:{scope}:{identity}"


def public_rate_limit_exceeded(
    request,
    *,
    scope,
    client_identity="",
    limit=None,
    window=None,
):
    limit = max(
        1,
        int(limit or getattr(settings, "VINOVA_PUBLIC_FORM_MAX_SUBMISSIONS", 8)),
    )
    window = max(
        60,
        int(window or getattr(settings, "VINOVA_PUBLIC_FORM_WINDOW_SECONDS", 3600)),
    )
    key = _rate_limit_key(
        scope=scope,
        client_ip=_client_ip(request),
        client_identity=str(client_identity),
    )
    try:
        if cache.add(key, 1, timeout=window):
            return False
        return int(cache.incr(key)) > limit
    except Exception:
        logger.exception("Public form rate-limit cache unavailable", extra={"scope": scope})
        return False


def clear_public_rate_limit(*, scope: str, client_ip: str, client_identity: str = "") -> bool:
    """ES: Elimina exclusivamente una cuota conocida sin vaciar la caché.

    EN: Deletes only one known quota without flushing the cache.
    """

    return bool(
        cache.delete(
            _rate_limit_key(
                scope=scope,
                client_ip=client_ip,
                client_identity=client_identity,
            )
        )
    )


def public_rate_limited_response(request, *, retry_after=None):
    retry_after = max(
        60,
        int(
            retry_after
            or getattr(settings, "VINOVA_PUBLIC_FORM_WINDOW_SECONDS", 3600)
        ),
    )
    response = render(
        request,
        "errors/rate_limited.html",
        {"retry_after": retry_after},
        status=429,
    )
    response["Retry-After"] = str(retry_after)
    return response
