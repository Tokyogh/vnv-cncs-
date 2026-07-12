from __future__ import annotations

import json
import logging
import re
from datetime import UTC, datetime


_SENSITIVE_PATTERNS = (
    re.compile(r"(?i)(password|passwd|secret|token|authorization|cookie|totp|api[_-]?key)\s*[=:]\s*([^\s,;]+)"),
    re.compile(r"(?i)(redis|postgres(?:ql)?|mysql)://([^:@/\s]+):([^@/\s]+)@"),
)


def redact_sensitive(value: object) -> str:
    text = str(value)
    for pattern in _SENSITIVE_PATTERNS:
        if pattern.groups == 3:
            text = pattern.sub(r"\1://\2:***@", text)
        else:
            text = pattern.sub(r"\1=***", text)
    return text


class SensitiveDataFilter(logging.Filter):
    """Evita que secretos comunes terminen en stdout o en el colector de logs."""

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            rendered = record.getMessage()
        except Exception:  # noqa: BLE001 - logging must never break the application
            rendered = str(record.msg)
        record.msg = redact_sensitive(rendered)
        record.args = ()
        return True


class JsonFormatter(logging.Formatter):
    """Formato JSON compacto para Docker, journald y plataformas de observabilidad."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": redact_sensitive(record.getMessage()),
        }
        request_id = getattr(record, "request_id", "")
        if request_id:
            payload["request_id"] = request_id
        if record.exc_info:
            payload["exception"] = redact_sensitive(self.formatException(record.exc_info))
        return json.dumps(payload, ensure_ascii=False)
