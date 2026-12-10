"""ES: Transporte SMTP y enlaces públicos seguros compartidos por VINOVA.

EN: Shared secure SMTP transport and public links for VINOVA.
"""

from __future__ import annotations

import hashlib
import ipaddress
import logging
import re
import smtplib
import time
from dataclasses import dataclass
from urllib.parse import urljoin, urlparse

from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import ImproperlyConfigured
from django.core.mail import EmailMultiAlternatives

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class EmailSendResult:
    """ES: Resultado no sensible; aceptado no significa entregado. EN: Non-sensitive result; accepted is not delivered."""

    accepted: bool
    message_id: str
    attempts: int
    error_code: str = ""
    transient: bool = False
    duplicate: bool = False


def validate_public_base_url(value: str, *, require_https: bool) -> str:
    """ES: Normaliza un origen público y rechaza loopback/credenciales. EN: Normalizes a public origin and rejects loopback/credentials."""

    candidate = (value or "").strip().rstrip("/")
    if not candidate:
        raise ValueError("VINOVA_PUBLIC_BASE_URL no está configurado.")
    parsed = urlparse(candidate)
    if parsed.scheme not in ({"https"} if require_https else {"http", "https"}):
        raise ValueError("VINOVA_PUBLIC_BASE_URL debe usar HTTPS para correo externo.")
    if not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("VINOVA_PUBLIC_BASE_URL debe ser un origen sin credenciales, consulta ni fragmento.")
    if parsed.path not in {"", "/"}:
        raise ValueError("VINOVA_PUBLIC_BASE_URL no puede contener una ruta.")
    hostname = parsed.hostname.rstrip(".").lower()
    if hostname == "localhost" or hostname.endswith((".localhost", ".local")):
        raise ValueError("VINOVA_PUBLIC_BASE_URL no puede apuntar a localhost.")
    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        pass
    else:
        if not address.is_global:
            raise ValueError("VINOVA_PUBLIC_BASE_URL debe apuntar a una dirección pública.")
    return f"{parsed.scheme}://{parsed.netloc}"


def public_email_origin(*, request=None) -> str:
    """ES: Resuelve el origen canónico; Brevo nunca cae a localhost. EN: Resolves the canonical origin; Brevo never falls back to localhost."""

    configured = str(getattr(settings, "VINOVA_PUBLIC_BASE_URL", "") or "").strip()
    transport = str(getattr(settings, "VINOVA_EMAIL_TRANSPORT", "mailpit") or "").strip().lower()
    if configured:
        return validate_public_base_url(configured, require_https=transport == "brevo")
    if transport == "brevo":
        raise ImproperlyConfigured("Brevo requiere VINOVA_PUBLIC_BASE_URL con un origen HTTPS público.")
    if request is None:
        raise ImproperlyConfigured("No existe una petición para formar el enlace local de correo.")
    return request.build_absolute_uri("/").rstrip("/")


def build_public_email_url(path: str, *, request=None) -> str:
    """ES: Une una ruta interna al origen canónico sin permitir destinos externos. EN: Joins an internal path to the canonical origin without external targets."""

    parsed = urlparse(path or "")
    if parsed.scheme or parsed.netloc:
        raise ValueError("La ruta de correo debe ser interna.")
    normalized_path = "/" + (path or "").lstrip("/")
    return urljoin(public_email_origin(request=request) + "/", normalized_path.lstrip("/"))


def _message_id(idempotency_key: str) -> str:
    opaque = hashlib.sha256(idempotency_key.encode("utf-8")).hexdigest()[:40]
    domain = re.sub(
        r"[^A-Za-z0-9.-]",
        "",
        str(getattr(settings, "VINOVA_EMAIL_MESSAGE_ID_DOMAIN", "localhost")),
    ) or "localhost"
    return f"<vinova-{opaque}@{domain}>"


def _smtp_error(exc: Exception) -> tuple[str, bool]:
    if isinstance(exc, smtplib.SMTPResponseException):
        code = int(getattr(exc, "smtp_code", 0) or 0)
        return f"smtp_{code}" if code else exc.__class__.__name__, 400 <= code < 500
    transient_types = (
        smtplib.SMTPServerDisconnected,
        smtplib.SMTPConnectError,
        TimeoutError,
        ConnectionError,
        OSError,
    )
    return exc.__class__.__name__[:80], isinstance(exc, transient_types)


def send_transactional_email(
    *,
    subject: str,
    body: str,
    recipients: list[str],
    idempotency_key: str,
    html_body: str = "",
    max_attempts: int = 2,
    deduplication_seconds: int = 60,
) -> EmailSendResult:
    """ES: Envía con Message-ID estable, reintentos acotados y logs sin datos sensibles.

    EN: Sends with a stable Message-ID, bounded retries, and logs without sensitive data.
    """

    if not idempotency_key or not recipients:
        raise ValueError("El correo transaccional requiere destinatario y clave idempotente.")
    message_id = _message_id(idempotency_key)
    digest = hashlib.sha256(idempotency_key.encode("utf-8")).hexdigest()
    accepted_cache_key = f"vinova:email:accepted:{digest}"
    if deduplication_seconds > 0 and cache.get(accepted_cache_key):
        logger.info("email.smtp.duplicate_suppressed message_id=%s", message_id)
        return EmailSendResult(True, message_id, 0, duplicate=True)

    attempts = max(1, min(int(max_attempts), 3))
    for attempt in range(1, attempts + 1):
        email = EmailMultiAlternatives(
            subject=subject,
            body=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=recipients,
            headers={"Message-ID": message_id},
        )
        if html_body:
            email.attach_alternative(html_body, "text/html")
        try:
            sent = email.send(fail_silently=False)
        except Exception as exc:  # SMTP/backend boundary.
            error_code, transient = _smtp_error(exc)
            logger.warning(
                "email.smtp.rejected message_id=%s attempt=%s error=%s transient=%s",
                message_id,
                attempt,
                error_code,
                transient,
            )
            if transient and attempt < attempts:
                time.sleep(0.25 * (2 ** (attempt - 1)))
                continue
            return EmailSendResult(False, message_id, attempt, error_code=error_code, transient=transient)
        if sent == 1:
            if deduplication_seconds > 0:
                cache.set(accepted_cache_key, True, timeout=deduplication_seconds)
            logger.info("email.smtp.accepted message_id=%s attempts=%s", message_id, attempt)
            return EmailSendResult(True, message_id, attempt)
        logger.warning("email.smtp.not_accepted message_id=%s attempt=%s", message_id, attempt)
        if attempt < attempts:
            time.sleep(0.25 * (2 ** (attempt - 1)))
    return EmailSendResult(False, message_id, attempts, error_code="not_accepted", transient=True)
