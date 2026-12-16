# -*- coding: utf-8 -*-
"""ES: Construye el paquete privado VINOVA Portable desde integration/lite-pro.

EN: Builds the private VINOVA Portable package from integration/lite-pro.

El script preserva secretos sin mostrarlos, exporta respaldos lógicos y fija
las imágenes por ID y SHA-256. Debe ejecutarse desde un checkout limpio.
The script preserves secrets without printing them, exports logical backups,
and pins images by ID and SHA-256. Run it from a clean release checkout.
"""
from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.parse import quote, urlparse
import zipfile


ROOT = Path(__file__).resolve().parents[2]
STABLE_SHA = "98c1c026337b90f14a33d4369b9f5c1edeaccc3e"
RELEASE_VERSION = "2.0.2-lite-pro"
PORTABLE_PROJECT = "vinova-portable"
PORTABLE_DIR = ROOT / "portable"
SECRETS_VAULT = ".vinova-portable-secrets.env"
REPOSITORY_URL = "https://github.com/Tokyogh/vnv-cncs-"
QA_PROFILE_ACCOUNTS = (
    "superadmin=qa-superadmin,admin_general=qa-admin-general,"
    "gerente_comercial=qa-gerente-comercial,vendedor=qa-vendedor,"
    "jefe_inventario=qa-jefe-inventario,facturacion=qa-facturacion,"
    "asesor_postventa=qa-asesor-postventa,cliente=qa-cliente"
)
IMAGE_TAGS = (
    "vinova-portable-web:lite-pro-current",
    "vinova-portable-postgres:lite-pro-current",
    "vinova-portable-redis:lite-pro-current",
    "vinova-portable-nginx:lite-pro-current",
    "vinova-portable-mailpit:lite-pro-current",
)


def public_https_origin(value: str) -> str:
    """ES: Valida el origen externo sin depender de Django. EN: Validates the external origin without Django."""

    parsed = urlparse((value or "").strip())
    hostname = (parsed.hostname or "").rstrip(".").lower()
    if (
        parsed.scheme != "https"
        or not hostname
        or parsed.username
        or parsed.password
        or parsed.path not in {"", "/"}
        or parsed.query
        or parsed.fragment
        or hostname == "localhost"
        or hostname.endswith((".localhost", ".local"))
    ):
        raise RuntimeError("Brevo requiere VINOVA_PUBLIC_BASE_URL con un origen HTTPS público.")
    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        pass
    else:
        if not address.is_global:
            raise RuntimeError("Brevo requiere VINOVA_PUBLIC_BASE_URL con un origen HTTPS público.")
    return f"https://{parsed.netloc}"


def run(command: list[str], *, capture: bool = False, stdout=None) -> subprocess.CompletedProcess[str]:
    """ES: Ejecuta un paso y detiene ante errores. EN: Runs a step and stops on errors."""
    print(f"[portable] {' '.join(command[:5])}", flush=True)
    return subprocess.run(
        command,
        cwd=ROOT,
        check=True,
        text=stdout is None,
        capture_output=capture,
        stdout=stdout,
        encoding="utf-8" if capture else None,
        errors="replace" if capture else None,
    )


def parse_env(path: Path) -> dict[str, str]:
    """ES: Lee variables sin imprimir valores. EN: Reads variables without printing values."""
    values: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        if raw.strip() and not raw.lstrip().startswith("#") and "=" in raw:
            key, value = raw.split("=", 1)
            values[key.strip()] = value.strip()
    return values


def render_portable_env(
    source: Path,
    destination: Path,
    *,
    preserve_secrets: bool = False,
    static_version: str = RELEASE_VERSION,
) -> None:
    """ES: Genera una plantilla publicable; el instalador crea secretos locales.

    EN: Generates a publishable template; the installer creates local secrets.
    """
    values = parse_env(source)
    required = ("POSTGRES_DB", "POSTGRES_USER")
    missing = [key for key in required if not values.get(key)]
    if missing:
        raise RuntimeError(f"Variables requeridas ausentes: {', '.join(missing)}")
    user = quote(values["POSTGRES_USER"], safe="")
    database = quote(values["POSTGRES_DB"], safe="")
    email_transport = (
        os.environ.get("VINOVA_EMAIL_TRANSPORT")
        or values.get("VINOVA_EMAIL_TRANSPORT")
        or "mailpit"
    ).strip().lower()
    if email_transport not in {"mailpit", "brevo"}:
        raise RuntimeError("VINOVA_EMAIL_TRANSPORT debe ser mailpit o brevo.")
    email_overrides = {
        "BREVO_SMTP_KEY": "",
        "EMAIL_HOST": "mailpit",
        "EMAIL_HOST_PASSWORD": "",
        "EMAIL_HOST_USER": "",
        "EMAIL_PORT": "1025",
        "EMAIL_USE_TLS": "False",
        "EMAIL_USE_SSL": "False",
        "VINOVA_EMAIL_TRANSPORT": "mailpit",
        "VINOVA_NOTIFICATION_EMAIL_PROVIDER": "disabled",
        "VINOVA_PUBLIC_BASE_URL": "",
    }
    if email_transport == "brevo":
        smtp_key = os.environ.get("BREVO_SMTP_KEY") or values.get("BREVO_SMTP_KEY", "")
        public_base_url = os.environ.get("VINOVA_PUBLIC_BASE_URL") or values.get("VINOVA_PUBLIC_BASE_URL", "")
        if not smtp_key.strip():
            raise RuntimeError("Brevo requiere BREVO_SMTP_KEY en el entorno de generación.")
        public_origin = public_https_origin(public_base_url)
        email_overrides.update(
            {
                "BREVO_SMTP_KEY": smtp_key.strip(),
                "DEFAULT_FROM_EMAIL": "VINOVA | Servicios Digitales <eliasvillacis18@gmail.com>",
                "EMAIL_HOST": "smtp-relay.brevo.com",
                "EMAIL_HOST_PASSWORD": "",
                "EMAIL_HOST_USER": "c77be1001@smtp-brevo.com",
                "EMAIL_PORT": "587",
                "EMAIL_USE_TLS": "True",
                "EMAIL_USE_SSL": "False",
                "SERVER_EMAIL": "VINOVA | Servicios Digitales <eliasvillacis18@gmail.com>",
                "VINOVA_EMAIL_TRANSPORT": "brevo",
                "VINOVA_NOTIFICATION_EMAIL_PROVIDER": "django",
                "VINOVA_PUBLIC_BASE_URL": public_origin,
            }
        )
    overrides = {
        "DJANGO_SETTINGS_MODULE": "config.settings.portable",
        "DEBUG": "False",
        "VINOVA_ENVIRONMENT": "portable",
        # ES: Versión de estáticos ligada al commit: cada Release invalida la caché del navegador.
        # EN: Static version tied to the commit: every Release busts the browser cache.
        "VINOVA_STATIC_ASSET_VERSION": static_version,
        "SENTRY_RELEASE": f"vinova-pro@{RELEASE_VERSION.split('-', 1)[0]}",
        "VINOVA_QA_PROFILE_LOGIN_ENABLED": "True",
        "VINOVA_QA_PROFILE_ACCOUNTS": QA_PROFILE_ACCOUNTS,
        "ALLOWED_HOSTS": "localhost,127.0.0.1,[::1]",
        "CSRF_TRUSTED_ORIGINS": "http://localhost:8088,http://127.0.0.1:8088",
        "SECRET_KEY": "__VINOVA_GENERATE__",
        "VINOVA_API_TOKEN_PEPPER": "__VINOVA_GENERATE__",
        "POSTGRES_PASSWORD": "__VINOVA_GENERATE__",
        "REDIS_PASSWORD": "__VINOVA_GENERATE__",
        "DATABASE_URL": f"postgresql://{user}:__VINOVA_GENERATE__@db:5432/{database}",
        "REDIS_URL": "redis://:__VINOVA_GENERATE__@redis:6379/0",
        "CELERY_BROKER_URL": "redis://:__VINOVA_GENERATE__@redis:6379/1",
        "CELERY_RESULT_BACKEND": "redis://:__VINOVA_GENERATE__@redis:6379/2",
        "EMAIL_HOST_PASSWORD": "",
        "S3_SECRET_ACCESS_KEY": "",
        "MINIO_ROOT_PASSWORD": "__VINOVA_GENERATE__",
        "SENTRY_DSN": "",
        "VINOVA_API_DOCS_PUBLIC": "False",
        "VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS": "False",
        "SECURE_SSL_REDIRECT": "False",
        "SECURE_HSTS_SECONDS": "0",
        "NGINX_TLS_ENABLED": "False",
        "NGINX_SERVER_NAME": "_",
        "NGINX_FORWARDED_PROTO": "http",
        "VINOVA_HTTP_PORT": "8088",
        "VINOVA_MAILPIT_PORT": "8026",
        # ES: Identidad efímera de cada instalación; el instalador la regenera. EN: Per-install ephemeral identity.
        "VINOVA_STARTUP_TOKEN": "",
        "VINOVA_SOURCE_REVISION": "",
        "VINOVA_SOURCE_FINGERPRINT": "",
        **email_overrides,
    }
    if preserve_secrets:
        # La réplica empresarial es privada y conserva la identidad operativa
        # original, adaptando únicamente los hosts a los servicios Compose.
        secret_keys = (
            "SECRET_KEY", "VINOVA_API_TOKEN_PEPPER", "POSTGRES_PASSWORD",
            "REDIS_PASSWORD", "BREVO_SMTP_KEY", "EMAIL_HOST_PASSWORD",
            "S3_SECRET_ACCESS_KEY", "MINIO_ROOT_PASSWORD", "SENTRY_DSN",
        )
        overrides.update({key: values.get(key, "") for key in secret_keys})
        postgres_password = quote(values.get("POSTGRES_PASSWORD", ""), safe="")
        redis_password = quote(values.get("REDIS_PASSWORD", ""), safe="")
        overrides.update({
            "DATABASE_URL": f"postgresql://{user}:{postgres_password}@db:5432/{database}",
            "REDIS_URL": f"redis://:{redis_password}@redis:6379/0",
            "CELERY_BROKER_URL": f"redis://:{redis_password}@redis:6379/1",
            "CELERY_RESULT_BACKEND": f"redis://:{redis_password}@redis:6379/2",
        })
    lines = source.read_text(encoding="utf-8-sig").splitlines()
    rendered: list[str] = []
    seen: set[str] = set()
    for raw in lines:
        if "=" in raw and not raw.lstrip().startswith("#"):
            key = raw.split("=", 1)[0].strip()
            if key in overrides:
                rendered.append(f"{key}={overrides[key]}")
                seen.add(key)
                continue
        rendered.append(raw)
    for key, value in overrides.items():
        if key not in seen:
            rendered.append(f"{key}={value}")
    destination.write_text("\n".join(rendered).rstrip() + "\n", encoding="utf-8")


def link_or_copy(source: Path, destination: Path) -> None:
    """ES: Usa enlaces físicos para evitar duplicar 13 GiB. EN: Uses hard links to avoid duplicating 13 GiB."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(source, destination)
    except OSError:
        shutil.copy2(source, destination)


def copy_tree(source: Path, destination: Path, *, hardlink: bool = False) -> None:
    """ES: Copia un árbol preservando metadatos básicos. EN: Copies a tree preserving basic metadata."""
    if not source.exists():
        destination.mkdir(parents=True, exist_ok=True)
        return
    for path in source.rglob("*"):
        relative = path.relative_to(source)
        target = destination / relative
        if path.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        elif path.is_file():
            link_or_copy(path, target) if hardlink else (target.parent.mkdir(parents=True, exist_ok=True), shutil.copy2(path, target))


def portable_build_definitions() -> tuple[tuple[str, str, dict[str, object]], ...]:
    """ES: Describe los cinco artefactos sin acoplarlos al commit global."""

    return (
        ("web", IMAGE_TAGS[0], {"context": str(ROOT), "args": {"REQUIREMENTS_FILE": "production.lock"}}),
        ("db", IMAGE_TAGS[1], {"context": str(ROOT / "docker/postgres")}),
        ("redis", IMAGE_TAGS[2], {"context": str(ROOT / "docker/redis")}),
        ("nginx", IMAGE_TAGS[3], {"context": str(ROOT / "docker/nginx")}),
        ("mailpit", IMAGE_TAGS[4], {"context": str(ROOT / "docker/mailpit")}),
    )


def expected_image_fingerprints() -> dict[str, str]:
    """ES: Calcula la identidad actual por servicio. EN: Computes current per-service identity."""

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from descargar import build_fingerprint

    return {tag: build_fingerprint(build) for _service, tag, build in portable_build_definitions()}


def build_images(*, source_commit: str, allow_build: bool = True) -> dict[str, str]:
    """ES: Reutiliza identidades exactas y reconstruye sólo servicios obsoletos.

    EN: Reuses exact identities and rebuilds only stale services.
    """

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from descargar import image_matches_build, inspect_image, local_images, reuse_compatible_image

    fingerprints = expected_image_fingerprints()
    inventory: list[dict[str, object]] | None = None
    build_date = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    common_args = [
        "--build-arg", f"VCS_REF={source_commit}",
        "--build-arg", f"BUILD_DATE={build_date}",
        "--build-arg", f"VINOVA_BUILD_VERSION={RELEASE_VERSION}",
        "--build-arg", f"VINOVA_BUILD_REPOSITORY={REPOSITORY_URL}",
    ]
    for service, tag, build in portable_build_definitions():
        fingerprint = fingerprints[tag]
        current = inspect_image(tag)
        current_labels = ((current or {}).get("Config") or {}).get("Labels") or {}
        if (
            image_matches_build(current, fingerprint)
            and current_labels.get("org.opencontainers.image.revision") == source_commit
        ):
            print(f"[portable] Reutilizando {service}: identidad {fingerprint[:12]}.")
            continue
        if inventory is None:
            inventory = local_images()
        release_inventory = [
            image
            for image in inventory
            if (((image.get("Config") or {}).get("Labels") or {}).get("org.opencontainers.image.revision"))
            == source_commit
        ]
        if reuse_compatible_image(service, tag, build, fingerprint, release_inventory):
            continue
        if not allow_build:
            raise RuntimeError(f"Imagen ausente u obsoleta para {service}: {tag}")

        arguments = [
            "docker", "build", "--progress", "plain",
            "--build-arg", f"VINOVA_BUILD_FINGERPRINT={fingerprint}",
            *common_args,
        ]
        requirements = (build.get("args") or {}).get("REQUIREMENTS_FILE")
        if requirements:
            arguments.extend(("--build-arg", f"REQUIREMENTS_FILE={requirements}"))
        arguments.extend(("-t", tag, str(build["context"])))
        run(arguments)
        if not image_matches_build(inspect_image(tag), fingerprint):
            raise RuntimeError(f"La imagen reconstruida no conserva su identidad: {tag}")
        inventory = local_images()
    return fingerprints


def portable_compose(*arguments: str) -> list[str]:
    """ES: Comando Compose del Portable instalado en esta PC (8088). EN: Compose command for this PC's Portable (8088)."""

    return [
        "docker", "compose", "--project-name", PORTABLE_PROJECT,
        "--env-file", str(PORTABLE_DIR / ".env.runtime"), "-f", str(PORTABLE_DIR / "docker-compose.yml"), *arguments,
    ]


def export_database(output: Path, *, from_portable: bool = False) -> None:
    """ES: Exporta roles, esquema/datos y conteos sin tocar la base. EN: Exports roles, schema/data, and counts read-only.

    from_portable=True usa la base que el propietario usa a diario (8088, proyecto vinova-portable).
    from_portable=True uses the database the owner uses daily (8088, vinova-portable project).
    """
    output.mkdir(parents=True, exist_ok=True)
    env = parse_env(PORTABLE_DIR / ".env.runtime" if from_portable else ROOT / ".env")
    command = portable_compose("ps", "-q", "db") if from_portable else ["docker", "compose", "ps", "-q", "db"]
    container = run(command, capture=True).stdout.strip()
    if not container:
        raise RuntimeError("El PostgreSQL de origen no está iniciado (abra Docker y VINOVA en 8088).")
    user, database = env["POSTGRES_USER"], env["POSTGRES_DB"]
    with (output / "roles.sql").open("wb") as stream:
        subprocess.run(["docker", "exec", container, "pg_dumpall", "-U", user, "--globals-only"], check=True, stdout=stream)
    with (output / "vinova.dump").open("wb") as stream:
        subprocess.run([
            "docker", "exec", container, "pg_dump", "-U", user, "-d", database,
            "--format=custom", "--compress=9", "--no-owner", "--no-acl",
        ], check=True, stdout=stream)
    # ES: Las estadísticas pueden quedar en cero aunque existan filas; contamos
    # cada tabla exactamente dentro de una sola sesión PostgreSQL de solo lectura.
    # EN: Statistics can remain zero even when rows exist; count each table
    # exactly in one read-only PostgreSQL session.
    table_query = "select schemaname,relname from pg_stat_user_tables order by 1,2"
    table_rows = run(
        ["docker", "exec", container, "psql", "-U", user, "-d", database, "-AtF", "\t", "-c", table_query],
        capture=True,
    ).stdout.splitlines()
    count_queries: list[str] = ["BEGIN TRANSACTION READ ONLY;"]
    for row in table_rows:
        schema, table = row.split("\t", 1)
        identifier = f'"{schema.replace(chr(34), chr(34) * 2)}"."{table.replace(chr(34), chr(34) * 2)}"'
        label = f"{schema}.{table}".replace("'", "''")
        count_queries.append(f"SELECT '{label}=' || COUNT(*) FROM {identifier};")
    count_queries.append("ROLLBACK;")
    process = subprocess.run(
        ["docker", "exec", "-i", container, "psql", "-U", user, "-d", database, "-Atq"],
        cwd=ROOT,
        check=True,
        text=True,
        input="\n".join(count_queries) + "\n",
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    counts = process.stdout
    (output / "source-counts.txt").write_text(counts, encoding="utf-8")


def export_redis(destination: Path) -> None:
    """ES: Copia el AOF/RDB actual sin modificarlo. EN: Copies current AOF/RDB data without changing it."""
    destination.mkdir(parents=True, exist_ok=True)
    run([
        "docker", "run", "--rm", "--pull", "never", "--user", "0:0", "--entrypoint", "sh",
        "--mount", "type=volume,source=vinova-cns_redis_data,target=/source,readonly",
        "--mount", f"type=bind,source={destination.resolve()},target=/target",
        IMAGE_TAGS[0], "-c", "cp -a /source/. /target/",
    ])


def export_volume(volume: str, destination: Path) -> None:
    """ES: Copia un volumen Docker a una carpeta del paquete en solo lectura. EN: Copies a Docker volume read-only."""

    destination.mkdir(parents=True, exist_ok=True)
    run([
        "docker", "run", "--rm", "--pull", "never", "--network", "none", "--user", "0:0", "--entrypoint", "sh",
        "--mount", f"type=volume,source={volume},target=/source,readonly",
        "--mount", f"type=bind,source={destination.resolve()},target=/target",
        IMAGE_TAGS[0], "-c", "cp -R /source/. /target/",
    ])
    # ES: El almacén de secretos del instalador no viaja: los secretos van en .env. EN: Installer vault is not shipped.
    (destination / SECRETS_VAULT).unlink(missing_ok=True)


def source_archive(destination: Path) -> None:
    """ES: Conserva el código estable como recuperación, no como requisito. EN: Keeps stable source for recovery, not deployment."""
    tracked = run(["git", "ls-files", "-z"], capture=True).stdout.split("\0")
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for relative in tracked:
            if relative and not relative.startswith("web_carros/"):
                path = ROOT / relative
                if path.is_file():
                    archive.write(path, relative)


def image_inventory() -> list[dict[str, object]]:
    """ES: Registra ID, tamaño, plataforma, digest y etiquetas OCI.

    EN: Records ID, size, platform, digest, and OCI labels.
    """

    inventory: list[dict[str, object]] = []
    for tag in IMAGE_TAGS:
        data = json.loads(run(["docker", "image", "inspect", tag], capture=True).stdout)[0]
        inventory.append({
            "tag": tag,
            "id": data["Id"],
            "repo_digests": data.get("RepoDigests") or [],
            "size": data["Size"],
            "os": data["Os"],
            "architecture": data["Architecture"],
            "created": data["Created"],
            "labels": (data.get("Config") or {}).get("Labels") or {},
        })
    return inventory


def validate_image_fingerprints(
    images: list[dict[str, object]],
    expected: dict[str, str],
    source_commit: str,
) -> None:
    """ES: Impide publicar imágenes ajenas a los inputs actuales de cada servicio."""

    stale = []
    for image in images:
        tag = str(image.get("tag", ""))
        labels = image.get("labels") or {}
        if (
            tag not in expected
            or labels.get("io.vinova.build.fingerprint") != expected[tag]
            or labels.get("org.opencontainers.image.revision") != source_commit
        ):
            stale.append(tag)
    if stale:
        raise RuntimeError(f"Imágenes obsoletas para el código actual: {', '.join(stale)}")


def can_reuse_image_archive(
    archive: Path,
    previous_manifest: dict[str, object],
    images: list[dict[str, object]],
) -> bool:
    """ES: Reusa el TAR sólo cuando contiene exactamente los IDs actuales."""

    if not archive.is_file():
        return False
    previous = {
        str(image.get("tag")): str(image.get("id"))
        for image in previous_manifest.get("images", [])
        if isinstance(image, dict)
    }
    current = {str(image.get("tag")): str(image.get("id")) for image in images}
    return bool(previous) and previous == current


def sha256(path: Path) -> str:
    """ES: Calcula SHA-256 por bloques. EN: Calculates SHA-256 in chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_manifest(
    package: Path,
    images: list[dict[str, object]],
    release_sha: str,
    *,
    reusable_hashes: dict[str, str] | None = None,
    refreshed_paths: set[str] | None = None,
) -> None:
    """ES: Genera manifiesto y lista SHA-256 final. EN: Generates the final manifest and SHA-256 list."""
    files: dict[str, str] = {}
    reusable_hashes = reusable_hashes or {}
    refreshed_paths = refreshed_paths or set()
    excluded_names = {
        "manifest.json",
        "SHA256SUMS.txt",
        "release-assets.json",
        ".env",
        ".env.runtime",
        ".vinova-portable-state.json",
    }
    for path in sorted(package.rglob("*")):
        if path.is_file() and path.name not in excluded_names and "logs" not in path.parts:
            relative = path.relative_to(package).as_posix()
            if relative.startswith("source/"):
                continue
            files[relative] = (
                reusable_hashes[relative]
                if relative in reusable_hashes and relative not in refreshed_paths
                else sha256(path)
            )
    manifest = {
        "format": 3,
        "product": "VINOVA Portable",
        "version": RELEASE_VERSION,
        "repository": REPOSITORY_URL,
        "stable_sha": STABLE_SHA,
        "source_commit": release_sha,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "minimum_free_bytes": 4 * 2**30,
        "offline": True,
        "images": images,
        "image_fingerprints": {
            str(image["tag"]): (image.get("labels") or {}).get("io.vinova.build.fingerprint")
            for image in images
        },
        "files": files,
    }
    (package / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    checks = [f"{digest}  {relative}" for relative, digest in files.items()]
    checks.append(f"{sha256(package / 'manifest.json')}  manifest.json")
    (package / "SHA256SUMS.txt").write_text("\n".join(checks) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    """ES: Define salida y reutilización segura de imágenes. EN: Defines output and safe image reuse."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "VINOVA-PORTABLE-LITE-PRO")
    parser.add_argument("--skip-build", action="store_true")
    parser.add_argument(
        "--public-release",
        action="store_true",
        help="Genera una entrega pública sin respaldos, documentos ni estado empresarial.",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Actualiza archivos, env, imágenes y manifiesto de un paquete existente sin exportar datos.",
    )
    parser.add_argument(
        "--full-release",
        action="store_true",
        help=(
            "Release completo del propietario: .env con credenciales, pg_dump fresco de la base de 8088, "
            "multimedia y almacenamiento privado de 8088, evidencia y fuente."
        ),
    )
    parser.add_argument(
        "--enterprise-replica",
        action="store_true",
        help="Genera una réplica privada con datos, respaldos y secretos originales.",
    )
    return parser.parse_args()


def update_portable_package(
    package: Path,
    *,
    refresh: bool,
    skip_build: bool = False,
    public_release: bool = False,
    enterprise_replica: bool = False,
    full_release: bool = False,
) -> int:
    """ES: Actualiza la entrega portable preservando datos pesados del paquete.

    EN: Updates the portable delivery while preserving heavy package data.
    """

    branch = run(["git", "branch", "--show-current"], capture=True).stdout.strip()
    head = run(["git", "rev-parse", "HEAD"], capture=True).stdout.strip()
    dirty = run(["git", "status", "--porcelain"], capture=True).stdout.strip()
    ancestor = subprocess.run(
        ["git", "merge-base", "--is-ancestor", STABLE_SHA, head], cwd=ROOT, check=False
    ).returncode == 0
    if branch != "integration/lite-pro" or not ancestor:
        raise RuntimeError(f"Se esperaba integration/lite-pro descendiente de {STABLE_SHA}; actual={branch}@{head}")
    if dirty:
        raise RuntimeError("El paquete portable exige un checkout limpio para vincular código, commit e imágenes.")

    package = package.resolve()
    if package.exists() and any(package.iterdir()) and not refresh:
        raise RuntimeError(f"La salida ya contiene archivos y no fue solicitada una actualización: {package}")

    previous_manifest_data: dict[str, object] = {}
    previous_hashes: dict[str, str] = {}
    previous_manifest = package / "manifest.json"
    if refresh and previous_manifest.is_file():
        try:
            previous_manifest_data = json.loads(previous_manifest.read_text(encoding="utf-8"))
            previous_hashes = previous_manifest_data.get("files", {})
        except (OSError, json.JSONDecodeError):
            previous_manifest_data = {}
            previous_hashes = {}

    if full_release and package.exists() and any(package.iterdir()):
        raise RuntimeError(f"El Release completo exige una carpeta nueva y vacía (pg_dump fresco): {package}")
    package.mkdir(parents=True, exist_ok=True)
    if public_release:
        private_payload = [
            path
            for root in (package / "database", package / "storage", package / "backups")
            if root.exists()
            for path in root.rglob("*")
            if path.is_file()
        ]
        if private_payload:
            raise RuntimeError(
                "La salida pública ya contiene datos privados; utilice una carpeta nueva y vacía."
            )
    for name in ("INSTALAR-VINOVA.bat", "instalador.py", "docker-compose.yml", "README.md", "release-assets.json"):
        shutil.copy2(ROOT / "portable" / name, package / name)
    for directory in ("database", "storage/media", "storage/private", "storage/redis", "evidence/qa_reports", "source", "requisitos", "logs"):
        (package / directory).mkdir(parents=True, exist_ok=True)

    env_source = package / ".env" if (package / ".env").is_file() else ROOT / ".env"
    if full_release:
        # ES: Mismos secretos que la base exportada (SECRET_KEY cifra TOTP); vienen del Portable de 8088.
        # EN: Same secrets as the exported database (SECRET_KEY encrypts TOTP); taken from the 8088 Portable.
        env_source = PORTABLE_DIR / ".env.runtime"
        if not env_source.is_file():
            raise RuntimeError("Falta portable/.env.runtime: instale y use VINOVA Portable (8088) antes del Release completo.")
    render_portable_env(
        env_source,
        package / ".env",
        preserve_secrets=enterprise_replica or full_release,
        static_version=f"{RELEASE_VERSION.split('-', 1)[0]}-{head[:8]}",
    )

    fingerprints = build_images(source_commit=head, allow_build=not skip_build)

    needs_full_build = not public_release and not (package / "database" / "vinova.dump").is_file()
    if full_release:
        export_database(package / "database", from_portable=True)
        export_volume(f"{PORTABLE_PROJECT}_media", package / "storage" / "media")
        export_volume(f"{PORTABLE_PROJECT}_private", package / "storage" / "private")
        copy_tree(ROOT / "private" / "qa_reports", package / "evidence" / "qa_reports", hardlink=True)
    elif needs_full_build:
        export_database(package / "database")
        copy_tree(ROOT / "media", package / "storage" / "media")
        for child in (ROOT / "private").iterdir():
            if child.name == "qa_reports":
                continue
            if child.is_dir():
                copy_tree(child, package / "storage" / "private" / child.name)
            elif child.is_file():
                link_or_copy(child, package / "storage" / "private" / child.name)
        copy_tree(ROOT / "private" / "qa_reports", package / "evidence" / "qa_reports", hardlink=True)
        export_redis(package / "storage" / "redis")
        if enterprise_replica:
            copy_tree(ROOT / "backups", package / "backups", hardlink=True)
    elif public_release:
        # ES: Solo recursos demostrativos de vehículos; nunca documentos, importaciones o avatares.
        # EN: Vehicle demo assets only; never documents, imports, or avatars.
        copy_tree(ROOT / "media" / "vehicles" / "resources", package / "storage" / "media" / "vehicles" / "resources")
        copy_tree(ROOT / "media" / "vehicles" / "variants", package / "storage" / "media" / "vehicles" / "variants")

    source_relative = f"source/vinova-lite-pro-{head[:8]}-source.zip"
    for obsolete_source in (package / "source").glob("vinova-lite-pro-*-source.zip"):
        if obsolete_source.name != Path(source_relative).name:
            obsolete_source.unlink()
    source_archive(package / source_relative)
    image_archive = package / "vinova-images.tar"
    images = image_inventory()
    validate_image_fingerprints(images, fingerprints, head)
    reused_image_archive = can_reuse_image_archive(image_archive, previous_manifest_data, images)
    if reused_image_archive:
        print("[portable] Reutilizando vinova-images.tar: IDs e identidades permanecen vigentes.")
    else:
        run(["docker", "image", "save", "-o", str(image_archive), *IMAGE_TAGS])
    refreshed_paths = {
        ".env",
        "INSTALAR-VINOVA.bat",
        "README.md",
        "docker-compose.yml",
        "instalador.py",
        source_relative,
    }
    if not reused_image_archive:
        refreshed_paths.add("vinova-images.tar")
    write_manifest(
        package,
        images,
        head,
        reusable_hashes=previous_hashes,
        refreshed_paths=refreshed_paths,
    )
    print(f"[portable] PASS {package}")
    return 0


def main() -> int:
    """ES: Construye exactamente la carpeta que se entregará. EN: Builds the exact folder to be delivered."""

    args = parse_args()
    if sum((args.public_release, args.enterprise_replica, args.full_release)) > 1:
        raise RuntimeError("Elija un solo modo: --public-release, --enterprise-replica o --full-release.")
    package = args.output.resolve()
    if package.exists() and any(package.iterdir()) and not args.refresh:
        raise RuntimeError(f"La salida ya contiene archivos: {package}")
    return update_portable_package(
        package,
        refresh=args.refresh,
        skip_build=args.skip_build,
        public_release=args.public_release,
        enterprise_replica=args.enterprise_replica,
        full_release=args.full_release,
    )


if __name__ == "__main__":
    raise SystemExit(main())
