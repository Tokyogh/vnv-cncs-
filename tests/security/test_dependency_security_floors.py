"""ES: Este módulo especifica regresiones ejecutables para el dominio de pruebas integrales.

EN: This module specifies executable regressions for the cross-domain tests domain.

Contexto existente / Existing context:
Regression coverage for dependency security floors in the security domain.
"""

from __future__ import annotations

from pathlib import Path

import certifi
import PIL
import rest_framework
from django.conf import settings


def _version_tuple(value: str) -> tuple[int, ...]:
    return tuple(int(part) for part in value.split(".") if part.isdigit())


# ES: Pisos de seguridad tras la corrección de R0/R3/R5: impiden que un lock o
# requirements regenerado quede por debajo de las versiones que corrigen los
# avisos confirmados por la auditoría (GHSA-3547-9m27-7rxg, GHSA-xw6w-gcfp-cf8m,
# GHSA-33wh-fxxf-88vv, PYSEC-2026-4320 y los 39 avisos de Pillow).
# EN: Security floors after the R0/R3/R5 fix: they prevent a regenerated lock or
# requirements file from dropping below the versions that fix the advisories
# confirmed by the audit (GHSA-3547-9m27-7rxg, GHSA-xw6w-gcfp-cf8m,
# GHSA-33wh-fxxf-88vv, PYSEC-2026-4320 and the 39 Pillow advisories).
def test_drf_meets_security_floor():
    assert _version_tuple(rest_framework.VERSION) >= (3, 18, 2)


def test_pillow_meets_security_floor():
    assert _version_tuple(PIL.__version__) >= (13, 0, 0)


def test_certifi_meets_security_floor():
    assert _version_tuple(certifi.__version__) >= (2026, 10, 19)


# ES: La superficie vulnerable de TokenProxy (GHSA-xw6w-gcfp-cf8m) no se usa en
# VINOVA; la regresión evita que se introduzca sin evaluarla.
# EN: The vulnerable TokenProxy surface (GHSA-xw6w-gcfp-cf8m) is not used by
# VINOVA; the regression prevents introducing it without evaluation.
def test_authtoken_surface_not_installed():
    assert "rest_framework.authtoken" not in settings.INSTALLED_APPS


def test_production_runtime_checks_dependencies_then_removes_pip():
    """ES: Evita reintroducir el gestor vulnerable en el runtime productivo.

    EN: Prevents reintroducing the vulnerable installer into production runtime.
    """

    dockerfile = (Path(settings.BASE_DIR) / "Dockerfile").read_text(encoding="utf-8")
    check_index = dockerfile.index("python -m pip check")
    uninstall_index = dockerfile.index("python -m pip uninstall --yes pip")
    assert check_index < uninstall_index


def test_production_runtime_removes_build_only_curl():
    """ES: Evita conservar curl y libcurl tras descargar la clave PGDG.

    EN: Prevent curl and libcurl from remaining after fetching the PGDG key.
    """

    dockerfile = (Path(settings.BASE_DIR) / "Dockerfile").read_text(encoding="utf-8")
    assert "FROM python:3.12-slim-trixie@sha256:" in dockerfile
    assert "apt-get purge -y --auto-remove curl" in dockerfile
    assert 'CMD ["python", "/usr/local/bin/vinova-healthcheck"' in dockerfile


def test_production_entrypoint_is_normalized_for_linux():
    """ES: Evita que un checkout Windows produzca un shebang CRLF inválido.

    EN: Prevent a Windows checkout from producing an invalid CRLF shebang.
    """

    dockerfile = Path("Dockerfile").read_text(encoding="utf-8")

    assert "sed -i 's/\\r$//' /usr/local/bin/vinova-entrypoint" in dockerfile


def test_nginx_entrypoint_is_normalized_for_linux():
    """ES: Impide que CRLF invalide el shebang del proxy Nginx.

    EN: Prevent CRLF from invalidating the Nginx proxy shebang.
    """

    dockerfile = Path("docker/nginx/Dockerfile").read_text(encoding="utf-8")

    assert "sed -i 's/\\r$//' /usr/local/bin/vinova-nginx-entrypoint" in dockerfile


def test_nginx_runtime_uses_r11_fixed_base_and_openssl():
    """ES: Fija el rebuild que corrige Nginx y OpenSSL en R11.

    EN: Pin the rebuild that fixes Nginx and OpenSSL in R11.
    """

    dockerfile = Path("docker/nginx/Dockerfile").read_text(encoding="utf-8")

    assert "nginx-unprivileged:1.30.8-alpine3.24@sha256:637c35e" in dockerfile
    assert "apk upgrade --no-cache" in dockerfile
    assert "apk add --no-cache --upgrade" in dockerfile
    assert "libcrypto3" in dockerfile
    assert "libssl3" in dockerfile


def test_postgres_runtime_replaces_vulnerable_gosu_and_libraries():
    """ES: Fija la remediación R11 sin cambiar la versión mayor de PostgreSQL.

    EN: Pin the R11 remediation without changing the PostgreSQL major version.
    """

    dockerfile = Path("docker/postgres/Dockerfile").read_text(encoding="utf-8")

    assert "postgres:16-alpine@sha256:f2f987" in dockerfile
    assert "rm -f /usr/local/bin/gosu" in dockerfile
    assert "apk upgrade --no-cache" in dockerfile
    assert "apk add --no-cache --upgrade gosu libcrypto3 libssl3 libxml2" in dockerfile
    assert "gosu --version" in dockerfile


def test_redis_runtime_pins_fixed_alpine_revisions():
    """ES: Impide recuperar las revisiones vulnerables de Redis R10.

    EN: Prevent restoring the vulnerable Redis R10 revisions.
    """

    dockerfile = Path("docker/redis/Dockerfile").read_text(encoding="utf-8")

    assert "redis:7-alpine@sha256:7f7d30" in dockerfile
    assert "apk upgrade --no-cache" in dockerfile
    assert "apk add --no-cache --upgrade libcrypto3 libssl3 zlib" in dockerfile


def test_compose_uses_hardened_postgres_and_redis_images():
    """ES: Mantiene todos los perfiles Compose sobre las imágenes R11.

    EN: Keep every Compose profile on the R11 images.
    """

    for compose_path in (
        "docker-compose.yml",
        "docker-compose.prod.yml",
        "docker-compose.qa.yml",
        "docker-compose.qa-cli.yml",
    ):
        compose = Path(compose_path).read_text(encoding="utf-8")
        assert "vinova-pro-postgres:16.16-r11" in compose
        assert "vinova-pro-redis:7.4.12-r11" in compose
        assert "postgres:16-alpine@sha256:f2f987" not in compose
        assert "redis:7-alpine@sha256:7f7d30" not in compose
