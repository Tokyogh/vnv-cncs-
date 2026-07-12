#!/usr/bin/env python
from __future__ import annotations

import os
import sys
import time

os.environ.setdefault("DJANGO_SETTINGS_MODULE", os.getenv("DJANGO_SETTINGS_MODULE", "config.settings.production"))

import django  # noqa: E402

django.setup()

from django.core.cache import cache  # noqa: E402
from django.db import connections  # noqa: E402


def main() -> int:
    timeout = int(os.getenv("VINOVA_WAIT_TIMEOUT", "120"))
    deadline = time.monotonic() + timeout
    last_error = ""
    while time.monotonic() < deadline:
        try:
            with connections["default"].cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            cache.set("vinova:startup:probe", "ok", timeout=10)
            if cache.get("vinova:startup:probe") != "ok":
                raise RuntimeError("Redis no devolvió el valor de prueba")
            print("Dependencias disponibles: PostgreSQL y Redis.")
            return 0
        except Exception as exc:  # noqa: BLE001
            last_error = exc.__class__.__name__
            print(f"Esperando dependencias ({last_error})...", flush=True)
            time.sleep(2)
    print(f"Tiempo agotado esperando dependencias ({last_error}).", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
