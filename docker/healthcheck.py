#!/usr/bin/env python3
"""ES: Comprueba endpoints internos sin añadir curl al runtime.

EN: Probe internal endpoints without adding curl to the runtime.
"""

from __future__ import annotations

import os
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def main() -> int:
    """ES: Devuelve cero solo para una respuesta HTTP 200.

    EN: Return zero only for an HTTP 200 response.
    """

    arguments = sys.argv[1:]
    require_host = "--require-host" in arguments
    paths = [argument for argument in arguments if argument.startswith("/")]
    path = paths[0] if paths else "/health/live/"
    host = os.environ.get("VINOVA_HEALTHCHECK_HOST", "").strip()
    if require_host and not host:
        print("VINOVA_HEALTHCHECK_HOST is required", file=sys.stderr)
        return 2

    request = Request(
        f"http://127.0.0.1:8000{path}",
        headers={
            "Host": host or "localhost",
            "X-Forwarded-Proto": "https",
        },
    )
    try:
        with urlopen(request, timeout=4) as response:  # noqa: S310 - loopback only
            return 0 if response.status == 200 else 1
    except (HTTPError, URLError, TimeoutError, OSError) as exc:
        print(f"healthcheck failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
