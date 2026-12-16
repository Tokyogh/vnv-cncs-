# -*- coding: utf-8 -*-
"""ES: Instala y opera VINOVA Portable sin dependencias externas de Python.

EN: Installs and operates VINOVA Portable without external Python dependencies.

El instalador nunca construye imágenes ni permite descargas de Docker.
The installer never builds images or permits Docker downloads.
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import ipaddress
import json
import logging
import os
from pathlib import Path
import platform
import re
import secrets
import shutil
import socket
import stat
import subprocess
import sys
import time
import webbrowser
import zipfile
from typing import BinaryIO, Iterable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlparse
from urllib.request import ProxyHandler, Request, build_opener, urlopen


ROOT = Path(__file__).resolve().parent
# ES: Las comprobaciones a 127.0.0.1 nunca pasan por un proxy (redes escolares o corporativas con HTTP(S)_PROXY).
# EN: Checks against 127.0.0.1 never go through a proxy (school/corporate networks with HTTP(S)_PROXY).
LOCAL_OPENER = build_opener(ProxyHandler({}))
REPOSITORY_ROOT = ROOT.parent
COMPOSE_FILE = ROOT / "docker-compose.yml"
ENV_FILE = ROOT / ".env"
RUNTIME_ENV_FILE = ROOT / ".env.runtime"
MANIFEST_FILE = ROOT / "manifest.json"
RELEASE_ASSETS_FILE = ROOT / "release-assets.json"
# ES: True cuando el paquete local completo manda sobre un descriptor que no le corresponde (carpeta copiada sin internet).
# EN: True when the complete local package overrides a descriptor that does not match it (copied folder, offline).
LOCAL_PACKAGE_AUTHORITATIVE = False
REMOTE_RELEASE_DESCRIPTOR = (
    "https://raw.githubusercontent.com/Tokyogh/vnv-cncs-/"
    "integration/lite-pro/portable/release-assets.json"
)
STATE_FILE = ROOT / ".vinova-portable-state.json"
LOG_DIR = ROOT / "logs"
DEFAULT_PROJECT = "vinova-portable"
DEFAULT_HTTP_PORT = 8088
DEFAULT_MAILPIT_PORT = 8026
REQUIRED_SERVICES = ("db", "redis", "mailpit", "web", "celery_worker", "celery_beat", "nginx")
APP_IMAGE = "vinova-portable-web:lite-pro-current"
GENERATE_SENTINEL = "__VINOVA_GENERATE__"
# ES: Respaldos aceptados, en orden de preferencia. EN: Accepted backups, in order of preference.
DUMP_CANDIDATES = (Path("database") / "vinova.dump", Path("backups") / "vinova.dump")
# ES: Secretos locales que deben sobrevivir a una reinstalación desde otra carpeta.
# EN: Local secrets that must survive a reinstall from another folder.
PERSISTED_SECRET_KEYS = ("SECRET_KEY", "VINOVA_API_TOKEN_PEPPER", "POSTGRES_PASSWORD", "REDIS_PASSWORD", "MINIO_ROOT_PASSWORD")
SECRETS_VAULT = ".vinova-portable-secrets.env"
DOCKER_DESKTOP_CANDIDATES = (
    Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Docker" / "Docker" / "Docker Desktop.exe",
    Path(os.environ.get("LOCALAPPDATA", r"C:\Users\Default\AppData\Local")) / "Docker" / "Docker Desktop.exe",
    Path(os.environ.get("LOCALAPPDATA", r"C:\Users\Default\AppData\Local")) / "Programs" / "Docker" / "Docker" / "Docker Desktop.exe",
)
MANUAL_COMPOSE_HINT = (
    "Para comandos manuales use siempre el archivo y el proyecto portables: "
    "docker compose -p vinova-portable --env-file portable\\.env.runtime -f portable\\docker-compose.yml <comando>. "
    "Más simple: INSTALAR-VINOVA.bat compose <comando> (por ejemplo: INSTALAR-VINOVA.bat compose ps)."
)
# ES: «accounts_user» se cuenta aparte, sin las cuentas sintéticas QA (qa-*) que crea app_init.
# EN: «accounts_user» is counted separately, excluding the synthetic QA accounts (qa-*) app_init creates.
SUBSTANTIVE_TABLES = (
    "vehicles_vehicle",
    "sales_salerecord",
    "inventory_inventoryitem",
    "leads_lead",
    "invoices_invoicerecord",
    "appointments_appointmentrequest",
    "post_sales_serviceorder",
)


class InstallError(RuntimeError):
    """ES: Error operativo comprensible para el usuario. EN: User-facing operational error."""


def installation_mode() -> str:
    """ES: Distingue un paquete completo de un ZIP del repositorio.

    EN: Distinguishes a complete package from a repository ZIP.
    """

    if MANIFEST_FILE.is_file():
        return "portable"
    repository_files = (
        REPOSITORY_ROOT / "manage.py",
        REPOSITORY_ROOT / "docker-compose.yml",
        REPOSITORY_ROOT / "descargar.py",
        REPOSITORY_ROOT / "iniciar.py",
    )
    if all(path.is_file() for path in repository_files):
        return "repository"
    return "incomplete"


def delegate_repository(command: str, *, open_browser: bool) -> None:
    """ES: Reutiliza los scripts convencionales en un clon o ZIP del repositorio.

    EN: Reuse the conventional scripts in a repository clone or ZIP.
    """

    logging.info("Modo repositorio/ZIP detectado; manifest.json y el TAR portable no son obligatorios.")
    python = sys.executable
    prepare = [python, str(REPOSITORY_ROOT / "descargar.py")]
    launcher = [python, str(REPOSITORY_ROOT / "iniciar.py")]
    if not open_browser:
        launcher.append("--no-abrir")
    if command in {"install", "update", "repair"}:
        run(prepare)
        run([*launcher, "--espera", "300"])
    elif command == "start":
        run([*launcher, "--espera", "300"])
    elif command == "restart":
        run([python, str(REPOSITORY_ROOT / "iniciar.py"), "--detener"])
        run([*launcher, "--espera", "300"])
    elif command == "stop":
        run([python, str(REPOSITORY_ROOT / "iniciar.py"), "--detener"])
    elif command == "status":
        run([python, str(REPOSITORY_ROOT / "iniciar.py"), "--estado"])
    elif command in {"diagnose", "verify"}:
        run([*prepare, "--verificar"])
    else:
        raise InstallError(f"Operacion no compatible con el modo repositorio: {command}")


def setup_logging() -> Path:
    """ES: Crea un registro persistente sin imprimir secretos. EN: Creates a persistent log without printing secrets."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    path = LOG_DIR / f"vinova-portable-{time.strftime('%Y%m%d-%H%M%S')}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[logging.FileHandler(path, encoding="utf-8"), logging.StreamHandler(sys.stdout)],
    )
    return path


def run(
    command: list[str],
    *,
    check: bool = True,
    capture: bool = False,
    stdin: BinaryIO | None = None,
    timeout: int | None = None,
) -> subprocess.CompletedProcess[str]:
    """ES: Ejecuta un comando y registra solo su nombre seguro. EN: Runs a command and logs only its safe name."""
    logging.info("Ejecutando: %s", " ".join(command[:4]))
    try:
        result = subprocess.run(
            command,
            cwd=ROOT,
            check=False,
            stdin=stdin,
            text=stdin is None,
            capture_output=capture,
            timeout=timeout,
            encoding="utf-8" if capture and stdin is None else None,
            errors="replace" if capture and stdin is None else None,
        )
    except FileNotFoundError as error:
        raise InstallError(f"No se encontró el programa «{command[0]}». ¿Está instalado y en el PATH?") from error
    except subprocess.TimeoutExpired as error:
        raise InstallError(f"El comando «{' '.join(command[:4])}» no respondió en {timeout} s.") from error
    if check and result.returncode:
        detail = (result.stderr or result.stdout or "sin detalle").strip() if capture else "consulte el registro"
        if isinstance(detail, bytes):
            detail = detail.decode("utf-8", "replace")
        if "no such service" in detail.lower():
            detail += "\n" + MANUAL_COMPOSE_HINT
        raise InstallError(f"El comando falló ({result.returncode}): {detail[-1200:]}")
    return result


def executable(name: str) -> str | None:
    """ES: Localiza una herramienta del sistema. EN: Locates a system tool."""
    return shutil.which(name)


def parse_env_file(path: Path) -> dict[str, str]:
    """ES: Lee un archivo de entorno sin exponer valores. EN: Reads an env file without exposing values."""
    values: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def load_env() -> dict[str, str]:
    """ES: Recupera el entorno mutable y conserva metadatos sellados de la versión.

    EN: Restores mutable settings while retaining sealed release metadata.
    """
    if not ENV_FILE.is_file():
        raise InstallError("Falta .env en el paquete portable.")
    sealed = parse_env_file(ENV_FILE)
    if not RUNTIME_ENV_FILE.is_file():
        return sealed
    runtime = parse_env_file(RUNTIME_ENV_FILE)
    for key in (
        "DJANGO_SETTINGS_MODULE",
        "VINOVA_ENVIRONMENT",
        "VINOVA_QA_PROFILE_LOGIN_ENABLED",
        "VINOVA_QA_PROFILE_ACCOUNTS",
        "VINOVA_STATIC_ASSET_VERSION",
        "SENTRY_RELEASE",
    ):
        if sealed.get(key):
            runtime[key] = sealed[key]
    return runtime


def ensure_local_secrets(values: dict[str, str]) -> dict[str, str]:
    """ES: Genera secretos únicos en el equipo sin publicarlos ni registrarlos.

    EN: Generates machine-local secrets without publishing or logging them.
    """

    def generated(key: str, length: int) -> str:
        current = values.get(key, "").strip()
        if current and current != GENERATE_SENTINEL:
            return current
        value = secrets.token_urlsafe(length)
        values[key] = value
        return value

    generated("SECRET_KEY", 64)
    generated("VINOVA_API_TOKEN_PEPPER", 48)
    generated("MINIO_ROOT_PASSWORD", 32)
    database_password = generated("POSTGRES_PASSWORD", 32)
    redis_password = generated("REDIS_PASSWORD", 32)
    database = values.get("POSTGRES_DB", "vinova_pro")
    user = values.get("POSTGRES_USER", "vinova")
    values["DATABASE_URL"] = (
        f"postgresql://{quote(user, safe='')}:{quote(database_password, safe='')}"
        f"@db:5432/{quote(database, safe='')}"
    )
    redis_auth = quote(redis_password, safe="")
    values["REDIS_URL"] = f"redis://:{redis_auth}@redis:6379/0"
    values["CELERY_BROKER_URL"] = f"redis://:{redis_auth}@redis:6379/1"
    values["CELERY_RESULT_BACKEND"] = f"redis://:{redis_auth}@redis:6379/2"
    return values


def save_runtime_env(values: dict[str, str]) -> None:
    """ES: Genera configuración mutable sin alterar el archivo sellado. EN: Generates mutable config without changing the sealed file."""
    values["VINOVA_RUNTIME_ENV_FILE"] = RUNTIME_ENV_FILE.name
    rendered = [f"{key}={value}" for key, value in values.items()]
    RUNTIME_ENV_FILE.write_text("\n".join(rendered).rstrip() + "\n", encoding="utf-8")
    try:
        RUNTIME_ENV_FILE.chmod(0o600)
    except OSError:
        pass


def public_https_origin(value: str) -> tuple[str, str]:
    """ES: Valida origen Brevo con biblioteca estándar. EN: Validates the Brevo origin with the standard library."""

    parsed = urlparse((value or "").strip())
    hostname = (parsed.hostname or "").rstrip(".").lower()
    invalid = (
        parsed.scheme != "https"
        or not hostname
        or parsed.username
        or parsed.password
        or parsed.path not in {"", "/"}
        or parsed.query
        or parsed.fragment
        or hostname == "localhost"
        or hostname.endswith((".localhost", ".local"))
    )
    try:
        address = ipaddress.ip_address(hostname) if hostname else None
    except ValueError:
        address = None
    if invalid or (address is not None and not address.is_global):
        raise InstallError("El paquete Brevo requiere VINOVA_PUBLIC_BASE_URL HTTPS pública.")
    return hostname, f"https://{parsed.netloc}"


def load_state() -> dict[str, object]:
    """ES: Recupera el checkpoint idempotente. EN: Restores the idempotent checkpoint."""
    if not STATE_FILE.is_file():
        return {}
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def save_state(state: dict[str, object]) -> None:
    """ES: Escribe el checkpoint de forma atómica. EN: Writes the checkpoint atomically."""
    temporary = STATE_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(STATE_FILE)


def sha256(path: Path) -> str:
    """ES: Calcula SHA-256 por bloques. EN: Calculates SHA-256 in chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def ensure_free_space(path: Path, required: int, purpose: str) -> None:
    """ES: Falla pronto y con claridad si el disco no alcanza. EN: Fails early and clearly when disk space is short."""

    free = shutil.disk_usage(path).free
    if free < required:
        raise InstallError(
            f"Espacio insuficiente para {purpose}: hay {free / 2**30:.2f} GiB libres en {path.anchor or path} "
            f"y se necesitan {required / 2**30:.2f} GiB. Libere espacio y vuelva a ejecutar el BAT."
        )


def download_release_asset(asset: dict[str, object]) -> Path:
    """ES: Descarga un asset oficial y valida tamaño y SHA-256 antes de publicarlo localmente."""

    name = str(asset.get("name") or "")
    url = str(asset.get("url") or "")
    expected_hash = str(asset.get("sha256") or "").lower()
    expected_size = int(asset.get("bytes") or 0)
    if not name or Path(name).name != name:
        raise InstallError("El descriptor de Release contiene un nombre de asset inválido.")
    if not url.startswith("https://github.com/Tokyogh/vnv-cncs-/releases/download/"):
        raise InstallError(f"URL de Release no autorizada para {name}.")
    if not re.fullmatch(r"[0-9a-f]{64}", expected_hash) or expected_size <= 0:
        raise InstallError(f"Identidad incompleta para el asset {name}.")

    target = ROOT / name
    # ES: Modo sin conexión: el asset copiado por USB en portable\ o en la raíz de la carpeta se acepta si su SHA-256 coincide.
    # EN: Offline mode: an asset copied by USB into portable\ or the folder root is accepted when its SHA-256 matches.
    for candidate in (target, REPOSITORY_ROOT / name):
        if candidate.is_file() and candidate.stat().st_size == expected_size and sha256(candidate) == expected_hash:
            if candidate != target:
                shutil.move(str(candidate), str(target))
                logging.info("Asset local trasladado a portable: %s", name)
            logging.info("Asset Release vigente: %s", name)
            return target

    if target.is_file():
        logging.warning("El archivo local %s no coincide con el Release; se descargará de nuevo.", name)
    ensure_free_space(ROOT, expected_size + 512 * 2**20, f"descargar {name}")
    # ES: Una descarga cortada se reanuda desde el archivo .part (HTTP Range) en vez de empezar de cero.
    # EN: An interrupted download resumes from the .part file (HTTP Range) instead of starting over.
    partial = target.with_name(target.name + ".descarga")
    last_error: Exception | None = None
    for attempt in range(1, 6):
        offset = partial.stat().st_size if partial.is_file() else 0
        if offset > expected_size:
            partial.unlink()
            offset = 0
        digest = hashlib.sha256()
        if offset:
            with partial.open("rb") as existing:
                for block in iter(lambda: existing.read(8 * 2**20), b""):
                    digest.update(block)
        headers = {"User-Agent": "VINOVA-Portable/2.0", "Accept": "application/octet-stream"}
        if offset:
            headers["Range"] = f"bytes={offset}-"
            logging.info("Reanudando descarga de %s desde %.2f MiB.", name, offset / 2**20)
        else:
            logging.info("Descargando asset Release: %s (%.2f MiB)", name, expected_size / 2**20)
        try:
            with urlopen(Request(url, headers=headers), timeout=120) as response:
                if offset and getattr(response, "status", 200) != 206:
                    offset = 0  # ES: El servidor ignoró Range. EN: Server ignored Range.
                    digest = hashlib.sha256()
                received = offset
                next_progress = (received // (64 * 2**20) + 1) * 64 * 2**20
                with partial.open("ab" if offset else "wb") as output:
                    while block := response.read(8 * 2**20):
                        output.write(block)
                        digest.update(block)
                        received += len(block)
                        if received >= next_progress:
                            logging.info("Descarga %s: %.0f%%", name, min(100, received * 100 / expected_size))
                            next_progress += 64 * 2**20
            if received == expected_size and digest.hexdigest() == expected_hash:
                partial.replace(target)
                logging.info("Asset Release verificado: %s", name)
                return target
            partial.unlink(missing_ok=True)
            last_error = InstallError(f"SHA-256 o tamaño inválido para {name}; se descarta y se reintenta.")
        except (URLError, OSError, TimeoutError) as error:
            last_error = error
        logging.warning("Intento %s/5 de descarga de %s falló: %s", attempt, name, last_error)
        time.sleep(min(30, 3 * attempt))
    raise InstallError(
        f"No se pudo descargar {name} desde GitHub ({last_error}). Compruebe internet y vuelva a ejecutar el BAT: "
        "la descarga continuará donde quedó. Sin internet, copie vinova-images.tar y el ZIP de datos dentro de portable\\."
    )


def _release_member_parts(name: str) -> tuple[str, ...]:
    """ES: Normaliza una entrada del ZIP (admite el prefijo ``./`` de bsdtar/tar) y rechaza rutas inseguras.

    EN: Normalizes a ZIP entry (accepts the ``./`` prefix written by bsdtar/tar) and rejects unsafe paths.
    """

    normalized = name.replace("\\", "/").rstrip("/")
    raw_parts = [part for part in normalized.split("/") if part]
    if normalized.startswith("/") or ".." in raw_parts or any(":" in part for part in raw_parts):
        raise InstallError(f"Ruta insegura dentro del asset: {name}")
    return tuple(part for part in raw_parts if part != ".")


def extract_release_data(archive: Path) -> None:
    """ES: Extrae configuración y datos sin sobrescribir archivos distintos ya existentes."""

    replaceable_delivery_files = {
        "INSTALAR-VINOVA.bat", "README.md", "docker-compose.yml", "instalador.py",
        "release-assets.json", "manifest.json", "SHA256SUMS.txt",
    }
    allowed_files = {".env", ".vinova-portable-state.json", *replaceable_delivery_files}
    allowed_directories = {"database", "storage", "source", "evidence", "logs", "requisitos", "backups"}
    with zipfile.ZipFile(archive) as bundle:
        members = bundle.infolist()
        for member in members:
            parts = _release_member_parts(member.filename)
            if not parts:
                continue  # ES: Entrada raíz "./". EN: Root entry "./".
            relative = "/".join(parts)
            allowed = relative in allowed_files or parts[0] in allowed_directories
            mode = (member.external_attr >> 16) & 0o170000
            if not allowed or mode == stat.S_IFLNK:
                raise InstallError(f"Contenido no autorizado dentro del asset: {member.filename}")

        # El manifiesto se publica al final: su presencia indica una hidratación completa.
        members.sort(key=lambda item: _release_member_parts(item.filename) == ("manifest.json",))
        for member in members:
            parts = _release_member_parts(member.filename)
            if not parts:
                continue
            target = ROOT.joinpath(*parts)
            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            candidate = target.with_name(target.name + ".release-part")
            candidate.unlink(missing_ok=True)
            with bundle.open(member) as source, candidate.open("wb") as output:
                shutil.copyfileobj(source, output, length=8 * 2**20)
            if target.exists():
                if target.is_file() and sha256(target) == sha256(candidate):
                    candidate.unlink()
                    continue
                relative = target.relative_to(ROOT).as_posix()
                if relative == ".env":
                    release_values = parse_env_file(candidate)
                    metadata = {
                        key: release_values[key]
                        for key in ("VINOVA_STATIC_ASSET_VERSION", "SENTRY_RELEASE")
                        if release_values.get(key)
                    }
                    rendered = []
                    seen = set()
                    for line in target.read_text(encoding="utf-8-sig").splitlines():
                        key = line.split("=", 1)[0].strip() if "=" in line and not line.lstrip().startswith("#") else ""
                        if key in metadata:
                            rendered.append(f"{key}={metadata[key]}")
                            seen.add(key)
                        else:
                            rendered.append(line)
                    rendered.extend(f"{key}={value}" for key, value in metadata.items() if key not in seen)
                    target.write_text("\n".join(rendered).rstrip() + "\n", encoding="utf-8")
                    candidate.unlink()
                    continue
                if relative == ".vinova-portable-state.json" or relative.startswith("logs/"):
                    candidate.unlink()
                    logging.info("Se conserva el recurso local existente: %s", relative)
                    continue
                if relative.startswith(("database/", "storage/", "backups/", "evidence/")):
                    # ES: No se borra nada: la copia local distinta se aparta y se usa la del Release (el manifiesto la exige).
                    # EN: Nothing is deleted: the differing local copy is set aside and the Release one is used.
                    aside = ROOT / "anteriores" / time.strftime("%Y%m%d-%H%M%S") / relative
                    aside.parent.mkdir(parents=True, exist_ok=True)
                    target.replace(aside)
                    candidate.replace(target)
                    logging.warning("Copia local distinta apartada en %s", aside.relative_to(ROOT).as_posix())
                    continue
                if relative in replaceable_delivery_files or relative.startswith("source/"):
                    candidate.replace(target)
                    continue
                candidate.unlink()
                raise InstallError(f"Se conserva el archivo local existente y diferente: {target.relative_to(ROOT)}")
            candidate.replace(target)


def _validated_release_descriptor(raw: object) -> dict[str, object]:
    """Validate the trusted GitHub Release descriptor before using any URL."""

    if not isinstance(raw, dict):
        raise InstallError("El descriptor de Release no es un objeto válido.")
    source_commit = str(raw.get("source_commit") or "")
    if not re.fullmatch(r"[0-9a-f]{40}", source_commit):
        raise InstallError("El descriptor de Release no declara una revisión fuente válida.")
    if raw.get("repository") != "Tokyogh/vnv-cncs-":
        raise InstallError("El descriptor de Release pertenece a otro repositorio.")
    assets = raw.get("assets")
    if not isinstance(assets, list) or not assets:
        raise InstallError("El descriptor de Release no contiene assets.")
    kinds = {asset.get("kind") for asset in assets if isinstance(asset, dict)}
    if not {"image_tar", "data_zip"}.issubset(kinds):
        raise InstallError("El descriptor no contiene todos los recursos portables.")
    return raw


def refresh_release_descriptor() -> bool:
    """Fetch a newer public descriptor and never downgrade a local package."""

    local: dict[str, object] = {}
    if RELEASE_ASSETS_FILE.is_file():
        local = _validated_release_descriptor(json.loads(RELEASE_ASSETS_FILE.read_text(encoding="utf-8")))
    request = Request(
        REMOTE_RELEASE_DESCRIPTOR,
        headers={"User-Agent": "VINOVA-Portable/2.0", "Accept": "application/json"},
    )
    try:
        with urlopen(request, timeout=15) as response:
            remote = _validated_release_descriptor(json.loads(response.read().decode("utf-8")))
    except (URLError, OSError, TimeoutError, json.JSONDecodeError, InstallError) as error:
        logging.warning(
            "No se pudo consultar el descriptor remoto; se verificará estrictamente la versión local: %s",
            error,
        )
        return False
    local_rank = int(local.get("release_revision") or 0)
    remote_rank = int(remote.get("release_revision") or 0)
    if local and remote_rank < local_rank:
        logging.warning("Se ignoró un descriptor remoto anterior al descriptor local.")
        return False
    if local.get("source_commit") == remote.get("source_commit"):
        return False
    if remote_rank <= local_rank:
        logging.warning("El descriptor remoto distinto no tiene una revisión superior; no se aplicó.")
        return False
    temporary = RELEASE_ASSETS_FILE.with_suffix(".json.part")
    temporary.write_text(json.dumps(remote, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(RELEASE_ASSETS_FILE)
    logging.info("Descriptor de Release más reciente recuperado: %s.", remote["source_commit"])
    return True


def local_package_overrides_descriptor(descriptor_commit: str) -> bool:
    """ES: Un paquete local completo (manifiesto íntegro + TAR de imágenes) manda sobre un descriptor de otra revisión
    que no se actualizó desde internet: así una carpeta copiada por USB instala sin descargar nada.

    EN: A complete local package (intact manifest + image TAR) overrides a descriptor of another revision that was not
    refreshed online, so a folder copied by USB installs without downloading anything.
    """

    global LOCAL_PACKAGE_AUTHORITATIVE
    if not MANIFEST_FILE.is_file() or not image_archive_parts():
        return False
    try:
        current = verify_integrity(compare_descriptor=False)
    except (InstallError, OSError, json.JSONDecodeError):
        return False
    local_commit = str(current.get("source_commit") or "")
    if not local_commit or local_commit == descriptor_commit:
        return False
    logging.warning(
        "release-assets.json apunta a %s, pero esta carpeta ya trae el paquete completo %s; se instala el paquete local "
        "sin descargar nada.",
        descriptor_commit[:12] or "otra revisión",
        local_commit[:12],
    )
    LOCAL_PACKAGE_AUTHORITATIVE = True
    return True


def hydrate_repository_release(*, refreshed: bool = False) -> bool:
    """ES: Convierte el ZIP de GitHub en el portable completo usando assets de Release verificados."""

    if not RELEASE_ASSETS_FILE.is_file():
        raise InstallError("Falta portable/release-assets.json para recuperar los recursos completos.")
    descriptor = _validated_release_descriptor(json.loads(RELEASE_ASSETS_FILE.read_text(encoding="utf-8")))
    if not refreshed and local_package_overrides_descriptor(str(descriptor.get("source_commit") or "")):
        return False
    assets = descriptor["assets"]
    data_asset: dict[str, object] | None = None
    # ES: Multimedia > 2 GiB viaja como asset aparte (límite de GitHub) y se extrae antes que los datos.
    # EN: Media > 2 GiB ships as a separate asset (GitHub limit) and is extracted before the data.
    media_assets: list[dict[str, object]] = []
    pending = sum(
        int(item.get("bytes") or 0)
        for item in assets
        if isinstance(item, dict) and not (ROOT / str(item.get("name") or "-")).is_file()
    )
    if pending:
        ensure_free_space(ROOT, int(pending * 2.2) + 2 * 2**30, "descargar, extraer e importar VINOVA")
    for raw_asset in assets:
        if not isinstance(raw_asset, dict):
            raise InstallError("Descriptor de asset inválido.")
        if raw_asset.get("kind") == "data_zip":
            data_asset = raw_asset
        elif raw_asset.get("kind") == "media_zip":
            media_assets.append(raw_asset)
        elif raw_asset.get("kind") == "image_tar":
            download_release_asset(raw_asset)
    if data_asset is None:
        raise InstallError("El Release no declara el paquete de datos portable.")
    descriptor_commit = str(descriptor.get("source_commit") or "")
    if MANIFEST_FILE.is_file():
        try:
            current = verify_integrity(compare_descriptor=False)
        except (InstallError, OSError, json.JSONDecodeError):
            current = {}
        if current and current.get("source_commit") == descriptor_commit:
            logging.info("Manifiesto vigente; se recuperaron únicamente los assets faltantes.")
            return False
    for media_asset in media_assets:
        extract_release_data(download_release_asset(media_asset))
    data_archive = download_release_asset(data_asset)
    extract_release_data(data_archive)
    # ES: El ZIP verificado se conserva para reinstalar sin volver a descargarlo.
    # EN: The verified ZIP is kept so a reinstall does not need to download it again.
    verify_integrity()
    logging.info("Recursos completos recuperados desde GitHub Releases.")
    return True


TEXT_SUFFIXES = {".py", ".md", ".yml", ".yaml", ".bat", ".json", ".txt", ".sql", ".sh", ".env"}


def matches_expected_hash(path: Path, expected: str) -> bool:
    """ES: Compara SHA-256; en texto tolera diferencias CRLF/LF de Git en Windows.

    EN: Compares SHA-256; for text files tolerates Git CRLF/LF differences on Windows.
    """

    if sha256(path) == expected:
        return True
    if path.suffix.lower() not in TEXT_SUFFIXES:
        return False
    unix = path.read_bytes().replace(b"\r\n", b"\n")
    return expected in {hashlib.sha256(unix).hexdigest(), hashlib.sha256(unix.replace(b"\n", b"\r\n")).hexdigest()}


def verify_integrity(*, compare_descriptor: bool = True) -> dict[str, object]:
    """ES: Valida manifiesto, archivos y sumas. EN: Validates manifest, files, and checksums."""
    if not MANIFEST_FILE.is_file():
        raise InstallError("Falta manifest.json.")
    manifest = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
    source_commit = str(manifest.get("source_commit") or "")
    if not re.fullmatch(r"[0-9a-f]{40}", source_commit):
        raise InstallError("El manifiesto no declara una revisión fuente válida.")
    images = manifest.get("images")
    if not isinstance(images, list) or len(images) != 5:
        raise InstallError("El manifiesto debe declarar exactamente las cinco imágenes VINOVA.")
    if compare_descriptor and RELEASE_ASSETS_FILE.is_file() and not LOCAL_PACKAGE_AUTHORITATIVE:
        descriptor = _validated_release_descriptor(json.loads(RELEASE_ASSETS_FILE.read_text(encoding="utf-8")))
        if descriptor.get("source_commit") != source_commit:
            raise InstallError("El descriptor, el manifiesto y las imágenes no pertenecen a la misma revisión.")
    failures: list[str] = []
    for relative, expected in manifest.get("files", {}).items():
        path = ROOT / relative
        if not path.is_file():
            failures.append(f"faltante: {relative}")
        elif not matches_expected_hash(path, expected):
            failures.append(f"suma inválida: {relative}")
    if failures:
        raise InstallError("Integridad inválida: " + "; ".join(failures[:12]))
    logging.info("Integridad aprobada: %s archivos.", len(manifest.get("files", {})))
    return manifest


def is_admin() -> bool:
    """ES: Detecta elevación en Windows. EN: Detects elevation on Windows."""
    if os.name != "nt":
        return hasattr(os, "geteuid") and os.geteuid() == 0
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except (AttributeError, OSError):
        return False


def port_available(port: int) -> bool:
    """ES: Comprueba si un puerto local está libre. EN: Checks whether a local port is free.

    En Windows SO_REUSEADDR permite enlazar un puerto ocupado; por eso se usa SO_EXCLUSIVEADDRUSE
    y además se prueba una conexión real. On Windows SO_REUSEADDR binds busy ports, so
    SO_EXCLUSIVEADDRUSE is used and a real connection is also attempted.
    """
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return False
    except OSError:
        pass
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        exclusive = getattr(socket, "SO_EXCLUSIVEADDRUSE", None)
        if exclusive is not None:
            probe.setsockopt(socket.SOL_SOCKET, exclusive, 1)
        try:
            probe.bind(("127.0.0.1", port))
        except OSError:
            return False
    return True


def choose_port(preferred: int, reserved: Iterable[int] = ()) -> int:
    """ES: Selecciona un puerto libre sin tocar otros procesos. EN: Selects a free port without touching other processes."""
    blocked = set(reserved)
    for port in range(preferred, preferred + 100):
        if port not in blocked and port_available(port):
            return port
    raise InstallError(f"No hay un puerto libre entre {preferred} y {preferred + 99}.")


def compose(
    project: str, *arguments: str, check: bool = True, capture: bool = False, timeout: int | None = None
) -> subprocess.CompletedProcess[str]:
    """ES: Ejecuta Compose con proyecto y archivos aislados. EN: Runs Compose with isolated project and files."""
    command = [
        "docker", "compose", "--ansi", "never", "--project-name", project,
        "--env-file", str(RUNTIME_ENV_FILE), "-f", str(COMPOSE_FILE), *arguments,
    ]
    return run(command, check=check, capture=capture, timeout=timeout)


def explain_docker_failure(detail: str) -> str:
    """ES: Traduce errores típicos del motor Docker a instrucciones concretas.

    EN: Translates typical Docker engine errors into concrete instructions.
    """

    text = detail.lower()
    if "access is denied" in text or "acceso denegado" in text or "permission denied" in text:
        return (
            "Docker Desktop está en marcha, pero esta cuenta de Windows no tiene permiso para usarlo. "
            "Un administrador debe agregar el usuario al grupo local «docker-users» y cerrar/abrir la sesión de Windows."
        )
    if "500 internal server error" in text or "check if the server supports the requested api version" in text:
        return (
            "Docker Desktop está abierto, pero su motor no responde (suele pasar tras suspender la PC). "
            "Reinícielo: clic derecho en el icono de la ballena → «Restart» (o cierre y abra Docker Desktop) "
            "y vuelva a ejecutar el BAT."
        )
    if "windows containers" in text or "windows/" in text:
        return "Docker está en modo de contenedores Windows. Clic derecho en la ballena → «Switch to Linux containers»."
    if "wsl" in text and ("update" in text or "kernel" in text):
        return "WSL2 necesita actualizarse: ejecute «wsl --update» y reinicie Docker Desktop."
    return (
        "Docker Desktop está instalado, pero el motor no responde. Ábralo, espere a que diga «Engine running» "
        "y vuelva a ejecutar el BAT."
    )


def docker_ready() -> tuple[bool, str]:
    """ES: Comprueba CLI, Compose y motor Linux. EN: Checks CLI, Compose, and Linux engine."""
    if not executable("docker"):
        return False, "Docker no está instalado o no está en PATH. Instale Docker Desktop y vuelva a ejecutar el BAT."
    version = run(["docker", "version", "--format", "{{.Server.Os}}/{{.Server.Arch}}"], check=False, capture=True, timeout=60)
    if version.returncode:
        return False, explain_docker_failure(f"{version.stderr}\n{version.stdout}")
    if not version.stdout.strip().startswith("linux/"):
        return False, explain_docker_failure("windows containers")
    compose_version = run(["docker", "compose", "version", "--short"], check=False, capture=True, timeout=60)
    if compose_version.returncode:
        return False, "El complemento Docker Compose v2 no está disponible. Actualice Docker Desktop."
    return True, f"Docker {version.stdout.strip()} · Compose {compose_version.stdout.strip()}"


def ensure_docker_running(*, wait_seconds: int = 240) -> str:
    """ES: Si Docker Desktop está apagado, lo explica, intenta arrancarlo (sin administrador) y espera.

    EN: If Docker Desktop is off, explains it, tries to start it (no admin needed) and waits.
    """

    ready, detail = docker_ready()
    if ready:
        return detail
    if not executable("docker"):
        raise InstallError(detail)
    logging.warning("Docker no está listo: %s", detail)
    launcher = next((path for path in DOCKER_DESKTOP_CANDIDATES if path.is_file()), None)
    if os.name == "nt" and launcher and "docker-users" not in detail:
        desktop_running = "docker desktop.exe" in run(
            ["tasklist", "/FI", "IMAGENAME eq Docker Desktop.exe"], check=False, capture=True
        ).stdout.lower()
        if not desktop_running:
            logging.info("Iniciando Docker Desktop automáticamente; puede tardar uno o dos minutos...")
            try:
                subprocess.Popen([str(launcher)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except OSError as error:
                logging.warning("No se pudo abrir Docker Desktop: %s", error)
    elif os.name == "nt" and not launcher:
        logging.warning("No se encontró Docker Desktop.exe; ábralo manualmente desde el menú Inicio.")
    deadline = time.monotonic() + wait_seconds
    next_notice = time.monotonic() + 30
    while time.monotonic() < deadline:
        time.sleep(5)
        ready, detail = docker_ready()
        if ready:
            logging.info("Motor Docker disponible: %s", detail)
            return detail
        if time.monotonic() >= next_notice:
            logging.info("Esperando a Docker Desktop... (%s)", detail)
            next_notice = time.monotonic() + 30
    raise InstallError(detail)


def port_owner(port: int) -> dict[str, str] | None:
    """ES: Identifica quién ocupa un puerto: contenedor (proyecto y carpeta) o proceso de Windows.

    EN: Identifies who holds a port: a container (project and folder) or a Windows process.
    """

    if port_available(port):
        return None
    probe = run(
        ["docker", "ps", "--filter", f"publish={port}", "--format",
         '{{.Names}}|{{.Label "com.docker.compose.project"}}|{{.Label "com.docker.compose.project.working_dir"}}'],
        check=False, capture=True,
    )
    for line in (probe.stdout or "").splitlines():
        name, _, rest = line.partition("|")
        project, _, working_dir = rest.partition("|")
        if name:
            return {"kind": "container", "name": name, "project": project, "working_dir": working_dir}
    owner = {"kind": "process", "name": "desconocido", "pid": "?"}
    if os.name == "nt":
        netstat = run(["netstat", "-ano", "-p", "TCP"], check=False, capture=True).stdout or ""
        for line in netstat.splitlines():
            columns = line.split()
            if len(columns) >= 5 and columns[1].endswith(f":{port}") and columns[3].upper() in {"LISTENING", "ESCUCHANDO"}:
                owner["pid"] = columns[4]
                task = run(["tasklist", "/FI", f"PID eq {columns[4]}", "/FO", "CSV", "/NH"], check=False, capture=True).stdout or ""
                if task.startswith('"'):
                    owner["name"] = task.split('","', 1)[0].strip('"')
                break
    return owner


def same_folder(left: str, right: Path) -> bool:
    """ES: Compara carpetas sin distinguir mayúsculas en Windows. EN: Case-insensitive folder comparison on Windows."""

    try:
        return os.path.normcase(str(Path(left).resolve())) == os.path.normcase(str(right.resolve()))
    except OSError:
        return False


def ensure_http_port(project: str, port: int) -> None:
    """ES: El puerto es fijo: si otro proyecto, carpeta o programa lo ocupa, dice quién y se detiene.

    EN: The port is fixed: if another project, folder or program holds it, says who and stops.
    """

    owner = port_owner(port)
    if owner is None:
        return
    if owner["kind"] == "container" and owner["project"] == project and same_folder(owner["working_dir"], ROOT):
        return  # ES: Es esta misma instalación. EN: It is this very installation.
    if owner["kind"] == "container":
        origin = owner["working_dir"] or "carpeta desconocida"
        message = (
            f"El puerto {port} lo ocupa el contenedor «{owner['name']}» del proyecto «{owner['project'] or '?'}» "
            f"iniciado desde «{origin}»."
        )
        if owner["project"] == project:
            message += (
                " Es otra copia de VINOVA Portable con el mismo proyecto (comparte la misma base de datos). "
                "Deténgala con su propio INSTALAR-VINOVA.bat (opción 4) o confirme aquí para continuar con esta carpeta."
            )
            if sys.stdin and sys.stdin.isatty():
                answer = input(f"¿Detener esa copia (sin borrar datos) y continuar con esta carpeta? [s/N]: ").strip().lower()
                if answer in {"s", "si", "sí", "y", "yes"}:
                    run(["docker", "compose", "--project-name", project, "stop"], check=False)
                    if port_owner(port) is None:
                        logging.info("Copia anterior detenida; se continúa con esta carpeta.")
                        return
        else:
            message += " Deténgala desde su carpeta o desde Docker Desktop y vuelva a ejecutar el BAT."
        raise InstallError(message)
    raise InstallError(
        f"El puerto {port} lo ocupa el programa «{owner['name']}» (PID {owner['pid']}). "
        "VINOVA usa siempre ese puerto: cierre ese programa y vuelva a ejecutar el BAT."
    )


def wsl_status() -> tuple[bool, str]:
    """ES: Comprueba WSL2 sin modificar el sistema. EN: Checks WSL2 without modifying the system."""
    if os.name != "nt":
        return True, "No aplica fuera de Windows."
    if not executable("wsl"):
        return False, "WSL no está instalado."
    result = run(["wsl", "--status"], check=False, capture=True)
    if result.returncode:
        return False, "WSL está instalado, pero no está inicializado correctamente."
    return True, "WSL responde correctamente."


def enable_windows_requirements() -> bool:
    """ES: Habilita componentes oficiales cuando hay privilegios. EN: Enables official components when elevated.

    Sin administrador no falla: explica qué requiere elevación y continúa con lo demás.
    Without admin rights it does not fail: it explains what needs elevation and continues.
    """
    if os.name != "nt":
        return False
    if not is_admin():
        logging.warning(
            "Sin permisos de administrador no se pueden activar WSL ni VirtualMachinePlatform. "
            "Si Docker Desktop ya funciona, no hace falta: la instalación continúa. Si no funciona, pida a un "
            "administrador que ejecute INSTALAR-VINOVA.bat con clic derecho → «Ejecutar como administrador» → modo completo."
        )
        return False
    commands = (
        ["dism.exe", "/online", "/enable-feature", "/featurename:Microsoft-Windows-Subsystem-Linux", "/all", "/norestart"],
        ["dism.exe", "/online", "/enable-feature", "/featurename:VirtualMachinePlatform", "/all", "/norestart"],
    )
    for command in commands:
        result = run(command, check=False)
        if result.returncode not in (0, 3010):
            raise InstallError("Windows no permitió habilitar WSL/VirtualMachinePlatform.")
    installer = ROOT / "requisitos" / "Docker Desktop Installer.exe"
    if not executable("docker") and installer.is_file():
        run([str(installer), "install", "--accept-license"], check=True)
    logging.warning("Windows puede requerir reinicio. Vuelva a ejecutar el instalador después del reinicio.")
    return True


def diagnose(project: str) -> bool:
    """ES: Presenta causas concretas sin alterar servicios. EN: Reports concrete causes without changing services."""
    logging.info("Sistema: %s %s · Python %s", platform.platform(), platform.machine(), platform.python_version())
    disk = shutil.disk_usage(ROOT)
    logging.info("Disco libre: %.2f GiB de %.2f GiB", disk.free / 2**30, disk.total / 2**30)
    logging.info("Administrador: %s", "sí" if is_admin() else "no")
    wsl_ok, wsl_detail = wsl_status()
    docker_ok, docker_detail = docker_ready()
    logging.info("WSL: %s", wsl_detail)
    logging.info("Docker: %s", docker_detail)
    missing = [path.name for path in (COMPOSE_FILE, ENV_FILE, MANIFEST_FILE) if not path.is_file()]
    if missing:
        logging.error("Archivos faltantes: %s", ", ".join(missing))
    port_ok = True
    if docker_ok:
        owner = port_owner(DEFAULT_HTTP_PORT)
        if owner is None:
            logging.info("Puerto %s: libre.", DEFAULT_HTTP_PORT)
        elif owner["kind"] == "container" and owner["project"] == project and same_folder(owner["working_dir"], ROOT):
            logging.info("Puerto %s: esta instalación de VINOVA.", DEFAULT_HTTP_PORT)
        else:
            port_ok = False
            logging.error("Puerto %s ocupado por: %s", DEFAULT_HTTP_PORT, owner)
        if RUNTIME_ENV_FILE.is_file():
            compose(project, "ps", "--all", check=False)
    logging.info("Respaldo disponible: %s", find_dump() or "ninguno")
    logging.info(MANUAL_COMPOSE_HINT)
    return wsl_ok and docker_ok and port_ok and not missing


def image_archive_parts() -> list[Path]:
    """ES: Localiza el TAR o sus partes FAT32. EN: Locates the TAR or its FAT32 parts."""
    archive = ROOT / "vinova-images.tar"
    if archive.is_file():
        return [archive]
    # ES: Solo partes numeradas (FAT32); nunca descargas temporales. EN: Numbered parts only; never temporary downloads.
    return sorted(path for path in ROOT.glob("vinova-images.tar.part*") if path.name.rsplit("part", 1)[-1].isdigit())


def verify_image_labels(image: dict[str, object]) -> None:
    """ES: Contrasta etiquetas OCI y commit declarados en el manifiesto.

    EN: Compares declared OCI labels and commit with the local image.
    """

    expected_labels = image.get("labels") or {}
    if not expected_labels:
        return
    probe = run(["docker", "image", "inspect", str(image["tag"]), "--format", "{{json .Config.Labels}}"], capture=True)
    try:
        actual_labels = json.loads(probe.stdout.strip() or "{}")
    except json.JSONDecodeError as exc:
        raise InstallError(f"Etiquetas OCI ilegibles para {image['tag']}.") from exc
    for key, value in expected_labels.items():
        if actual_labels.get(key) != value:
            raise InstallError(f"Etiqueta OCI {key} distinta en {image['tag']}.")


def image_id_of(reference: str) -> str:
    """ES: ID local de una imagen o cadena vacía. EN: Local image ID or empty string."""

    probe = run(["docker", "image", "inspect", reference, "--format", "{{.Id}}"], check=False, capture=True)
    return probe.stdout.strip() if probe.returncode == 0 else ""


def retag_by_id(image: dict[str, object]) -> bool:
    """ES: Si la imagen exacta (mismo ID de contenido) existe sin su etiqueta, la vuelve a etiquetar.

    EN: If the exact image (same content ID) exists without its tag, re-tags it.
    Cubre la imagen de Mailpit u otra con etiqueta ausente. Covers Mailpit or any image with a missing tag.
    """

    expected_id = str(image["id"])
    if image_id_of(expected_id) != expected_id:
        return False
    run(["docker", "tag", expected_id, str(image["tag"])])
    logging.warning("Etiqueta %s recuperada desde la imagen local %s.", image["tag"], expected_id[:19])
    return image_id_of(str(image["tag"])) == expected_id


def local_build_accepted(image: dict[str, object], state: dict[str, object]) -> bool:
    """ES: Respeta la imagen web construida por ACTUALIZAR.bat en esta PC (no la reemplaza por la del paquete).

    EN: Keeps the web image built by ACTUALIZAR.bat on this PC (does not replace it with the package one).
    """

    local = state.get("local_build") or {}
    return bool(
        image.get("tag") == APP_IMAGE
        and isinstance(local, dict)
        and local.get("image_id")
        and image_id_of(APP_IMAGE) == local.get("image_id")
    )


def docker_data_drive() -> Path:
    """ES: Unidad donde Docker Desktop guarda imágenes (WSL). EN: Drive where Docker Desktop stores images (WSL)."""

    return Path(os.environ.get("LOCALAPPDATA") or ROOT)


def load_images(manifest: dict[str, object], state: dict[str, object] | None = None) -> None:
    """ES: Importa imágenes mediante streaming y confirma IDs. EN: Streams images in and confirms IDs."""
    state = state or {}
    expected_images = manifest.get("images", [])
    expected_fingerprints = manifest.get("image_fingerprints") or {}
    if not expected_fingerprints:
        raise InstallError("El manifiesto no declara identidades de build por imagen.")
    for image in expected_images:
        labels = image.get("labels") or {}
        if expected_fingerprints.get(image.get("tag")) != labels.get("io.vinova.build.fingerprint"):
            raise InstallError(f"Identidad de build inconsistente para {image.get('tag')}.")
        if labels.get("org.opencontainers.image.revision") != manifest.get("source_commit"):
            raise InstallError(f"Revisión OCI inconsistente para {image.get('tag')}.")
    missing: list[dict[str, object]] = []
    for image in expected_images:
        if local_build_accepted(image, state):
            logging.info("Se conserva la imagen web construida localmente por ACTUALIZAR.bat.")
            continue
        if image_id_of(str(image["tag"])) == image["id"] or retag_by_id(image):
            continue
        missing.append(image)
    if missing:
        parts = image_archive_parts()
        if not parts:
            raise InstallError(
                "Falta vinova-images.tar. Con internet, vuelva a ejecutar el BAT para descargarlo; "
                "sin internet, copie vinova-images.tar dentro de la carpeta portable."
            )
        archive_bytes = sum(part.stat().st_size for part in parts)
        ensure_free_space(docker_data_drive(), archive_bytes * 2 + 2**30, "importar las imágenes en Docker")
        logging.info("Importando %s imágenes desde %s archivo(s)...", len(missing), len(parts))
        process = subprocess.Popen(["docker", "image", "load"], cwd=ROOT, stdin=subprocess.PIPE)
        assert process.stdin is not None
        try:
            for part in parts:
                with part.open("rb") as stream:
                    shutil.copyfileobj(stream, process.stdin, length=8 * 1024 * 1024)
        except OSError as error:
            process.kill()
            raise InstallError(f"Docker interrumpió la importación de imágenes: {error}. Vuelva a ejecutar el BAT.") from error
        finally:
            try:
                process.stdin.close()
            except OSError:
                pass
        if process.wait() != 0:
            raise InstallError(
                "Docker no pudo importar las imágenes. Si el archivo está dañado, bórrelo y vuelva a ejecutar el BAT "
                "para descargarlo de nuevo (opción 7 verifica la integridad)."
            )
        for image in missing:
            if image_id_of(str(image["tag"])) != image["id"]:
                retag_by_id(image)
    for image in expected_images:
        if local_build_accepted(image, state):
            continue
        if image_id_of(str(image["tag"])) != image["id"]:
            raise InstallError(
                f"La imagen {image['tag']} no coincide con el manifiesto aunque se importó el TAR. "
                "El TAR no corresponde a esta versión: descárguelo de nuevo."
            )
        verify_image_labels(image)
    logging.info("Imágenes verificadas: %s.", len(expected_images))


def volume_name(project: str, logical: str) -> str:
    """ES: Resuelve el nombre aislado del volumen. EN: Resolves the isolated volume name."""
    return f"{project}_{logical}"


def volume_exists(volume: str) -> bool:
    """ES: Indica si el volumen ya existe. EN: Whether the volume already exists."""

    return run(["docker", "volume", "inspect", volume], check=False, capture=True).returncode == 0


def volume_shell(volume: str, script: str, *, readonly: bool = True, stdin_text: str | None = None) -> subprocess.CompletedProcess[str]:
    """ES: Ejecuta un sh mínimo sobre un volumen con la imagen web ya cargada (sin red ni descargas).

    EN: Runs a minimal sh over a volume with the already loaded web image (no network, no pulls).
    """

    mount = f"type=volume,source={volume},target=/target" + (",readonly" if readonly else "")
    command = [
        "docker", "run", "--rm", "-i" if stdin_text is not None else "--init", "--pull", "never",
        "--network", "none", "--user", "0:0", "--entrypoint", "sh", "--mount", mount, APP_IMAGE, "-c", script,
    ]
    logging.info("Ejecutando: docker run (volumen %s)", volume)
    return subprocess.run(
        command, cwd=ROOT, check=False, input=stdin_text, text=True, capture_output=True,
        encoding="utf-8", errors="replace",
    )


def volume_has_data(volume: str) -> bool:
    """ES: True si el volumen contiene algún archivo. EN: True when the volume holds any file."""

    return bool(volume_shell(volume, "ls -A /target | head -n 1").stdout.strip())


def copy_tree_to_volume(source: Path, volume: str, owner: str) -> None:
    """ES: Copia archivos al volumen sin sobrescribir los existentes. EN: Copies files without overwriting existing ones."""
    if not source.is_dir() or not any(source.iterdir()):
        return
    run([
        "docker", "run", "--rm", "--pull", "never", "--network", "none", "--user", "0:0", "--entrypoint", "sh",
        "--mount", f"type=volume,source={volume},target=/target",
        "--mount", f"type=bind,source={source.resolve()},target=/source,readonly",
        APP_IMAGE, "-c",
        f"tar -C /source -cf - . | tar -C /target -xf - --skip-old-files --no-same-owner && chown -R {owner} /target",
    ])


def prepare_storage(project: str, state: dict[str, object]) -> None:
    """ES: Crea volúmenes y restaura archivos una sola vez, sin pisar datos de una instalación anterior.

    EN: Creates volumes and restores files once, never overwriting data from a previous install.
    """
    created: dict[str, bool] = {}
    for logical in ("postgres_data", "redis_data", "staticfiles", "media", "private", "app_run"):
        volume = volume_name(project, logical)
        created[logical] = not volume_exists(volume)
        if created[logical]:
            run([
                "docker", "volume", "create",
                "--label", f"com.docker.compose.project={project}",
                "--label", f"com.docker.compose.volume={logical}",
                volume,
            ], capture=True)
        else:
            logging.info("Volumen existente conservado: %s", volume)
    if state.get("storage_restored"):
        return
    # ES: media/private se fusionan sin sobrescribir; redis solo si el volumen está vacío.
    # EN: media/private are merged without overwriting; redis only into an empty volume.
    copy_tree_to_volume(ROOT / "storage" / "media", volume_name(project, "media"), "10001:101")
    copy_tree_to_volume(ROOT / "storage" / "private", volume_name(project, "private"), "10001:10001")
    redis_volume = volume_name(project, "redis_data")
    if created["redis_data"] or not volume_has_data(redis_volume):
        copy_tree_to_volume(ROOT / "storage" / "redis", redis_volume, "999:1000")
    else:
        logging.info("Redis ya tiene datos de una instalación anterior; no se copia encima.")
    state["storage_restored"] = True
    save_state(state)


def read_secrets_vault(project: str) -> dict[str, str]:
    """ES: Recupera secretos guardados por una instalación anterior (otra carpeta) en el volumen privado.

    EN: Recovers secrets saved by a previous install (another folder) in the private volume.
    """

    volume = volume_name(project, "private")
    if not volume_exists(volume) or not image_id_of(APP_IMAGE):
        return {}
    result = volume_shell(volume, f"cat /target/{SECRETS_VAULT} 2>/dev/null || true")
    values: dict[str, str] = {}
    for line in (result.stdout or "").splitlines():
        key, separator, value = line.partition("=")
        if separator and key in PERSISTED_SECRET_KEYS and value:
            values[key] = value
    return values


def write_secrets_vault(project: str, env: dict[str, str]) -> None:
    """ES: Guarda los secretos locales en el volumen privado para futuras reinstalaciones (no se registran).

    EN: Stores local secrets in the private volume for future reinstalls (never logged).
    """

    content = "".join(f"{key}={env[key]}\n" for key in PERSISTED_SECRET_KEYS if env.get(key))
    result = volume_shell(
        volume_name(project, "private"),
        f"cat > /target/{SECRETS_VAULT} && chmod 600 /target/{SECRETS_VAULT} && chown 10001:10001 /target/{SECRETS_VAULT}",
        readonly=False,
        stdin_text=content,
    )
    if result.returncode:
        logging.warning("No se pudieron guardar los secretos locales en el volumen privado (no es crítico).")


def merge_persisted_secrets(project: str, env: dict[str, str]) -> dict[str, str]:
    """ES: En una carpeta nueva reutiliza los secretos de la instalación anterior si el .env no trae valores reales.

    EN: In a new folder reuses the previous install's secrets when .env has no real values.
    Así la base existente, las sesiones y los TOTP cifrados con SECRET_KEY siguen funcionando.
    This keeps the existing database, sessions and SECRET_KEY-encrypted TOTP working.
    """

    if RUNTIME_ENV_FILE.is_file():
        return env
    vault = read_secrets_vault(project)
    reused = [key for key, value in vault.items() if env.get(key, "").strip() in {"", GENERATE_SENTINEL}]
    for key in reused:
        env[key] = vault[key]
    if reused:
        logging.info("Se reutilizaron %s secreto(s) de la instalación anterior de %s.", len(reused), project)
    return env


def wait_service(project: str, service: str, *, timeout: int = 180, allow_exited: bool = False) -> None:
    """ES: Espera salud real o finalización correcta. EN: Waits for real health or successful completion."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        container = compose(project, "ps", "--all", "-q", service, capture=True).stdout.strip()
        if container:
            status = run([
                "docker", "inspect", "--format",
                "{{.State.Status}}|{{.State.ExitCode}}|{{if .State.Health}}{{.State.Health.Status}}{{else}}none{{end}}",
                container,
            ], capture=True).stdout.strip()
            lifecycle, exit_code, health = status.split("|", 2)
            if health == "healthy" or (allow_exited and lifecycle == "exited" and exit_code == "0"):
                return
            if (lifecycle == "exited" and exit_code != "0") or health == "unhealthy" and service in {"db", "redis"}:
                raise InstallError(explain_service_failure(project, service, exit_code))
        time.sleep(2)
    raise InstallError(explain_service_failure(project, service, None))


def explain_service_failure(project: str, service: str, exit_code: str | None) -> str:
    """ES: Copia el log del servicio al registro y traduce causas conocidas a un mensaje comprensible.

    EN: Copies the service log into the install log and translates known causes into a clear message.
    """

    logs = compose(project, "logs", "--no-color", "--tail", "150", service, check=False, capture=True)
    text = f"{logs.stdout or ''}\n{logs.stderr or ''}"
    logging.error("Últimas líneas de %s:\n%s", service, text.strip()[-6000:])
    lowered = text.lower()
    head = f"{service} terminó con código {exit_code}." if exit_code else f"Tiempo agotado esperando {service}."
    if "migración detenida" in lowered:
        cause = (
            "La base tiene cantidades de stock físico negativas o fraccionarias (conteos reales o reservas). "
            "No se modificó ningún dato. Corrija esas cantidades en la PC de origen y genere un respaldo nuevo; "
            "el detalle de cada registro está arriba en este registro."
        )
    elif "already exists" in lowered or "ya existe" in lowered:
        cause = (
            "La base contiene tablas de una instalación anterior que no figuran en su historial de migraciones y "
            "cuyo esquema no está completo, así que no se pudieron conciliar solas. No se borró ni cambió nada. "
            "Envíe este registro (carpeta logs) para revisarlo; la tabla en conflicto aparece en las líneas de arriba."
        )
    elif "password authentication failed" in lowered or "autentificación password falló" in lowered:
        cause = "La contraseña de PostgreSQL del volumen existente no coincide con .env.runtime. Ejecute de nuevo el BAT."
    elif "no space left" in lowered:
        cause = "Docker se quedó sin espacio en disco (unidad C:). Libere espacio y vuelva a ejecutar el BAT; no se perdió nada."
    elif "connection refused" in lowered or "could not connect" in lowered:
        cause = "Un servicio interno (PostgreSQL o Redis) no estaba listo. Vuelva a ejecutar el BAT: la instalación se reanuda."
    else:
        cause = "Revise las últimas líneas copiadas arriba en el registro de logs\\."
    return f"{head} {cause}"


def database_scalar(project: str, env: dict[str, str], database: str, sql: str) -> str:
    """ES: Ejecuta una consulta escalar en el PostgreSQL portable.

    EN: Execute a scalar query in portable PostgreSQL.
    """

    return compose(
        project,
        "exec",
        "-T",
        "db",
        "psql",
        "-U",
        env["POSTGRES_USER"],
        "-d",
        database,
        "-v",
        "ON_ERROR_STOP=1",
        "-Atc",
        sql,
        capture=True,
    ).stdout.strip()


def sync_database_password(project: str, env: dict[str, str]) -> None:
    """ES: Alinea la contraseña del rol con .env.runtime (volumen de una instalación anterior con otra clave).

    EN: Aligns the role password with .env.runtime (volume from a previous install with another password).
    """

    user = env["POSTGRES_USER"].replace('"', '""')
    password = env["POSTGRES_PASSWORD"].replace("'", "''")
    database_scalar(project, env, "postgres", f"ALTER ROLE \"{user}\" WITH PASSWORD '{password}'")


def database_snapshot(project: str, env: dict[str, str]) -> tuple[int, int]:
    """ES: Clasifica esquema y datos antes de restaurar; ignora las cuentas sintéticas QA que crea app_init.

    EN: Classify schema and data before restoring; ignores the synthetic QA accounts app_init creates.
    """

    database = env["POSTGRES_DB"]
    tables = int(
        database_scalar(project, env, database, "select count(*) from pg_tables where schemaname='public'") or "0"
    )
    substantive = 0
    if database_scalar(project, env, database, "select to_regclass('public.accounts_user') is not null") == "t":
        substantive += int(
            database_scalar(project, env, database, "SELECT count(*) FROM \"accounts_user\" WHERE username NOT LIKE 'qa-%'")
            or "0"
        )
    for table in SUBSTANTIVE_TABLES:
        exists = database_scalar(project, env, database, f"select to_regclass('public.{table}') is not null")
        if exists == "t":
            substantive += int(database_scalar(project, env, database, f'SELECT count(*) FROM "{table}"') or "0")
    return tables, substantive


def archive_initialized_database(project: str, env: dict[str, str]) -> str:
    """ES: Conserva una inicialización parcial antes de recuperar el dump.

    EN: Preserve a partial initialization before recovering the dump.
    """

    database = env["POSTGRES_DB"]
    user = env["POSTGRES_USER"]
    archive = re.sub(r"[^a-zA-Z0-9_]", "_", f"{database}_pre_restore_{time.strftime('%Y%m%d%H%M%S')}")[:63]
    quoted_database = database.replace('"', '""')
    quoted_archive = archive.replace('"', '""')
    quoted_user = user.replace('"', '""')
    literal_database = database.replace("'", "''")
    compose(project, "stop", "app_init", "web", "celery_worker", "celery_beat", "nginx", check=False)
    database_scalar(
        project, env, "postgres",
        f"SELECT count(pg_terminate_backend(pid)) FROM pg_stat_activity WHERE datname='{literal_database}' AND pid<>pg_backend_pid()",
    )
    database_scalar(project, env, "postgres", f'ALTER DATABASE "{quoted_database}" RENAME TO "{quoted_archive}"')
    database_scalar(project, env, "postgres", f'CREATE DATABASE "{quoted_database}" OWNER "{quoted_user}" TEMPLATE template0')
    logging.warning("Base parcial conservada como %s; no se eliminó ningún dato.", archive)
    return archive


def find_dump() -> Path | None:
    """ES: Respaldo a restaurar: database/vinova.dump o backups/vinova.dump. EN: Backup to restore from either folder."""

    for relative in DUMP_CANDIDATES:
        candidate = ROOT / relative
        if candidate.is_file():
            return candidate
    return None


def restore_database(project: str, state: dict[str, object], env: dict[str, str]) -> None:
    """ES: Restaura de forma transaccional y preserva cualquier dato existente.

    EN: Restore transactionally while preserving any existing data.
    """

    dump = find_dump()
    if dump is None:
        logging.info("No se incluyó un respaldo operativo; Django inicializará una base nueva.")
        state.update({"database_restored": False, "database_restore_action": "initialized_fresh"})
        save_state(state)
        return
    logging.info("Respaldo encontrado: %s", dump.relative_to(ROOT).as_posix())
    user = env["POSTGRES_USER"]
    database = env["POSTGRES_DB"]
    tables, substantive = database_snapshot(project, env)
    if tables > 0 and substantive > 0:
        logging.warning(
            "La base contiene %s registros operativos clave; se conserva sin restaurar ni sobrescribir.", substantive
        )
        state.update({"database_restored": True, "database_restore_action": "preserved_existing"})
        save_state(state)
        return
    # ES: Solo esquema o cuentas QA (instalación anterior sin respaldo o interrumpida): se archiva y se restaura.
    # EN: Schema or QA accounts only (previous install without backup, or interrupted): archive and restore.
    archived = archive_initialized_database(project, env) if tables > 0 else None
    if tables == 0:
        compose(project, "stop", "app_init", "web", "celery_worker", "celery_beat", "nginx", check=False)
    role_exists = database_scalar(project, env, "postgres", "select 1 from pg_roles where rolname=current_user")
    if role_exists != "1":
        raise InstallError("PostgreSQL no creó el rol de aplicación esperado.")
    logging.info("Restaurando la base de datos en una sola transacción (puede tardar unos minutos)...")
    try:
        with dump.open("rb") as stream:
            run([
                "docker", "compose", "--ansi", "never", "--project-name", project,
                "--env-file", str(RUNTIME_ENV_FILE), "-f", str(COMPOSE_FILE),
                "exec", "-T", "db", "pg_restore", "-U", user, "-d", database,
                "--no-owner", "--no-acl", "--exit-on-error", "--single-transaction",
            ], stdin=stream, capture=True)
    except InstallError as error:
        logging.error("pg_restore: %s", error)
        raise InstallError(
            "La restauración falló y PostgreSQL la revirtió completa (no quedaron tablas a medias). "
            "Compruebe que el respaldo esté completo (formato pg_dump -Fc) y vuelva a ejecutar el BAT."
        ) from error
    restored_tables, _ = database_snapshot(project, env)
    if restored_tables == 0:
        raise InstallError("El respaldo no produjo un esquema verificable.")
    logging.info("Base restaurada: %s tablas.", restored_tables)
    state.update(
        {
            "database_restored": True,
            "database_restore_action": "restored",
            "database_dump": dump.relative_to(ROOT).as_posix(),
            "database_dump_sha256": sha256(dump),
            "archived_database": archived,
        }
    )
    save_state(state)


def configure_ports(
    state: dict[str, object],
    env: dict[str, str],
    *,
    project: str = DEFAULT_PROJECT,
    http_port: int | None = None,
    mailpit_port: int | None = None,
) -> dict[str, str]:
    """ES: Puerto HTTP fijo (8088); Mailpit puede moverse. La ocupación de 8088 la valida antes ensure_http_port().

    EN: Fixed HTTP port (8088); Mailpit may move. 8088 occupancy is validated beforehand by ensure_http_port().
    """
    env = ensure_local_secrets(env)
    http = int(http_port or DEFAULT_HTTP_PORT)
    mail = int(mailpit_port or state.get("mailpit_port") or env.get("VINOVA_MAILPIT_PORT") or DEFAULT_MAILPIT_PORT)
    if not state.get("installed") and not mailpit_port:
        owner = port_owner(mail) if mail != http else {"kind": "self"}
        ours = bool(
            owner and owner.get("kind") == "container" and owner.get("project") == project
            and same_folder(owner.get("working_dir", ""), ROOT)
        )
        if owner and not ours:
            mail = choose_port(DEFAULT_MAILPIT_PORT, (http,))
            logging.info("Mailpit usará el puerto libre %s.", mail)
    if env.get("VINOVA_ENVIRONMENT") != "portable":
        raise InstallError("El entorno sellado Portable no es válido.")
    if env.get("DJANGO_SETTINGS_MODULE") != "config.settings.portable":
        raise InstallError("El módulo de configuración sellado Portable no es válido.")
    if env.get("VINOVA_QA_PROFILE_LOGIN_ENABLED") != "True" or not env.get("VINOVA_QA_PROFILE_ACCOUNTS"):
        raise InstallError("El entorno sellado debe conservar el acceso rápido QA local autorizado.")
    env["VINOVA_HTTP_PORT"] = str(http)
    env["VINOVA_MAILPIT_PORT"] = str(mail)
    allowed_hosts = ["localhost", "127.0.0.1", "[::1]"]
    trusted_origins = [f"http://localhost:{http}", f"http://127.0.0.1:{http}"]
    if env.get("VINOVA_EMAIL_TRANSPORT", "mailpit").strip().lower() == "brevo":
        if not env.get("BREVO_SMTP_KEY", "").strip():
            raise InstallError("El paquete Brevo no contiene la clave SMTP privada requerida.")
        public_host, public_origin = public_https_origin(env.get("VINOVA_PUBLIC_BASE_URL", ""))
        allowed_hosts.append(public_host)
        trusted_origins.append(public_origin)
    env["ALLOWED_HOSTS"] = ",".join(allowed_hosts)
    env["CSRF_TRUSTED_ORIGINS"] = ",".join(trusted_origins)
    if not env.get("VINOVA_STARTUP_TOKEN"):
        env["VINOVA_STARTUP_TOKEN"] = secrets.token_urlsafe(24)
    state.update({"http_port": http, "mailpit_port": mail})
    save_runtime_env(env)
    save_state(state)
    return env


def set_runtime_identity(env: dict[str, str], manifest: dict[str, object], state: dict[str, object]) -> None:
    """ES: Publica en el contenedor la revisión y huella instaladas para verificarlas por HTTP.

    EN: Exposes the installed revision and fingerprint to the container so HTTP can verify them.
    """

    local = state.get("local_build") if local_build_accepted({"tag": APP_IMAGE}, state) else None
    if isinstance(local, dict):
        env["VINOVA_SOURCE_REVISION"] = str(local.get("revision") or "local")
        env["VINOVA_SOURCE_FINGERPRINT"] = str(local.get("fingerprint") or "local")
        if local.get("static_version"):
            env["VINOVA_STATIC_ASSET_VERSION"] = str(local["static_version"])
    else:
        env["VINOVA_SOURCE_REVISION"] = str(manifest.get("source_commit") or "unknown")
        env["VINOVA_SOURCE_FINGERPRINT"] = str((manifest.get("image_fingerprints") or {}).get(APP_IMAGE) or "unknown")
    save_runtime_env(env)


def http_json(url: str, *, headers: dict[str, str] | None = None, timeout: int = 5) -> tuple[int, dict[str, object]]:
    """ES: GET JSON tolerante a errores HTTP. EN: Error-tolerant JSON GET."""

    request = Request(url, headers={"User-Agent": "VINOVA-Portable/2.0", **(headers or {})})
    try:
        with LOCAL_OPENER.open(request, timeout=timeout) as response:
            status, body = response.status, response.read()
    except HTTPError as error:
        status, body = error.code, error.read()
    try:
        payload = json.loads(body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        payload = {}
    return status, payload if isinstance(payload, dict) else {}


def wait_http(port: int, timeout: int = 180, *, env: dict[str, str] | None = None) -> None:
    """ES: Confirma por Nginx que responde ESTA instalación (token y revisión) y que /health/ready/ da 200.

    EN: Confirms through Nginx that THIS install answers (token and revision) and /health/ready/ returns 200.
    """
    base = f"http://127.0.0.1:{port}"
    deadline = time.monotonic() + timeout
    last = "sin respuesta"
    token = (env or {}).get("VINOVA_STARTUP_TOKEN", "")
    while time.monotonic() < deadline:
        try:
            status, payload = http_json(f"{base}/health/live/", headers={"X-Vinova-Startup-Token": token} if token else None)
            if status == 200 and token and payload.get("startup_token") != token:
                raise InstallError(
                    f"En {base} responde otra instancia de VINOVA, no esta instalación. Revise quién ocupa el puerto {port}."
                )
            if status == 200:
                ready_status, ready = http_json(f"{base}/health/ready/", timeout=15)
                if ready_status == 200:
                    if token:
                        logging.info(
                            "Servido: revisión %s · huella %s.",
                            str(payload.get("revision", "?"))[:12], str(payload.get("fingerprint", "?"))[:12],
                        )
                    logging.info("/health/ready/ → HTTP 200.")
                    return
                last = f"/health/ready/ → HTTP {ready_status} {ready.get('status', '')}"
            else:
                last = f"/health/live/ → HTTP {status}"
        except (URLError, OSError) as error:
            last = str(error)
        time.sleep(3)
    raise InstallError(f"VINOVA no quedó listo en {base}: {last}")


def start_stack(project: str, env: dict[str, str]) -> None:
    """ES: Arranca la pila por etapas con salud verificada. EN: Starts the stack in stages with verified health."""

    compose(project, "up", "-d", "--no-build", "--pull", "never", "web", "celery_worker", "celery_beat", "nginx")
    for service in ("web", "celery_worker", "celery_beat", "nginx"):
        wait_service(project, service, timeout=300)
    try:
        wait_http(int(env["VINOVA_HTTP_PORT"]), timeout=90, env=env)
    except InstallError as error:
        # ES: Tras reiniciar/suspender, Docker Desktop puede dejar el reenvío 127.0.0.1:8088 apuntando a la IP vieja
        # (respuesta vacía aunque nginx esté sano). Recrear nginx y mailpit registra el reenvío correcto.
        # EN: After restart/sleep Docker Desktop may keep a stale 127.0.0.1:8088 forward (empty reply although nginx
        # is healthy). Recreating nginx and mailpit registers the correct forward.
        logging.warning(
            "%s no responde desde Windows (%s); se recrean nginx y mailpit para renovar el reenvío.",
            env["VINOVA_HTTP_PORT"], error,
        )
        recreate_edge(project)
        wait_http(int(env["VINOVA_HTTP_PORT"]), env=env)


def recreate_edge(project: str) -> None:
    """ES: Recrea los servicios publicados (nginx, mailpit) sin tocar datos. EN: Recreates published services."""

    compose(project, "up", "-d", "--no-build", "--pull", "never", "--force-recreate", "--no-deps", "mailpit", "nginx")
    wait_service(project, "mailpit", timeout=120)
    wait_service(project, "nginx", timeout=180)


def run_app_init(project: str) -> None:
    """ES: Ejecuta migraciones y preparación; el contenedor de un solo uso se recrea siempre.

    EN: Runs migrations and setup; the one-shot container is always recreated.
    """

    logging.info("Aplicando migraciones y preparando la aplicación (app_init)...")
    # ES: «up -d» puede quedarse colgado esperando el evento de arranque si app_init termina muy rápido
    #     (carrera de Compose); se crea sin arrancar y se arranca con «docker start», que no depende de ese evento.
    # EN: "up -d" can hang waiting for the start event when app_init exits very quickly (Compose race);
    #     create it without starting and start it with "docker start", which does not depend on that event.
    compose(project, "up", "--no-start", "--no-build", "--pull", "never", "--force-recreate", "--no-deps", "app_init", timeout=300)
    container = compose(project, "ps", "--all", "-q", "app_init", capture=True).stdout.strip()
    if not container:
        raise InstallError("No se pudo crear el contenedor app_init. Revise el registro en portable\\logs.")
    run(["docker", "start", container], timeout=120)
    wait_service(project, "app_init", timeout=600, allow_exited=True)


def finish(project: str, state: dict[str, object], env: dict[str, str], manifest: dict[str, object], *, open_browser: bool, key: str) -> None:
    """ES: Guarda estado y secretos y muestra cómo entrar. EN: Saves state and secrets and shows how to log in."""

    write_secrets_vault(project, env)
    state.update({"installed": True, "source_commit": manifest["source_commit"], key: time.strftime("%Y-%m-%dT%H:%M:%S%z")})
    save_state(state)
    url = f"http://127.0.0.1:{env['VINOVA_HTTP_PORT']}/"
    logging.info("VINOVA operativo: %s", url)
    logging.info("Entre con sus usuarios habituales o con los perfiles QA de acceso rápido de la pantalla de inicio.")
    if open_browser:
        webbrowser.open(url)


def bring_up_dependencies(project: str, env: dict[str, str]) -> None:
    """ES: Levanta PostgreSQL, Redis y Mailpit y alinea la contraseña de la base. EN: Starts db, redis, mailpit."""

    compose(project, "up", "-d", "--no-build", "--pull", "never", "db", "redis", "mailpit")
    wait_service(project, "db")
    wait_service(project, "redis")
    wait_service(project, "mailpit")
    sync_database_password(project, env)


def install(
    project: str,
    *,
    full: bool = False,
    open_browser: bool = True,
    http_port: int | None = None,
    mailpit_port: int | None = None,
) -> None:
    """ES: Ejecuta instalación idempotente, offline y verificable. EN: Runs an idempotent, offline, verifiable install."""
    if full:
        ready, _ = docker_ready()
        if not ready:
            enable_windows_requirements()
    ensure_docker_running()
    ensure_http_port(project, http_port or DEFAULT_HTTP_PORT)
    manifest = verify_integrity()
    state = load_state()
    ensure_free_space(ROOT, int(manifest.get("minimum_free_bytes", 0)), "instalar VINOVA")
    load_images(manifest, state)
    env = merge_persisted_secrets(project, load_env())
    env = configure_ports(state, env, project=project, http_port=http_port, mailpit_port=mailpit_port)
    set_runtime_identity(env, manifest, state)
    prepare_storage(project, state)
    bring_up_dependencies(project, env)
    restore_database(project, state, env)
    run_app_init(project)
    start_stack(project, env)
    finish(project, state, env, manifest, open_browser=open_browser, key="completed_at")


def start(project: str, *, open_browser: bool = True, http_port: int | None = None) -> None:
    """ES: Inicia una instalación existente sin restaurarla. EN: Starts an existing install without restoring it."""
    state = load_state()
    if not state.get("installed"):
        raise InstallError("VINOVA todavía no está instalado. Use la opción 1.")
    ensure_docker_running()
    manifest = verify_integrity()
    load_images(manifest, state)
    if state.get("source_commit") not in {None, manifest["source_commit"]}:
        raise InstallError("La instalación requiere aplicar la actualización antes de iniciar (opción 2).")
    http = int(http_port or state.get("http_port") or DEFAULT_HTTP_PORT)
    ensure_http_port(project, http)
    env = configure_ports(state, load_env(), project=project, http_port=http)
    set_runtime_identity(env, manifest, state)
    compose(project, "up", "-d", "--no-build", "--pull", "never", "db", "redis", "mailpit")
    start_stack(project, env)
    url = f"http://127.0.0.1:{env['VINOVA_HTTP_PORT']}/"
    logging.info("VINOVA operativo: %s", url)
    if open_browser:
        webbrowser.open(url)


def update(project: str, *, open_browser: bool = True, http_port: int | None = None, mailpit_port: int | None = None) -> None:
    """Apply code/images and migrations while preserving every existing volume."""

    state = load_state()
    if not state.get("installed"):
        install(project, open_browser=open_browser, http_port=http_port, mailpit_port=mailpit_port)
        return
    ensure_docker_running()
    manifest = verify_integrity()
    load_images(manifest, state)
    http = int(http_port or state.get("http_port") or DEFAULT_HTTP_PORT)
    ensure_http_port(project, http)
    env = configure_ports(state, load_env(), project=project, http_port=http, mailpit_port=mailpit_port)
    set_runtime_identity(env, manifest, state)
    prepare_storage(project, state)
    bring_up_dependencies(project, env)
    run_app_init(project)
    start_stack(project, env)
    finish(project, state, env, manifest, open_browser=open_browser, key="updated_at")
    logging.info("Actualizado sin restaurar ni reemplazar volúmenes.")


def stop(project: str) -> None:
    """ES: Detiene solo el proyecto portable. EN: Stops only the portable project."""
    compose(project, "stop")


def status(project: str) -> None:
    """ES: Muestra el estado real de todos los servicios. EN: Shows actual status of every service."""
    compose(project, "ps", "--all")


def show_logs(project: str) -> None:
    """ES: Copia al registro las últimas líneas de cada servicio. EN: Copies each service's last lines to the log."""
    result = compose(project, "logs", "--no-color", "--tail", "200", check=False, capture=True)
    logging.info("Registros de servicios:\n%s", (result.stdout or result.stderr or "").strip()[-60000:])


def repair(project: str, *, open_browser: bool = False) -> None:
    """ES: Repara recursos faltantes sin borrar datos. EN: Repairs missing resources without deleting data."""
    state = load_state()
    if not state.get("installed"):
        install(project, open_browser=open_browser)
        return
    update(project, open_browser=open_browser)


def parse_args() -> tuple[argparse.Namespace, list[str]]:
    """ES: Define modo interactivo y automatizado. EN: Defines interactive and automated modes."""
    parser = argparse.ArgumentParser(description="VINOVA Portable")
    parser.add_argument(
        "command",
        nargs="?",
        choices=("install", "update", "start", "stop", "restart", "diagnose", "verify", "repair", "status", "logs", "compose"),
    )
    parser.add_argument("--full", action="store_true", help="preparar requisitos de Windows cuando falten")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--project-name", default=DEFAULT_PROJECT)
    parser.add_argument("--http-port", type=int, default=None, help="solo para pruebas aisladas; por defecto 8088")
    parser.add_argument("--mailpit-port", type=int, default=None)
    args, extra = parser.parse_known_args()
    if extra and args.command != "compose":
        parser.error(f"argumentos no reconocidos: {' '.join(extra)}")
    return args, extra


def execute(command: str, args: argparse.Namespace, extra: list[str] | None = None) -> None:
    """ES: Despacha una operación explícita. EN: Dispatches an explicit operation."""
    ports = {"http_port": args.http_port, "mailpit_port": args.mailpit_port}
    if command == "install":
        install(args.project_name, full=args.full, open_browser=not args.no_browser, **ports)
    elif command == "update":
        update(args.project_name, open_browser=not args.no_browser, **ports)
    elif command == "start":
        start(args.project_name, open_browser=not args.no_browser, http_port=args.http_port)
    elif command == "stop":
        stop(args.project_name)
    elif command == "restart":
        stop(args.project_name)
        start(args.project_name, open_browser=not args.no_browser, http_port=args.http_port)
    elif command == "diagnose":
        if not diagnose(args.project_name):
            raise InstallError("El diagnóstico encontró requisitos pendientes.")
    elif command == "verify":
        verify_integrity()
    elif command == "repair":
        repair(args.project_name, open_browser=not args.no_browser)
    elif command == "status":
        status(args.project_name)
    elif command == "logs":
        show_logs(args.project_name)
    elif command == "compose":
        if not extra:
            raise InstallError("Indique el comando de Compose, por ejemplo: INSTALAR-VINOVA.bat compose ps")
        if RUNTIME_ENV_FILE.is_file():
            compose(args.project_name, *extra, check=False)
        else:
            run(["docker", "compose", "--project-name", args.project_name, "-f", str(COMPOSE_FILE), *extra], check=False)


def interactive(args: argparse.Namespace) -> None:
    """ES: Presenta un menú simple para el laboratorio. EN: Presents a simple lab menu."""
    options = {
        "1": "install", "2": "update", "3": "start", "4": "stop", "5": "restart",
        "6": "diagnose", "7": "verify", "8": "repair", "9": "status", "10": "logs",
    }
    while True:
        print("\nVINOVA PORTABLE\n")
        print("1. Instalar VINOVA")
        print("2. Actualizar sin reemplazar datos")
        print("3. Iniciar plataforma")
        print("4. Detener plataforma")
        print("5. Reiniciar plataforma")
        print("6. Diagnosticar problemas")
        print("7. Verificar integridad")
        print("8. Reparar instalación")
        print("9. Consultar estado de servicios")
        print("10. Guardar registros de servicios en logs\\")
        print("0. Salir")
        choice = input("\nSeleccione una opción: ").strip()
        if choice == "0":
            return
        if choice not in options:
            print("Opción no válida.")
            continue
        try:
            if choice == "1":
                mode = input("Modo [1] rápido (Enter) / [2] completo (administrador): ").strip()
                args.full = mode == "2"
            execute(options[choice], args)
        except (InstallError, OSError, subprocess.SubprocessError, json.JSONDecodeError) as error:
            logging.error("%s", error)
            print("La operación no se completó. Revise el mensaje anterior y el registro en la carpeta logs.")


def main() -> int:
    """ES: Punto de entrada con salida fiable para automatización. EN: Reliable automation entry point."""
    args, extra = parse_args()
    log_path = setup_logging()
    logging.info("Registro: %s", log_path)
    try:
        mode = installation_mode()
        # ES: Doble clic sin instalación previa: instala directamente, sin menú. EN: Double-click on a fresh PC installs directly.
        command = args.command or ("install" if not load_state().get("installed") else None)
        hydrated = False
        refreshed = False
        if command in {"install", "update", "start", "restart", "repair"}:
            refreshed = refresh_release_descriptor()
        if command in {"install", "update", "start", "restart", "repair"} and RELEASE_ASSETS_FILE.is_file():
            hydrated = hydrate_repository_release(refreshed=refreshed)
            mode = installation_mode()
        if hydrated and mode == "portable":
            if command == "start":
                command = "update"
            elif command == "restart":
                stop(args.project_name)
                command = "update"
            execute(command, args, extra)
            return 0
        if mode == "repository":
            delegate_repository(command or "install", open_browser=not args.no_browser)
            return 0
        if mode == "incomplete":
            raise InstallError(
                "La carpeta no es un paquete portable completo ni un repositorio VINOVA válido: falta manifest.json. "
                "Descargue de nuevo el ZIP completo o copie la carpeta entera."
            )
        if command:
            execute(command, args, extra)
        else:
            interactive(args)
        return 0
    except KeyboardInterrupt:
        logging.error("Operación interrumpida. Vuelva a ejecutar el BAT: la instalación continúa donde quedó sin borrar datos.")
        return 130
    except (InstallError, OSError, subprocess.SubprocessError, json.JSONDecodeError) as error:
        logging.error("%s", error)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
