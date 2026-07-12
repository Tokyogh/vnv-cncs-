#!/usr/bin/env python3
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPLACEMENTS = {
    "${NGINX_SERVER_NAME}": "qa.local",
    "${NGINX_CLIENT_MAX_BODY_SIZE}": "20m",
    "${NGINX_PROXY_READ_TIMEOUT}": "60s",
    "${NGINX_FORWARDED_PROTO}": "http",
}


def render(template: Path, *, cert: Path | None = None, key: Path | None = None) -> str:
    text = template.read_text(encoding="utf-8")
    for source, target in REPLACEMENTS.items():
        text = text.replace(source, target)
    if cert and key:
        text = text.replace("${NGINX_SSL_CERTIFICATE}", str(cert))
        text = text.replace("${NGINX_SSL_CERTIFICATE_KEY}", str(key))
    text = text.replace("server web:8000;", "server 127.0.0.1:8000;")
    text = text.replace("access_log /var/log/nginx/access.log", "access_log logs/access.log")
    return text


def validate(template_name: str, *, https: bool) -> None:
    with tempfile.TemporaryDirectory(prefix="vinova-nginx-") as temp_name:
        temp = Path(temp_name)
        (temp / "conf.d").mkdir()
        (temp / "logs").mkdir()
        cert = key = None
        if https:
            cert = temp / "qa.crt"
            key = temp / "qa.key"
            subprocess.run(
                [
                    "openssl",
                    "req",
                    "-x509",
                    "-newkey",
                    "rsa:2048",
                    "-nodes",
                    "-days",
                    "1",
                    "-subj",
                    "/CN=qa.local",
                    "-keyout",
                    str(key),
                    "-out",
                    str(cert),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
        rendered = render(ROOT / "docker" / "nginx" / "templates" / template_name, cert=cert, key=key)
        (temp / "conf.d" / "default.conf").write_text(rendered, encoding="utf-8")
        (temp / "nginx.conf").write_text(
            "worker_processes 1;\n"
            "pid logs/nginx.pid;\n"
            "error_log logs/error.log;\n"
            "events { worker_connections 64; }\n"
            "http { include /etc/nginx/mime.types; include conf.d/*.conf; }\n",
            encoding="utf-8",
        )
        result = subprocess.run(
            ["nginx", "-t", "-p", f"{temp}/", "-c", "nginx.conf"],
            check=False,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError((result.stdout + "\n" + result.stderr).strip())


def main() -> int:
    missing = [tool for tool in ("nginx", "openssl") if shutil.which(tool) is None]
    if missing:
        raise RuntimeError(f"Herramientas ausentes: {', '.join(missing)}")
    validate("http.conf.template", https=False)
    validate("https.conf.template", https=True)
    print("Plantillas Nginx HTTP y HTTPS válidas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
