from __future__ import annotations

import socket
import ssl
from datetime import UTC, datetime


def inspect_certificate(hostname: str, port: int, timeout: int) -> dict[str, object]:
    context = ssl.create_default_context()
    with socket.create_connection((hostname, port), timeout=timeout) as raw_socket:
        with context.wrap_socket(raw_socket, server_hostname=hostname) as secure_socket:
            certificate = secure_socket.getpeercert()
            cipher = secure_socket.cipher()
            protocol = secure_socket.version()

    not_after_raw = certificate.get("notAfter", "")
    if not not_after_raw:
        raise RuntimeError("El certificado TLS no contiene fecha de expiración.")
    expires_at = datetime.fromtimestamp(ssl.cert_time_to_seconds(not_after_raw), tz=UTC)
    days_remaining = int((expires_at - datetime.now(UTC)).total_seconds() // 86400)
    ssl.match_hostname(certificate, hostname)
    return {
        "subject": certificate.get("subject", ()),
        "issuer": certificate.get("issuer", ()),
        "serial_number": certificate.get("serialNumber", ""),
        "expires_at": expires_at.isoformat(),
        "days_remaining": days_remaining,
        "protocol": protocol,
        "cipher": cipher[0] if cipher else "",
    }
