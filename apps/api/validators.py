"""Context-specific validators for the api domain."""

from __future__ import annotations

import ipaddress
import re
import socket
from urllib.parse import urlparse

from django.conf import settings
from django.core.exceptions import ValidationError

RATE_LIMIT_PATTERN = re.compile(r"^[1-9][0-9]*/(s|sec|second|m|min|minute|h|hour|d|day)s?$", re.IGNORECASE)


def validate_api_rate_limit(value: str) -> None:
    if not RATE_LIMIT_PATTERN.fullmatch((value or "").strip()):
        raise ValidationError(
            "Usa un límite como 60/minute, 600/hour o 5000/day."
        )


def validate_webhook_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"https", "http"} or not parsed.hostname:
        raise ValidationError("El webhook necesita una URL HTTP o HTTPS válida.")
    if parsed.username or parsed.password:
        raise ValidationError("No se permiten credenciales embebidas en la URL del webhook.")
    if parsed.scheme != "https" and not settings.DEBUG:
        raise ValidationError("En producción los webhooks deben utilizar HTTPS.")
    if getattr(settings, "VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS", False):
        return

    hostname = parsed.hostname.lower()
    if hostname in {"localhost", "localhost.localdomain"} or hostname.endswith(".local"):
        raise ValidationError("No se permiten destinos webhook locales.")

    addresses: list[ipaddress.IPv4Address | ipaddress.IPv6Address] = []
    try:
        addresses.append(ipaddress.ip_address(hostname))
    except ValueError:
        try:
            resolved = socket.getaddrinfo(
                hostname,
                parsed.port or (443 if parsed.scheme == "https" else 80),
                type=socket.SOCK_STREAM,
            )
            addresses.extend(ipaddress.ip_address(item[4][0]) for item in resolved)
        except socket.gaierror as exc:
            raise ValidationError("No fue posible resolver el destino webhook.") from exc

    if not addresses:
        raise ValidationError("No fue posible resolver el destino webhook.")
    for address in addresses:
        if (
            address.is_private
            or address.is_loopback
            or address.is_link_local
            or address.is_reserved
            or address.is_multicast
            or address.is_unspecified
        ):
            raise ValidationError("El destino webhook apunta a una red privada o reservada.")
