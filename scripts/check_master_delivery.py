#!/usr/bin/env python3
"""Valida la entrega maestra seleccionada por el empaquetador de Vinova Pro."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_release_zip import iter_source_files  # noqa: E402

REQUIRED = {
    "README.md",
    "VALIDACION.txt",
    "RELEASE-MANIFEST.json",
    "SHA256SUMS.txt",
    ".env.example",
    ".env.production.example",
    ".env.staging.example",
    "docker-compose.yml",
    "docker-compose.prod.yml",
    "docker-compose.staging.yml",
    "docs/RELEASE_NOTES_V1_0_1.md",
    "docs/VALIDATION_V1_0_1.md",
    "docs/STAGING_DEPLOYMENT_V1_0_1.md",
    "docs/STAGING_VALIDATION_V1_0_1.md",
    "docs/PRODUCTION_READINESS_V1_0_1.md",
    "docs/NEXT_PROJECTS_ROADMAP.md",
    "docs/SECURITY_SCANNING_TRIVY.md",
    "scripts/refresh_release_hashes.py",
    "scripts/security-scan-trivy.ps1",
    "scripts/security-scan-trivy.sh",
    "scripts/validate-nginx-security.ps1",
    "scripts/validate-nginx-security.sh",
    "scripts/staging-preflight.sh",
    "scripts/staging-preflight.ps1",
    "scripts/deploy-staging.sh",
    "scripts/deploy-staging.ps1",
    "scripts/validate-staging.sh",
    "scripts/validate-staging.ps1",
    "scripts/rollback-staging.sh",
    "scripts/rollback-staging.ps1",
}

FORBIDDEN_PARTS = {
    ".git",
    ".venv",
    ".venv-smoke",
    "__pycache__",
    "node_modules",
    "security-reports",
    ".trivy-cache",
    "staticfiles",
    "qa-reports",
    "test-results",
    "playwright-report",
    "trivy-reports",
    "qa_reports",
    "htmlcov",
    "backups",
    "logs",
}

FORBIDDEN_FILENAMES = {
    ".env",
    "nd.txt",
    "test.sqlite3",
    "celerybeat-schedule",
}

FORBIDDEN_SUFFIXES = {
    ".pyc",
    ".sqlite",
    ".sqlite3",
    ".db",
    ".dump",
    ".pem",
    ".key",
    ".p12",
    ".pfx",
}

SECRET_PATTERNS = {
    "AWS access key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "private key": re.compile(
        r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
    ),
}

MAX_TEXT_SCAN_BYTES = 2_000_000
NGINX_BASE_IMAGE = (
    "ghcr.io/nginx/nginx-unprivileged:1.30.4-alpine3.24@"
    "sha256:dcea25a6593307a74b09e59a47f8695c4d56943750e45add532ae0bf8b24bfd6"
)
NGINX_EXPECTED_USER = "101:101"
MANIFEST_EXCLUSIONS = {
    "RELEASE-MANIFEST.json",
    "SHA256SUMS.txt",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def selected_files() -> list[Path]:
    dummy_output = ROOT.parent / "__vinova_master_delivery_check__.zip"
    return iter_source_files(ROOT, dummy_output)


def validate_required() -> list[str]:
    return sorted(item for item in REQUIRED if not (ROOT / item).is_file())


def validate_forbidden(files: list[Path]) -> list[str]:
    hits: list[str] = []

    for path in files:
        relative = path.relative_to(ROOT)
        parts = set(relative.parts)

        if parts & FORBIDDEN_PARTS:
            hits.append(relative.as_posix())
            continue

        if relative.name in FORBIDDEN_FILENAMES:
            hits.append(relative.as_posix())
            continue

        if relative.suffix.lower() in FORBIDDEN_SUFFIXES:
            hits.append(relative.as_posix())

    return sorted(hits)


def validate_secrets(files: list[Path]) -> list[str]:
    hits: list[str] = []

    for path in files:
        if path.stat().st_size > MAX_TEXT_SCAN_BYTES:
            continue

        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue

        for label, pattern in SECRET_PATTERNS.items():
            if pattern.search(text):
                relative = path.relative_to(ROOT).as_posix()
                hits.append(f"{relative}: {label}")

    return sorted(hits)


def load_manifest() -> dict:
    manifest_path = ROOT / "RELEASE-MANIFEST.json"
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def validate_manifest(
    manifest: dict,
    files: list[Path],
) -> list[str]:
    errors: list[str] = []

    if manifest.get("product") != "Vinova Pro":
        errors.append("product debe ser 'Vinova Pro'")

    if manifest.get("version") != "2.0.0":
        errors.append("version debe ser '2.0.0'")

    entries = manifest.get("files")
    if not isinstance(entries, list):
        return errors + ["files debe ser una lista"]

    entry_map: dict[str, dict] = {}
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            errors.append("entrada inválida dentro de files")
            continue

        path = entry["path"]
        if path in entry_map:
            errors.append(f"archivo duplicado en manifest: {path}")
        entry_map[path] = entry

    expected = {
        path.relative_to(ROOT).as_posix(): path
        for path in files
        if path.relative_to(ROOT).as_posix() not in MANIFEST_EXCLUSIONS
    }

    missing = sorted(set(expected) - set(entry_map))
    unexpected = sorted(set(entry_map) - set(expected))

    if missing:
        errors.append(
            "faltan archivos en manifest: " + ", ".join(missing[:20])
        )
    if unexpected:
        errors.append(
            "sobran archivos en manifest: " + ", ".join(unexpected[:20])
        )

    for relative, path in expected.items():
        entry = entry_map.get(relative)
        if entry is None:
            continue

        actual_size = path.stat().st_size
        actual_hash = sha256_file(path)

        if entry.get("size") != actual_size:
            errors.append(
                f"tamaño incorrecto en manifest: {relative}"
            )

        if entry.get("sha256") != actual_hash:
            errors.append(
                f"SHA-256 incorrecto en manifest: {relative}"
            )

    qa_status = manifest.get("qa_status", {})
    if qa_status.get("local_read_smoke") != "passed":
        errors.append("local_read_smoke debe estar aprobado")

    if qa_status.get("local_demo_smoke_v101") != "passed":
        errors.append("local_demo_smoke_v101 debe estar aprobado")

    if qa_status.get("staging_real") != "pending":
        errors.append("staging_real debe continuar pendiente")

    if qa_status.get("production") != "not-authorized":
        errors.append("production debe continuar no autorizada")

    return errors


def validate_nginx_contract(manifest: dict) -> list[str]:
    errors: list[str] = []

    dockerfile_path = ROOT / "docker/nginx/Dockerfile"
    http_template_path = ROOT / "docker/nginx/templates/http.conf.template"
    https_template_path = ROOT / "docker/nginx/templates/https.conf.template"
    entrypoint_path = ROOT / "docker/nginx/entrypoint.sh"
    prod_compose_path = ROOT / "docker-compose.prod.yml"
    staging_compose_path = ROOT / "docker-compose.staging.yml"

    try:
        dockerfile = dockerfile_path.read_text(encoding="utf-8")
        http_template = http_template_path.read_text(encoding="utf-8")
        https_template = https_template_path.read_text(encoding="utf-8")
        entrypoint = entrypoint_path.read_text(encoding="utf-8")
        prod_compose = prod_compose_path.read_text(encoding="utf-8")
        staging_compose = staging_compose_path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"no se pudo leer el contrato NGINX: {exc}"]

    from_lines = [
        line.strip()[5:].strip()
        for line in dockerfile.splitlines()
        if line.strip().upper().startswith("FROM ")
    ]
    if from_lines != [NGINX_BASE_IMAGE]:
        errors.append(
            "Dockerfile NGINX debe usar exactamente la base fijada por digest: "
            f"{NGINX_BASE_IMAGE}"
        )

    user_lines = [
        line.strip()[5:].strip()
        for line in dockerfile.splitlines()
        if line.strip().upper().startswith("USER ")
    ]
    if not user_lines or user_lines[-1] != NGINX_EXPECTED_USER:
        errors.append("el USER final de NGINX debe ser 101:101")

    if "RUN apk upgrade" in dockerfile or "apk upgrade" in dockerfile:
        errors.append("Dockerfile NGINX no debe depender de apk upgrade")

    if "EXPOSE 8080 8443" not in dockerfile:
        errors.append("Dockerfile NGINX debe exponer 8080 y 8443")

    if "listen 8080;" not in http_template:
        errors.append("la plantilla HTTP de NGINX debe escuchar en 8080")

    if "listen 8080;" not in https_template:
        errors.append("la redirección HTTP de NGINX debe escuchar en 8080")
    if "listen 8443 ssl;" not in https_template:
        errors.append("la plantilla HTTPS de NGINX debe escuchar en 8443")

    for label, compose in (
        ("producción", prod_compose),
        ("staging", staging_compose),
    ):
        if '"80:8080"' not in compose:
            errors.append(f"Compose de {label} debe publicar 80:8080")
        if '"443:8443"' not in compose:
            errors.append(f"Compose de {label} debe publicar 443:8443")

    if "http://127.0.0.1:8080/nginx-health" not in prod_compose:
        errors.append("el healthcheck NGINX debe comprobar el puerto interno 8080")

    for required_snippet in (
        "nginx -t",
        'exec "$@"',
        "> /etc/nginx/conf.d/default.conf",
    ):
        if required_snippet not in entrypoint:
            errors.append(
                f"entrypoint NGINX no contiene el contrato requerido: {required_snippet}"
            )

    security_status = manifest.get("security_status", {})
    if security_status.get("nginx_base_image") != NGINX_BASE_IMAGE:
        errors.append("security_status.nginx_base_image no coincide con Dockerfile")
    if security_status.get("nginx_runtime_user_expected") != NGINX_EXPECTED_USER:
        errors.append("security_status.nginx_runtime_user_expected debe ser 101:101")
    if security_status.get("nginx_internal_ports") != [8080, 8443]:
        errors.append("security_status.nginx_internal_ports debe ser [8080, 8443]")

    allowed_scan_states = {"passed", "pending-docker-trivy-execution"}
    for key in (
        "configuration_scan_after_base_update",
        "image_scan_after_base_update",
    ):
        if security_status.get(key) not in allowed_scan_states:
            errors.append(
                f"security_status.{key} debe declarar passed o pending-docker-trivy-execution"
            )

    return errors


def parse_checksum_file() -> tuple[dict[str, str], list[str]]:
    checksum_path = ROOT / "SHA256SUMS.txt"
    entries: dict[str, str] = {}
    errors: list[str] = []

    for line_number, raw_line in enumerate(
        checksum_path.read_text(encoding="utf-8").splitlines(),
        start=1,
    ):
        line = raw_line.strip()
        if not line:
            continue

        parts = line.split(maxsplit=1)
        if len(parts) != 2:
            errors.append(
                f"línea inválida en SHA256SUMS.txt: {line_number}"
            )
            continue

        digest, relative = parts
        relative = relative.lstrip("* ")

        if len(digest) != 64:
            errors.append(
                f"hash inválido en SHA256SUMS.txt: {relative}"
            )
            continue

        if relative in entries:
            errors.append(
                f"entrada duplicada en SHA256SUMS.txt: {relative}"
            )

        entries[relative] = digest.lower()

    return entries, errors


def validate_checksums(
    files: list[Path],
) -> list[str]:
    entries, errors = parse_checksum_file()

    expected_paths = {
        path.relative_to(ROOT).as_posix(): path
        for path in files
        if path.relative_to(ROOT).as_posix() != "SHA256SUMS.txt"
    }

    missing = sorted(set(expected_paths) - set(entries))
    unexpected = sorted(set(entries) - set(expected_paths))

    if missing:
        errors.append(
            "faltan hashes en SHA256SUMS.txt: " + ", ".join(missing[:20])
        )
    if unexpected:
        errors.append(
            "sobran hashes en SHA256SUMS.txt: "
            + ", ".join(unexpected[:20])
        )

    for relative, path in expected_paths.items():
        expected_digest = entries.get(relative)
        if expected_digest is None:
            continue

        actual_digest = sha256_file(path)
        if expected_digest != actual_digest:
            errors.append(
                f"SHA-256 no coincide en SHA256SUMS.txt: {relative}"
            )

    return errors


def main() -> int:
    missing = validate_required()
    files = selected_files()
    forbidden = validate_forbidden(files)
    secrets = validate_secrets(files)

    manifest_errors: list[str] = []
    checksum_errors: list[str] = []
    nginx_errors: list[str] = []

    try:
        manifest = load_manifest()
        manifest_errors = validate_manifest(manifest, files)
        nginx_errors = validate_nginx_contract(manifest)
    except (OSError, json.JSONDecodeError) as exc:
        manifest_errors.append(f"manifest inválido: {exc}")

    try:
        checksum_errors = validate_checksums(files)
    except OSError as exc:
        checksum_errors.append(f"SHA256SUMS inválido: {exc}")

    if (
        missing
        or forbidden
        or secrets
        or manifest_errors
        or checksum_errors
        or nginx_errors
    ):
        print("Entrega maestra inválida.")
        print("missing=", missing)
        print("forbidden=", forbidden[:30])
        print("secret_hits=", secrets)
        print("manifest_errors=", manifest_errors[:30])
        print("checksum_errors=", checksum_errors[:30])
        print("nginx_errors=", nginx_errors[:30])
        return 1

    manifest_count = len(manifest.get("files", []))
    checksum_count = len(
        [
            line
            for line in (ROOT / "SHA256SUMS.txt")
            .read_text(encoding="utf-8")
            .splitlines()
            if line.strip()
        ]
    )

    print(
        "Entrega maestra válida: "
        f"{len(files)} archivos seleccionados, "
        f"{manifest_count} inventariados y "
        f"{checksum_count} checksums verificados."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
