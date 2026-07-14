from __future__ import annotations

import socket
import ssl
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from urllib.parse import urljoin, urlparse


@dataclass
class HttpResponse:
    url: str
    status: int
    headers: dict[str, str]
    body: bytes
    elapsed_seconds: float

    @property
    def text(self) -> str:
        return self.body.decode("utf-8", errors="replace")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        return None


def dns_lookup(hostname: str) -> list[str]:
    addresses = {item[4][0] for item in socket.getaddrinfo(hostname, None, type=socket.SOCK_STREAM)}
    return sorted(addresses)


def request(
    url: str,
    *,
    timeout: int,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    data: bytes | None = None,
    follow_redirects: bool = True,
) -> HttpResponse:
    request_headers = {"User-Agent": "Vinova-Deployment-Smoke/1.0", **(headers or {})}
    req = urllib.request.Request(url, data=data, headers=request_headers, method=method)
    opener = urllib.request.build_opener() if follow_redirects else urllib.request.build_opener(NoRedirect())
    started = time.monotonic()
    try:
        with opener.open(req, timeout=timeout) as response:
            body = response.read(2_000_000)
            return HttpResponse(
                url=response.geturl(),
                status=int(response.status),
                headers={key.lower(): value for key, value in response.headers.items()},
                body=body,
                elapsed_seconds=time.monotonic() - started,
            )
    except urllib.error.HTTPError as exc:
        body = exc.read(2_000_000)
        return HttpResponse(
            url=exc.geturl(),
            status=int(exc.code),
            headers={key.lower(): value for key, value in exc.headers.items()},
            body=body,
            elapsed_seconds=time.monotonic() - started,
        )


def absolute(base_url: str, path: str) -> str:
    return urljoin(base_url.rstrip("/") + "/", path.lstrip("/"))


def http_redirect_url(base_url: str) -> str:
    parsed = urlparse(base_url)
    netloc = parsed.hostname or ""
    if parsed.port and parsed.port not in {80, 443}:
        netloc = f"{netloc}:{parsed.port}"
    return parsed._replace(scheme="http", netloc=netloc, path="/", params="", query="", fragment="").geturl()


def default_ssl_context() -> ssl.SSLContext:
    return ssl.create_default_context()
