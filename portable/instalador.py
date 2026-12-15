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
from urllib.error import URLError
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = ROOT.parent
COMPOSE_FILE = ROOT / "docker-compose.yml"
ENV_FILE = ROOT / ".env"
RUNTIME_ENV_FILE = ROOT / ".env.runtime"
MANIFEST_FILE = ROOT / "manifest.json"
RELEASE_ASSETS_FILE = ROOT / "release-assets.json"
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
SUBSTANTIVE_TABLES = (
    "accounts_user",
    "customers_customer",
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
    result = subprocess.run(
        command,
        cwd=ROOT,
        check=False,
        stdin=stdin,
        text=stdin is None,
        capture_output=capture,
        timeout=timeout,
        encoding="utf-8" if capture else None,
        errors="replace" if capture else None,
    )
    if check and result.returncode:
        detail = (result.stderr or result.stdout or "sin detalle").strip() if capture else "consulte el registro"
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


def download_release_asset(asset: dict[str, object]) -> Path:
    """ES: Descarga un asset oficial y valida tamaÃ±o y SHA-256 antes de publicarlo localmente."""

    name = str(asset.get("name") or "")
    url = str(asset.get("url") or "")
    expected_hash = str(asset.get("sha256") or "").lower()
    expected_size = int(asset.get("bytes") or 0)
    if not name or Path(name).name != name:
        raise InstallError("El descriptor de Release contiene un nombre de asset invÃ¡lido.")
    if not url.startswith("https://github.com/Tokyogh/vnv-cncs-/releases/download/"):
        raise InstallError(f"URL de Release no autorizada para {name}.")
    if not re.fullmatch(r"[0-9a-f]{64}", expected_hash) or expected_size <= 0:
        raise InstallError(f"Identidad incompleta para el asset {name}.")

    target = ROOT / name
    if target.is_file() and target.stat().st_size == expected_size and sha256(target) == expected_hash:
        logging.info("Asset Release vigente: %s", name)
        return target

    partial = target.with_suffix(target.suffix + ".part")
    partial.unlink(missing_ok=True)
    logging.info("Descargando asset Release: %s (%.2f MiB)", name, expected_size / 2**20)
    request = Request(url, headers={"User-Agent": "VINOVA-Portable/2.0", "Accept": "application/octet-stream"})
    digest = hashlib.sha256()
    received = 0
    next_progress = 64 * 2**20
    try:
        with urlopen(request, timeout=120) as response, partial.open("wb") as output:
            while block := response.read(8 * 2**20):
                output.write(block)
                digest.update(block)
                received += len(block)
                if received >= next_progress:
                    logging.info("Descarga %s: %.0f%%", name, min(100, received * 100 / expected_size))
                    next_progress += 64 * 2**20
        if received != expected_size or digest.hexdigest() != expected_hash:
            raise InstallError(f"SHA-256 o tamaÃ±o invÃ¡lido para {name}.")
        partial.replace(target)
    except Exception:
        partial.unlink(missing_ok=True)
        raise
    logging.info("Asset Release verificado: %s", name)
    return target


def extract_release_data(archive: Path) -> None:
    """ES: Extrae configuraciÃ³n y datos sin sobrescribir archivos distintos ya existentes."""

    replaceable_delivery_files = {
        "INSTALAR-VINOVA.bat", "README.md", "docker-compose.yml", "instalador.py",
        "release-assets.json", "manifest.json", "SHA256SUMS.txt",
    }
    allowed_files = {".env", ".vinova-portable-state.json", *replaceable_delivery_files}
    with zipfile.ZipFile(archive) as bundle:
        members = bundle.infolist()
        for member in members:
            normalized = member.filename.replace("\\", "/").rstrip("/")
            parts = tuple(part for part in normalized.split("/") if part)
            if not parts or normalized.startswith("/") or ".." in parts:
                raise InstallError(f"Ruta insegura dentro del asset: {member.filename}")
            relative = "/".join(parts)
            allowed = (
                relative in allowed_files
                or relative in {"database", "storage"}
                or relative.startswith("database/")
                or relative.startswith("storage/")
                or relative == "source"
                or relative.startswith("source/")
            )
            mode = (member.external_attr >> 16) & 0o170000
            if not allowed or mode == stat.S_IFLNK:
                raise InstallError(f"Contenido no autorizado dentro del asset: {member.filename}")

        # El manifiesto se publica al final: su presencia indica una hidrataciÃ³n completa.
        members.sort(key=lambda item: item.filename.rstrip("/") == "manifest.json")
        for member in members:
            normalized = member.filename.replace("\\", "/").rstrip("/")
            parts = tuple(part for part in normalized.split("/") if part)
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
                if relative == ".vinova-portable-state.json" or relative.startswith(("database/", "storage/")):
                    candidate.unlink()
                    logging.info("Se conserva el recurso local existente: %s", relative)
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


def hydrate_repository_release() -> bool:
    """ES: Convierte el ZIP de GitHub en el portable completo usando assets de Release verificados."""

    if not RELEASE_ASSETS_FILE.is_file():
        raise InstallError("Falta portable/release-assets.json para recuperar los recursos completos.")
    descriptor = _validated_release_descriptor(json.loads(RELEASE_ASSETS_FILE.read_text(encoding="utf-8")))
    assets = descriptor["assets"]
    data_asset: dict[str, object] | None = None
    for raw_asset in assets:
        if not isinstance(raw_asset, dict):
            raise InstallError("Descriptor de asset inválido.")
        if raw_asset.get("kind") == "data_zip":
            data_asset = raw_asset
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
    data_archive = download_release_asset(data_asset)
    extract_release_data(data_archive)
    data_archive.unlink(missing_ok=True)
    verify_integrity()
    logging.info("Recursos completos recuperados desde GitHub Releases.")
    return True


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
    if compare_descriptor and RELEASE_ASSETS_FILE.is_file():
        descriptor = _validated_release_descriptor(json.loads(RELEASE_ASSETS_FILE.read_text(encoding="utf-8")))
        if descriptor.get("source_commit") != source_commit:
            raise InstallError("El descriptor, el manifiesto y las imágenes no pertenecen a la misma revisión.")
    failures: list[str] = []
    for relative, expected in manifest.get("files", {}).items():
        path = ROOT / relative
        if not path.is_file():
            failures.append(f"faltante: {relative}")
        elif sha256(path) != expected:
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
    """ES: Comprueba si un puerto local está libre. EN: Checks whether a local port is free."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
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


def compose(project: str, *arguments: str, check: bool = True, capture: bool = False) -> subprocess.CompletedProcess[str]:
    """ES: Ejecuta Compose con proyecto y archivos aislados. EN: Runs Compose with isolated project and files."""
    command = [
        "docker", "compose", "--ansi", "never", "--project-name", project,
        "--env-file", str(RUNTIME_ENV_FILE), "-f", str(COMPOSE_FILE), *arguments,
    ]
    return run(command, check=check, capture=capture)


def docker_ready() -> tuple[bool, str]:
    """ES: Comprueba CLI, Compose y motor Linux. EN: Checks CLI, Compose, and Linux engine."""
    if not executable("docker"):
        return False, "Docker no está instalado o no está en PATH."
    version = run(["docker", "version", "--format", "{{.Server.Os}}/{{.Server.Arch}}"], check=False, capture=True)
    if version.returncode:
        return False, "Docker Desktop está instalado, pero el motor no responde."
    if not version.stdout.strip().startswith("linux/"):
        return False, "Docker no está en modo de contenedores Linux."
    compose_version = run(["docker", "compose", "version", "--short"], check=False, capture=True)
    if compose_version.returncode:
        return False, "El complemento Docker Compose no está disponible."
    return True, f"Docker {version.stdout.strip()} · Compose {compose_version.stdout.strip()}"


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
    """ES: Habilita componentes oficiales cuando hay privilegios. EN: Enables official components when elevated."""
    if os.name != "nt" or not is_admin():
        logging.error("La instalación completa de WSL requiere ejecutar el BAT como administrador.")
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
    if docker_ok:
        compose(project, "ps", check=False)
    return wsl_ok and docker_ok and not missing


def image_archive_parts() -> list[Path]:
    """ES: Localiza el TAR o sus partes FAT32. EN: Locates the TAR or its FAT32 parts."""
    archive = ROOT / "vinova-images.tar"
    if archive.is_file():
        return [archive]
    return sorted(ROOT.glob("vinova-images.tar.part*"))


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


def load_images(manifest: dict[str, object]) -> None:
    """ES: Importa imágenes mediante streaming y confirma IDs. EN: Streams images in and confirms IDs."""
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
    missing: list[dict[str, str]] = []
    for image in expected_images:
        probe = run(["docker", "image", "inspect", image["tag"], "--format", "{{.Id}}"], check=False, capture=True)
        if probe.returncode or probe.stdout.strip() != image["id"]:
            missing.append(image)
    if missing:
        parts = image_archive_parts()
        if not parts:
            raise InstallError("Falta vinova-images.tar o sus partes.")
        logging.info("Importando %s imágenes desde %s archivo(s).", len(expected_images), len(parts))
        process = subprocess.Popen(["docker", "image", "load"], cwd=ROOT, stdin=subprocess.PIPE)
        assert process.stdin is not None
        try:
            for part in parts:
                with part.open("rb") as stream:
                    shutil.copyfileobj(stream, process.stdin, length=8 * 1024 * 1024)
        finally:
            process.stdin.close()
        if process.wait() != 0:
            raise InstallError("Docker no pudo importar las imágenes.")
    for image in expected_images:
        probe = run(["docker", "image", "inspect", image["tag"], "--format", "{{.Id}}"], capture=True)
        if probe.stdout.strip() != image["id"]:
            raise InstallError(f"La imagen {image['tag']} no coincide con el manifiesto.")
        verify_image_labels(image)
    logging.info("Imágenes verificadas: %s.", len(expected_images))


def volume_name(project: str, logical: str) -> str:
    """ES: Resuelve el nombre aislado del volumen. EN: Resolves the isolated volume name."""
    return f"{project}_{logical}"


def copy_tree_to_volume(source: Path, volume: str, owner: str) -> None:
    """ES: Restaura archivos sin depender de utilidades del host. EN: Restores files without host utilities."""
    if not source.is_dir() or not any(source.iterdir()):
        return
    run([
        "docker", "run", "--rm", "--pull", "never", "--user", "0:0", "--entrypoint", "sh",
        "--mount", f"type=volume,source={volume},target=/target",
        "--mount", f"type=bind,source={source.resolve()},target=/source,readonly",
        APP_IMAGE, "-c", f"cp -a /source/. /target/ && chown -R {owner} /target",
    ])


def prepare_storage(project: str, state: dict[str, object]) -> None:
    """ES: Crea volúmenes y restaura datos una sola vez. EN: Creates volumes and restores data once."""
    for logical in ("postgres_data", "redis_data", "staticfiles", "media", "private", "app_run"):
        run([
            "docker", "volume", "create",
            "--label", f"com.docker.compose.project={project}",
            "--label", f"com.docker.compose.volume={logical}",
            volume_name(project, logical),
        ], capture=True)
    if state.get("storage_restored"):
        return
    copy_tree_to_volume(ROOT / "storage" / "media", volume_name(project, "media"), "10001:101")
    copy_tree_to_volume(ROOT / "storage" / "private", volume_name(project, "private"), "10001:10001")
    copy_tree_to_volume(ROOT / "storage" / "redis", volume_name(project, "redis_data"), "999:1000")
    state["storage_restored"] = True
    save_state(state)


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
            if lifecycle == "exited" and exit_code != "0":
                compose(project, "logs", "--tail", "120", service, check=False)
                raise InstallError(f"{service} terminó con código {exit_code}.")
        time.sleep(2)
    raise InstallError(f"Tiempo agotado esperando {service}.")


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
        "-Atc",
        sql,
        capture=True,
    ).stdout.strip()


def database_snapshot(project: str, env: dict[str, str]) -> tuple[int, int]:
    """ES: Clasifica esquema y datos antes de restaurar.

    EN: Classify schema and data before restoring.
    """

    database = env["POSTGRES_DB"]
    tables = int(
        database_scalar(project, env, database, "select count(*) from pg_tables where schemaname='public'") or "0"
    )
    substantive = 0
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
    sql = (
        f"SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='{literal_database}' AND pid<>pg_backend_pid(); "
        f'ALTER DATABASE "{quoted_database}" RENAME TO "{quoted_archive}"; '
        f'CREATE DATABASE "{quoted_database}" OWNER "{quoted_user}" TEMPLATE template0;'
    )
    database_scalar(project, env, "postgres", sql)
    logging.warning("Base parcial conservada como %s; no se eliminó ningún dato.", archive)
    return archive


def restore_database(project: str, state: dict[str, object], env: dict[str, str]) -> None:
    """ES: Restaura de forma transaccional y preserva cualquier dato existente.

    EN: Restore transactionally while preserving any existing data.
    """

    dump = ROOT / "database" / "vinova.dump"
    if not dump.is_file():
        logging.info("No se incluyó un respaldo operativo; Django inicializará una base nueva.")
        state.update({"database_restored": False, "database_restore_action": "initialized_fresh"})
        save_state(state)
        return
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
    if state.get("database_restored") and tables > 0:
        return
    archived = archive_initialized_database(project, env) if tables > 0 else None
    if tables == 0:
        compose(project, "stop", "app_init", "web", "celery_worker", "celery_beat", "nginx", check=False)
    role_exists = database_scalar(project, env, "postgres", "select 1 from pg_roles where rolname=current_user")
    if role_exists != "1":
        raise InstallError("PostgreSQL no creó el rol de aplicación esperado.")
    with dump.open("rb") as stream:
        run([
            "docker", "compose", "--ansi", "never", "--project-name", project,
            "--env-file", str(RUNTIME_ENV_FILE), "-f", str(COMPOSE_FILE),
            "exec", "-T", "db", "pg_restore", "-U", user, "-d", database,
            "--no-owner", "--no-acl", "--exit-on-error", "--single-transaction",
        ], stdin=stream)
    restored_tables, _ = database_snapshot(project, env)
    if restored_tables == 0:
        raise InstallError("El respaldo no produjo un esquema verificable.")
    state.update(
        {
            "database_restored": True,
            "database_restore_action": "restored",
            "database_dump_sha256": sha256(dump),
            "archived_database": archived,
        }
    )
    save_state(state)


def configure_ports(state: dict[str, object], env: dict[str, str]) -> dict[str, str]:
    """ES: Mantiene puertos elegidos entre reejecuciones. EN: Keeps selected ports across reruns."""
    env = ensure_local_secrets(env)
    http = int(state.get("http_port") or env.get("VINOVA_HTTP_PORT") or DEFAULT_HTTP_PORT)
    mail = int(state.get("mailpit_port") or env.get("VINOVA_MAILPIT_PORT") or DEFAULT_MAILPIT_PORT)
    if not state.get("installed"):
        http = choose_port(http)
        mail = choose_port(mail, (http,))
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
    state.update({"http_port": http, "mailpit_port": mail})
    save_runtime_env(env)
    save_state(state)
    return env


def wait_http(port: int, timeout: int = 180) -> None:
    """ES: Confirma respuesta HTTP real de Nginx. EN: Confirms a real Nginx HTTP response."""
    url = f"http://127.0.0.1:{port}/health/live/"
    deadline = time.monotonic() + timeout
    last = "sin respuesta"
    while time.monotonic() < deadline:
        try:
            with urlopen(url, timeout=5) as response:
                if 200 <= response.status < 400:
                    return
                last = f"HTTP {response.status}"
        except (URLError, OSError) as error:
            last = str(error)
        time.sleep(2)
    raise InstallError(f"VINOVA no respondió en {url}: {last}")


def install(project: str, *, full: bool = False, open_browser: bool = True) -> None:
    """ES: Ejecuta instalación idempotente, offline y verificable. EN: Runs an idempotent, offline, verifiable install."""
    if full:
        ready, _ = docker_ready()
        if not ready:
            enable_windows_requirements()
    ready, detail = docker_ready()
    if not ready:
        raise InstallError(detail)
    manifest = verify_integrity()
    state = load_state()
    env = configure_ports(state, load_env())
    required = int(manifest.get("minimum_free_bytes", 0))
    if shutil.disk_usage(ROOT).free < required:
        raise InstallError(f"Espacio insuficiente. Se requieren al menos {required / 2**30:.2f} GiB libres.")
    load_images(manifest)
    prepare_storage(project, state)
    compose(project, "up", "-d", "--no-build", "--pull", "never", "db", "redis", "mailpit")
    wait_service(project, "db")
    wait_service(project, "redis")
    wait_service(project, "mailpit")
    restore_database(project, state, env)
    compose(project, "up", "-d", "--no-build", "--pull", "never", "app_init")
    wait_service(project, "app_init", timeout=300, allow_exited=True)
    compose(project, "up", "-d", "--no-build", "--pull", "never", "web", "celery_worker", "celery_beat", "nginx")
    for service in ("web", "celery_worker", "celery_beat", "nginx"):
        wait_service(project, service, timeout=240)
    wait_http(int(env["VINOVA_HTTP_PORT"]))
    state.update({
        "installed": True,
        "source_commit": manifest["source_commit"],
        "completed_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    })
    save_state(state)
    url = f"http://localhost:{env['VINOVA_HTTP_PORT']}/"
    logging.info("VINOVA operativo: %s", url)
    if open_browser:
        webbrowser.open(url)


def start(project: str, *, open_browser: bool = True) -> None:
    """ES: Inicia una instalación existente sin restaurarla. EN: Starts an existing install without restoring it."""
    state = load_state()
    if not state.get("installed"):
        raise InstallError("VINOVA todavía no está instalado. Use la opción 1.")
    ready, detail = docker_ready()
    if not ready:
        raise InstallError(detail)
    manifest = verify_integrity()
    load_images(manifest)
    if state.get("source_commit") not in {None, manifest["source_commit"]}:
        raise InstallError("La instalación requiere aplicar la actualización antes de iniciar.")
    compose(project, "up", "-d", "--no-build", "--pull", "never")
    wait_service(project, "nginx", timeout=240)
    wait_http(int(state["http_port"]))
    url = f"http://localhost:{state['http_port']}/"
    logging.info("VINOVA operativo: %s", url)
    if open_browser:
        webbrowser.open(url)


def update(project: str, *, open_browser: bool = True) -> None:
    """Apply code/images and migrations while preserving every existing volume."""

    state = load_state()
    if not state.get("installed"):
        install(project, open_browser=open_browser)
        return
    ready, detail = docker_ready()
    if not ready:
        raise InstallError(detail)
    manifest = verify_integrity()
    load_images(manifest)
    env = configure_ports(state, load_env())
    compose(project, "up", "-d", "--no-build", "--pull", "never", "db", "redis", "mailpit")
    wait_service(project, "db")
    wait_service(project, "redis")
    compose(project, "up", "-d", "--no-build", "--pull", "never", "app_init")
    wait_service(project, "app_init", timeout=300, allow_exited=True)
    compose(project, "up", "-d", "--no-build", "--pull", "never", "web", "celery_worker", "celery_beat", "nginx")
    for service in ("web", "celery_worker", "celery_beat", "nginx"):
        wait_service(project, service, timeout=240)
    wait_http(int(env["VINOVA_HTTP_PORT"]))
    state.update({
        "installed": True,
        "source_commit": manifest["source_commit"],
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    })
    save_state(state)
    url = f"http://localhost:{env['VINOVA_HTTP_PORT']}/"
    logging.info("VINOVA actualizado sin restaurar ni reemplazar volúmenes: %s", url)
    if open_browser:
        webbrowser.open(url)


def stop(project: str) -> None:
    """ES: Detiene solo el proyecto portable. EN: Stops only the portable project."""
    compose(project, "stop")


def status(project: str) -> None:
    """ES: Muestra el estado real de todos los servicios. EN: Shows actual status of every service."""
    compose(project, "ps")


def repair(project: str, *, open_browser: bool = False) -> None:
    """ES: Repara recursos faltantes sin borrar datos. EN: Repairs missing resources without deleting data."""
    manifest = verify_integrity()
    load_images(manifest)
    state = load_state()
    if not state.get("installed"):
        install(project, open_browser=open_browser)
        return
    compose(project, "up", "-d", "--no-build", "--pull", "never")
    wait_service(project, "nginx", timeout=240)
    wait_http(int(state["http_port"]))


def parse_args() -> argparse.Namespace:
    """ES: Define modo interactivo y automatizado. EN: Defines interactive and automated modes."""
    parser = argparse.ArgumentParser(description="VINOVA Portable")
    parser.add_argument("command", nargs="?", choices=("install", "update", "start", "stop", "restart", "diagnose", "verify", "repair", "status"))
    parser.add_argument("--full", action="store_true", help="preparar requisitos de Windows cuando falten")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--project-name", default=DEFAULT_PROJECT)
    return parser.parse_args()


def execute(command: str, args: argparse.Namespace) -> None:
    """ES: Despacha una operación explícita. EN: Dispatches an explicit operation."""
    if command == "install":
        install(args.project_name, full=args.full, open_browser=not args.no_browser)
    elif command == "update":
        update(args.project_name, open_browser=not args.no_browser)
    elif command == "start":
        start(args.project_name, open_browser=not args.no_browser)
    elif command == "stop":
        stop(args.project_name)
    elif command == "restart":
        stop(args.project_name)
        start(args.project_name, open_browser=not args.no_browser)
    elif command == "diagnose":
        if not diagnose(args.project_name):
            raise InstallError("El diagnóstico encontró requisitos pendientes.")
    elif command == "verify":
        verify_integrity()
    elif command == "repair":
        repair(args.project_name, open_browser=not args.no_browser)
    elif command == "status":
        status(args.project_name)


def interactive(args: argparse.Namespace) -> None:
    """ES: Presenta un menú simple para el laboratorio. EN: Presents a simple lab menu."""
    options = {
        "1": "install", "2": "update", "3": "start", "4": "stop", "5": "restart",
        "6": "diagnose", "7": "verify", "8": "repair", "9": "status",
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
        print("0. Salir")
        choice = input("\nSeleccione una opción: ").strip()
        if choice == "0":
            return
        if choice not in options:
            print("Opción no válida.")
            continue
        try:
            if choice == "1":
                mode = input("Modo [1] rápido / [2] completo: ").strip()
                args.full = mode == "2"
            execute(options[choice], args)
        except (InstallError, OSError, subprocess.SubprocessError, json.JSONDecodeError) as error:
            logging.error("%s", error)
            print("La operación no se completó. Revise el registro en la carpeta logs.")


def main() -> int:
    """ES: Punto de entrada con salida fiable para automatización. EN: Reliable automation entry point."""
    args = parse_args()
    log_path = setup_logging()
    logging.info("Registro: %s", log_path)
    try:
        mode = installation_mode()
        command = args.command or "install"
        hydrated = False
        if command in {"install", "update", "start", "restart"}:
            refresh_release_descriptor()
        if command in {"install", "update", "start", "restart", "repair"} and RELEASE_ASSETS_FILE.is_file():
            hydrated = hydrate_repository_release()
            mode = installation_mode()
        if hydrated and mode == "portable":
            if command == "start":
                command = "update"
            elif command == "restart":
                stop(args.project_name)
                command = "update"
            execute(command, args)
            return 0
        if mode == "repository":
            delegate_repository(command, open_browser=not args.no_browser)
            return 0
        if mode == "incomplete":
            raise InstallError(
                "La carpeta no es un paquete portable completo ni un repositorio VINOVA válido: falta manifest.json."
            )
        if args.command:
            execute(args.command, args)
        else:
            interactive(args)
        return 0
    except (InstallError, OSError, subprocess.SubprocessError, json.JSONDecodeError) as error:
        logging.error("%s", error)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
