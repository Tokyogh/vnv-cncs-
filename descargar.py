#!/usr/bin/env python3
"""ES: Prepara una PC nueva para ejecutar VINOVA PRO con Docker Compose.

EN: Prepare a new computer to run VINOVA PRO with Docker Compose.

El flujo crea una configuracion local segura, obtiene las imagenes, construye
el runtime y deja la base de datos con migraciones y catalogos indispensables.
No crea datos demostrativos ni activa integraciones opcionales.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import secrets
import shutil
import string
import subprocess
import sys
import time
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
ENV_EXAMPLE = PROJECT_ROOT / ".env.example"
ENV_FILE = PROJECT_ROOT / ".env"
COMPOSE_FILE = PROJECT_ROOT / "docker-compose.yml"
RUNTIME_REQUIREMENTS = "production.lock"
BUILD_FINGERPRINT_LABEL = "io.vinova.build.fingerprint"
INSTALL_STATE_FILE = PROJECT_ROOT / ".vinova-install-state.json"
BACKUP_FILE = PROJECT_ROOT / "backups" / "vinova.dump"
WINDOWS_DOCKER_DESKTOP = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Docker" / "Docker" / "Docker Desktop.exe"

# ES: Estas tablas distinguen datos reales de una inicializacion incompleta.
# EN: These tables distinguish real data from an incomplete initialization.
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


class PreparationError(RuntimeError):
    """Representa un fallo controlado durante la preparacion local.

    Represents a controlled failure during local preparation.
    """


def run(command: list[str], *, check: bool = True, capture: bool = False) -> subprocess.CompletedProcess[str]:
    """Ejecuta un comando visible desde la raiz oficial del proyecto.

    Run a visible command from the official project root.
    """

    printable = subprocess.list2cmdline(command)
    print(f"\n> {printable}", flush=True)
    try:
        return subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            check=check,
            text=True,
            capture_output=capture,
        )
    except FileNotFoundError as exc:
        raise PreparationError(f"No se encontro el comando: {command[0]}") from exc
    except subprocess.CalledProcessError as exc:
        raise PreparationError(f"El comando fallo con codigo {exc.returncode}: {printable}") from exc


def require_project_files() -> None:
    """Impide ejecutar el instalador desde una copia incompleta.

    Prevent the installer from running from an incomplete copy.
    """

    missing = [path.name for path in (COMPOSE_FILE, ENV_EXAMPLE, PROJECT_ROOT / "manage.py") if not path.is_file()]
    if missing:
        joined = ", ".join(missing)
        raise PreparationError(f"La carpeta de VINOVA esta incompleta; faltan: {joined}.")


def random_alphanumeric(length: int) -> str:
    """Genera secretos compatibles con URLs y archivos de entorno.

    Generate secrets compatible with URLs and environment files.
    """

    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def replace_env_value(contents: str, key: str, value: str) -> str:
    """Sustituye una clave existente sin alterar comentarios ni orden.

    Replace an existing key without changing comments or ordering.
    """

    lines = contents.splitlines()
    prefix = f"{key}="
    replaced = False
    for index, line in enumerate(lines):
        if line.startswith(prefix):
            lines[index] = f"{prefix}{value}"
            replaced = True
            break
    if not replaced:
        lines.append(f"{prefix}{value}")
    return "\n".join(lines) + "\n"


def prepare_environment() -> bool:
    """Crea .env una sola vez y conserva configuraciones existentes.

    Create .env once and preserve any existing configuration.
    """

    if ENV_FILE.exists():
        print("[OK] .env ya existe; se conserva sin cambios.")
        return False

    contents = ENV_EXAMPLE.read_text(encoding="utf-8-sig")
    database_password = random_alphanumeric(32)
    replacements = {
        "SECRET_KEY": secrets.token_urlsafe(64),
        "VINOVA_API_TOKEN_PEPPER": secrets.token_urlsafe(48),
        "POSTGRES_PASSWORD": database_password,
        "DATABASE_URL": f"postgres://vinova:{database_password}@db:5432/vinova_pro",
    }
    for key, value in replacements.items():
        contents = replace_env_value(contents, key, value)

    # ES: Escritura exclusiva para no sobrescribir una configuracion creada en paralelo.
    # EN: Exclusive creation avoids overwriting a configuration created concurrently.
    try:
        with ENV_FILE.open("x", encoding="utf-8", newline="\n") as env_handle:
            env_handle.write(contents)
    except FileExistsError:
        print("[OK] .env fue creado por otro proceso; se conserva.")
        return False

    print("[OK] .env creado con secretos locales unicos.")
    return True


def docker_available() -> bool:
    """Comprueba la presencia del cliente Docker.

    Check whether the Docker client is available.
    """

    return shutil.which("docker") is not None


def install_docker_desktop_on_windows() -> None:
    """Instala Docker Desktop mediante winget con interaccion del usuario.

    Install Docker Desktop through winget with user interaction.
    """

    if os.name != "nt":
        raise PreparationError(
            "Docker no esta instalado. Instale Docker Engine y el complemento Compose, y vuelva a ejecutar este archivo."
        )
    if shutil.which("winget") is None:
        raise PreparationError(
            "Docker Desktop no esta instalado y winget no esta disponible. Instale Docker Desktop desde docker.com y vuelva a ejecutar este archivo."
        )

    print("Docker Desktop es necesario. winget puede solicitar aceptar licencias y permisos de administrador.")
    run(["winget", "install", "--exact", "--id", "Docker.DockerDesktop", "--interactive"])
    raise PreparationError(
        "Docker Desktop fue instalado. Reinicie Windows si se solicita, abra Docker Desktop y ejecute descargar.py otra vez."
    )


def start_docker_desktop_if_possible() -> None:
    """Inicia Docker Desktop en Windows cuando el motor aun no responde.

    Start Docker Desktop on Windows when the engine is not responding yet.
    """

    if os.name != "nt" or not WINDOWS_DOCKER_DESKTOP.is_file():
        return
    print("Iniciando Docker Desktop...")
    subprocess.Popen(  # noqa: S603 - Ruta fija y argumentos sin shell. / Fixed path and shell-free arguments.
        [str(WINDOWS_DOCKER_DESKTOP)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def wait_for_docker(timeout_seconds: int = 180) -> None:
    """Espera a que el motor Docker este listo para construir contenedores.

    Wait for the Docker engine to be ready to build containers.
    """

    probe = run(["docker", "info"], check=False, capture=True)
    if probe.returncode == 0:
        return

    start_docker_desktop_if_possible()
    deadline = time.monotonic() + timeout_seconds
    print(f"Esperando al motor Docker durante un maximo de {timeout_seconds} segundos...", flush=True)
    while time.monotonic() < deadline:
        probe = run(["docker", "info"], check=False, capture=True)
        if probe.returncode == 0:
            print("[OK] Motor Docker disponible.")
            return
        time.sleep(3)
    raise PreparationError("Docker no respondio. Abra Docker Desktop, espere a que inicie y vuelva a ejecutar descargar.py.")


def require_compose() -> None:
    """Valida Docker Compose y la configuracion local de VINOVA.

    Validate Docker Compose and VINOVA's local configuration.
    """

    version = run(["docker", "compose", "version"], check=False, capture=True)
    if version.returncode != 0:
        raise PreparationError("Docker Compose v2 no esta disponible. Actualice Docker Desktop o instale el complemento Compose.")
    run(["docker", "compose", "config", "--quiet"])


def running_container_ids() -> set[str]:
    """Obtiene los contenedores activos antes de preparar el runtime.

    Return containers that were active before runtime preparation.
    """

    result = run(["docker", "compose", "ps", "--quiet"], capture=True)
    return {line.strip() for line in result.stdout.splitlines() if line.strip()}


def load_install_state() -> dict[str, object]:
    """Lee el checkpoint local sin convertirlo en fuente de verdad unica.

    Read the local checkpoint without making it the sole source of truth.
    """

    if not INSTALL_STATE_FILE.is_file():
        return {}
    try:
        return json.loads(INSTALL_STATE_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def save_install_state(state: dict[str, object]) -> None:
    """Guarda el checkpoint de forma atomica y sin credenciales.

    Save the checkpoint atomically and without credentials.
    """

    temporary = INSTALL_STATE_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(INSTALL_STATE_FILE)


def file_sha256(path: Path) -> str:
    """Calcula la identidad del respaldo por bloques.

    Calculate the backup identity in chunks.
    """

    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def compose_model() -> dict[str, object]:
    """Obtiene el modelo resuelto de Compose sin interpretar YAML.

    Return the resolved Compose model without parsing YAML ourselves.
    """

    result = run(["docker", "compose", "config", "--format", "json"], capture=True)
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise PreparationError("Docker Compose devolvio una configuracion ilegible.") from exc


def image_id(reference: str) -> str | None:
    """Devuelve el ID local de una imagen sin descargarla.

    Return the local image ID without downloading it.
    """

    probe = run(["docker", "image", "inspect", reference, "--format", "{{.Id}}"], check=False, capture=True)
    return probe.stdout.strip() if probe.returncode == 0 and probe.stdout.strip() else None


def inspect_image(reference: str) -> dict[str, object] | None:
    """Inspecciona una imagen local sin descargarla. / Inspect a local image without pulling it."""

    probe = run(["docker", "image", "inspect", reference], check=False, capture=True)
    if probe.returncode:
        return None
    try:
        images = json.loads(probe.stdout)
    except json.JSONDecodeError as exc:
        raise PreparationError(f"Docker devolvio metadatos ilegibles para {reference}.") from exc
    return images[0] if images else None


def _dockerignore_patterns(context: Path) -> list[tuple[bool, str]]:
    """Lee reglas Dockerignore suficientes para reproducir el contexto local."""

    path = context / ".dockerignore"
    if not path.is_file():
        return []
    patterns: list[tuple[bool, str]] = []
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        value = raw.strip()
        if not value or value.startswith("#"):
            continue
        included = value.startswith("!")
        pattern = value[1:] if included else value
        patterns.append((included, pattern.replace("\\", "/").strip("/")))
    return patterns


def _dockerignore_match(relative: str, pattern: str) -> bool:
    """Aplica patrones usados por el proyecto sin depender del daemon Docker."""

    parts = relative.split("/")
    if "/" not in pattern:
        return any(fnmatch.fnmatchcase(part, pattern) for part in parts)
    return fnmatch.fnmatchcase(relative, pattern) or fnmatch.fnmatchcase(relative, f"**/{pattern}")


def _context_files(context: Path) -> list[Path]:
    patterns = _dockerignore_patterns(context)
    selected: list[Path] = []
    for path in context.rglob("*"):
        if not path.is_file() and not path.is_symlink():
            continue
        relative = path.relative_to(context).as_posix()
        ignored = False
        for included, pattern in patterns:
            if _dockerignore_match(relative, pattern):
                ignored = not included
        if not ignored:
            selected.append(path)
    return sorted(selected, key=lambda item: item.relative_to(context).as_posix())


def build_fingerprint(build: dict[str, object]) -> str:
    """Vincula una imagen con Dockerfile, contexto y argumentos que afectan su contenido.

    Bind an image to the Dockerfile, effective context, and content-affecting arguments.
    """

    raw_context = Path(str(build.get("context") or PROJECT_ROOT))
    context = raw_context if raw_context.is_absolute() else PROJECT_ROOT / raw_context
    context = context.resolve()
    dockerfile_name = str(build.get("dockerfile") or "Dockerfile")
    dockerfile = context / dockerfile_name
    if not dockerfile.is_file():
        raise PreparationError(f"No se encontro el Dockerfile para calcular identidad: {dockerfile}")

    contents = dockerfile.read_text(encoding="utf-8-sig")
    declared_args: dict[str, str] = {}
    for name, quoted, plain in re.findall(
        r"(?m)^ARG\s+([A-Za-z_][A-Za-z0-9_]*)(?:=(?:\"([^\"]*)\"|([^\s]+)))?",
        contents,
    ):
        declared_args[name] = quoted or plain or ""
    provided = build.get("args") or {}
    if isinstance(provided, list):
        provided = dict(item.split("=", 1) for item in provided if isinstance(item, str) and "=" in item)
    effective_args = {
        name: str((provided if isinstance(provided, dict) else {}).get(name, default))
        for name, default in declared_args.items()
        if name not in {"BUILD_DATE", "VCS_REF", "VINOVA_BUILD_FINGERPRINT"}
    }

    digest = hashlib.sha256()
    digest.update(b"vinova-build-fingerprint-v1\0")
    descriptor = {
        "dockerfile": Path(dockerfile_name).as_posix(),
        "target": build.get("target"),
        "args": effective_args,
    }
    digest.update(json.dumps(descriptor, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    digest.update(b"\0")
    for path in _context_files(context):
        relative = path.relative_to(context).as_posix()
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        if path.is_symlink():
            digest.update(b"link\0")
            digest.update(os.readlink(path).encode("utf-8"))
        else:
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
        digest.update(b"\0")
    return digest.hexdigest()


def image_matches_build(image: dict[str, object] | None, fingerprint: str) -> bool:
    """Acepta sólo Linux x64 y la huella exacta del build actual."""

    if not image or image.get("Os") != "linux" or image.get("Architecture") not in {"amd64", "x86_64"}:
        return False
    labels = (image.get("Config") or {}).get("Labels") or {}
    return labels.get(BUILD_FINGERPRINT_LABEL) == fingerprint


def local_images() -> list[dict[str, object]]:
    """Inventaria imagenes y etiquetas OCI para reutilizacion verificable.

    Inventory images and OCI labels for verifiable reuse.
    """

    result = run(["docker", "image", "ls", "--no-trunc", "--format", "{{.ID}}"], capture=True)
    identifiers = list(dict.fromkeys(line.strip() for line in result.stdout.splitlines() if line.strip()))
    if not identifiers:
        return []
    inspected = run(["docker", "image", "inspect", *identifiers], capture=True)
    try:
        return json.loads(inspected.stdout)
    except json.JSONDecodeError as exc:
        raise PreparationError("Docker devolvio un inventario de imagenes ilegible.") from exc


def dockerfile_identity(build: dict[str, object], service: str) -> tuple[set[str], dict[str, str]]:
    """Deriva tokens y etiquetas estables desde el Dockerfile real.

    Derive stable tokens and labels from the actual Dockerfile.
    """

    context = Path(str(build.get("context") or PROJECT_ROOT))
    dockerfile = context / str(build.get("dockerfile") or "Dockerfile")
    contents = dockerfile.read_text(encoding="utf-8-sig") if dockerfile.is_file() else ""
    substitutions: dict[str, str] = {}
    for name, quoted, plain in re.findall(
        r"(?m)^ARG\s+([A-Za-z_][A-Za-z0-9_]*)=(?:\"([^\"]*)\"|([^\s]+))",
        contents,
    ):
        substitutions[name] = quoted or plain
    labels: dict[str, str] = {}
    for key, quoted, plain in re.findall(
        r"(org\.opencontainers\.image\.[A-Za-z0-9_.-]+)=(?:\"([^\"]*)\"|([^\\\s]+))",
        contents.replace("\\\n", " "),
    ):
        value = quoted or plain
        templated = "${" in value
        for variable, default in substitutions.items():
            value = value.replace(f"${{{variable}}}", default)
        if key == "org.opencontainers.image.version" and templated:
            continue
        if key == "org.opencontainers.image.revision" and "${" in value:
            labels[key] = "*"
        elif "${" not in value and key != "org.opencontainers.image.created":
            labels[key] = value
    tokens = {service.lower(), context.name.lower()}
    base = re.search(r"(?m)^FROM\s+([^\s:@]+)", contents)
    if base:
        tokens.add(base.group(1).rsplit("/", 1)[-1].lower())
    if service == "db":
        tokens.update(("postgres", "postgresql"))
    return {token for token in tokens if token and token != "."}, labels


def candidate_score(image: dict[str, object], tokens: set[str], labels: dict[str, str]) -> int:
    """Puntua identidad verificable; no usa IDs ni tags historicos fijos.

    Score verifiable identity without fixed historical IDs or tags.
    """

    config = image.get("Config") or {}
    actual_labels = config.get("Labels") or {}
    stable_labels = {
        key: value
        for key, value in labels.items()
        if key in {"org.opencontainers.image.title", "org.opencontainers.image.source", "org.opencontainers.image.version"}
    }
    if stable_labels and any(actual_labels.get(key) != value for key, value in stable_labels.items()):
        return -1
    haystack = " ".join(
        str(value).lower()
        for value in (
            actual_labels.get("org.opencontainers.image.title", ""),
            actual_labels.get("org.opencontainers.image.source", ""),
            *(image.get("RepoTags") or []),
        )
    )
    token_hits = sum(1 for token in tokens if token in haystack)
    label_hits = sum(2 for key, value in stable_labels.items() if actual_labels.get(key) == value)
    marker_hits = sum(
        1
        for key, value in labels.items()
        if (value == "*" or key == "org.opencontainers.image.revision") and actual_labels.get(key)
    )
    platform_ok = image.get("Os") == "linux" and image.get("Architecture") in {"amd64", "x86_64"}
    return token_hits + label_hits + marker_hits + (1 if platform_ok else -10)


def reuse_compatible_image(
    service: str,
    target: str,
    build: dict[str, object],
    fingerprint: str,
    inventory: list[dict[str, object]],
) -> bool:
    """Recupera una etiqueta faltante solo si hay un candidato unico y compatible.

    Recover a missing tag only when one unique compatible candidate exists.
    """

    tokens, labels = dockerfile_identity(build, service)
    compatible = [image for image in inventory if image_matches_build(image, fingerprint)]
    ranked = sorted(
        ((candidate_score(image, tokens, labels), image) for image in compatible),
        key=lambda item: item[0],
        reverse=True,
    )
    if not ranked or ranked[0][0] < 0:
        return False
    best_score = ranked[0][0]
    best_ids = {str(image.get("Id")) for score, image in ranked if score == best_score}
    if len(best_ids) != 1:
        return False
    candidate = ranked[0][1]
    candidate_id = str(candidate.get("Id"))
    run(["docker", "tag", candidate_id, target])
    if image_id(target) != candidate_id:
        raise PreparationError(f"Docker no pudo verificar la etiqueta recuperada {target}.")
    print(f"[OK] {service}: etiqueta {target} recuperada desde una imagen OCI compatible.")
    return True


def ensure_required_images(*, allow_build: bool = True, allow_retag: bool = True) -> None:
    """Reutiliza capas e imagenes y construye unicamente servicios faltantes.

    Reuse layers and images, building only missing services.
    """

    model = compose_model()
    services = model.get("services") or {}
    required: list[tuple[str, str, dict[str, object], str]] = []
    for service, definition in services.items():
        if not isinstance(definition, dict) or not definition.get("build"):
            continue
        target = str(definition.get("image") or f"{model.get('name', PROJECT_ROOT.name)}-{service}")
        build = dict(definition["build"])
        args = dict(build.get("args") or {})
        if "REQUIREMENTS_FILE" in args:
            args["REQUIREMENTS_FILE"] = RUNTIME_REQUIREMENTS
        build["args"] = args
        fingerprint = build_fingerprint(build)
        if not image_matches_build(inspect_image(target), fingerprint):
            required.append((str(service), target, build, fingerprint))
    if not required:
        print("[OK] Todas las imagenes requeridas corresponden al codigo y dependencias actuales.")
        return

    inventory = local_images() if allow_retag else []
    unresolved = [
        item
        for item in required
        if not allow_retag or not reuse_compatible_image(*item, inventory)
    ]
    if not unresolved:
        return
    if not allow_build:
        names = ", ".join(service for service, _, _, _ in unresolved)
        raise PreparationError(
            f"Faltan imagenes actuales para: {names}. Ejecute 'python descargar.py'."
        )

    names = [service for service, _, _, _ in unresolved]
    print("Construyendo solo los servicios que no pudieron recuperarse: " + ", ".join(names))
    for service, target, build, fingerprint in unresolved:
        if allow_retag and inventory and reuse_compatible_image(
            service, target, build, fingerprint, inventory
        ):
            continue
        run([
            "docker", "compose", "build",
            "--build-arg", f"REQUIREMENTS_FILE={RUNTIME_REQUIREMENTS}",
            "--build-arg", f"VINOVA_BUILD_FINGERPRINT={fingerprint}",
            "--build-arg", f"VCS_REF=content-{fingerprint[:16]}",
            service,
        ])
        if not image_matches_build(inspect_image(target), fingerprint):
            raise PreparationError(f"La imagen reconstruida de {service} no conserva la identidad esperada.")
        inventory = local_images()
    remaining = [
        target
        for _, target, _, fingerprint in unresolved
        if not image_matches_build(inspect_image(target), fingerprint)
    ]
    if remaining:
        raise PreparationError("No se generaron las imagenes requeridas: " + ", ".join(remaining))


def environment_value(key: str, default: str) -> str:
    """Lee una clave local sin registrarla en consola.

    Read a local key without logging it to the console.
    """

    if ENV_FILE.is_file():
        prefix = f"{key}="
        for raw in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
            if raw.startswith(prefix):
                return raw.split("=", 1)[1].strip() or default
    return default


def sql_scalar(database: str, sql: str, *, check: bool = True) -> str:
    """Ejecuta una consulta escalar dentro del PostgreSQL local.

    Execute a scalar query inside local PostgreSQL.
    """

    user = environment_value("POSTGRES_USER", "vinova")
    result = run(
        ["docker", "compose", "exec", "-T", "db", "psql", "-U", user, "-d", database, "-Atc", sql],
        check=check,
        capture=True,
    )
    return result.stdout.strip()


def wait_for_database(timeout_seconds: int = 180) -> None:
    """Espera a que PostgreSQL acepte consultas reales.

    Wait until PostgreSQL accepts real queries.
    """

    database = environment_value("POSTGRES_DB", "vinova_pro")
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        if sql_scalar(database, "select 1", check=False) == "1":
            return
        time.sleep(2)
    raise PreparationError("PostgreSQL no quedo disponible para restaurar el respaldo.")


def database_snapshot() -> tuple[int, int]:
    """Clasifica esquema y datos sin alterar la base.

    Classify schema and data without changing the database.
    """

    database = environment_value("POSTGRES_DB", "vinova_pro")
    tables = int(sql_scalar(database, "select count(*) from pg_tables where schemaname='public'") or "0")
    substantive = 0
    for table in SUBSTANTIVE_TABLES:
        exists = sql_scalar(database, f"select to_regclass('public.{table}') is not null")
        if exists == "t":
            substantive += int(sql_scalar(database, f'SELECT count(*) FROM "{table}"') or "0")
    return tables, substantive


def archive_initialized_database() -> str:
    """Conserva una base inicializada antes de crear el destino limpio.

    Preserve an initialized database before creating a clean destination.
    """

    database = environment_value("POSTGRES_DB", "vinova_pro")
    user = environment_value("POSTGRES_USER", "vinova")
    safe_database = database.replace('"', '""')
    safe_user = user.replace('"', '""')
    literal_database = database.replace("'", "''")
    suffix = time.strftime("%Y%m%d%H%M%S")
    archive = re.sub(r"[^a-zA-Z0-9_]", "_", f"{database}_pre_restore_{suffix}")[:63]
    safe_archive = archive.replace('"', '""')
    run(["docker", "compose", "stop", "web", "celery_worker", "celery_beat"], check=False)
    sql = (
        f"SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='{literal_database}' AND pid<>pg_backend_pid(); "
        f'ALTER DATABASE "{safe_database}" RENAME TO "{safe_archive}"; '
        f'CREATE DATABASE "{safe_database}" OWNER "{safe_user}" TEMPLATE template0;'
    )
    sql_scalar("postgres", sql)
    print(f"[OK] Base inicial incompleta conservada como {archive}; el destino limpio fue recreado.")
    return archive


def restore_backup_if_safe() -> str:
    """Restaura el respaldo de forma transaccional sin sobreescribir datos.

    Restore the backup transactionally without overwriting data.
    """

    if not BACKUP_FILE.is_file():
        print("[INFO] No existe backups/vinova.dump; se inicializara una base nueva.")
        return "absent"
    state = load_install_state()
    tables, substantive = database_snapshot()
    backup_hash = file_sha256(BACKUP_FILE)
    if tables > 0 and substantive > 0:
        print(f"[PRESERVADO] La base contiene {substantive} registros operativos clave; no se restaura ni sobrescribe.")
        return "preserved"
    archived = None
    if tables > 0:
        archived = archive_initialized_database()
    else:
        run(["docker", "compose", "stop", "web", "celery_worker", "celery_beat"], check=False)
    database = environment_value("POSTGRES_DB", "vinova_pro")
    user = environment_value("POSTGRES_USER", "vinova")
    with BACKUP_FILE.open("rb") as stream:
        printable = [
            "docker", "compose", "exec", "-T", "db", "pg_restore", "-U", user, "-d", database,
            "--no-owner", "--no-acl", "--exit-on-error", "--single-transaction",
        ]
        print(f"\n> {subprocess.list2cmdline(printable)}", flush=True)
        result = subprocess.run(printable, cwd=PROJECT_ROOT, stdin=stream, check=False)
        if result.returncode:
            raise PreparationError(
                "La restauracion fallo y la transaccion fue revertida; los datos anteriores permanecen conservados."
            )
    restored_tables, _ = database_snapshot()
    if restored_tables == 0:
        raise PreparationError("El respaldo no produjo un esquema verificable.")
    state.update(
        {
            "database_restored": True,
            "backup_sha256": backup_hash,
            "restored_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "archived_database": archived,
        }
    )
    save_install_state(state)
    print(f"[OK] Respaldo restaurado de forma transaccional ({restored_tables} tablas).")
    return "restored"


def download_and_build() -> None:
    """Compatibilidad: prepara solo las imagenes realmente ausentes.

    Compatibility wrapper: prepare only images that are actually missing.
    """

    ensure_required_images(allow_build=True)


def initialize_application(*, create_admin: bool) -> None:
    """Aplica esquema y catalogos base idempotentes de VINOVA.

    Apply VINOVA's idempotent schema and base catalogs.
    """

    management_commands = (
        ["python", "manage.py", "migrate", "--noinput"],
        ["python", "manage.py", "seed_roles"],
        ["python", "manage.py", "seed_api_scopes"],
        ["python", "manage.py", "seed_help_center"],
        ["python", "manage.py", "provision_qa_profiles", "--apply"],
        ["python", "manage.py", "check"],
    )
    for management_command in management_commands:
        run(["docker", "compose", "run", "--rm", "web", *management_command])

    if create_admin:
        print("\nCreacion interactiva del administrador local:")
        run(["docker", "compose", "run", "--rm", "web", "python", "manage.py", "createsuperuser"])


def parse_args() -> argparse.Namespace:
    """Define opciones pequenas para instalacion y automatizacion.

    Define small options for installation and automation.
    """

    parser = argparse.ArgumentParser(
        description="Descarga, construye y prepara todo el runtime local de VINOVA PRO.",
    )
    parser.add_argument(
        "--crear-admin",
        action="store_true",
        help="Solicitar interactivamente los datos del primer administrador.",
    )
    parser.add_argument(
        "--no-instalar-docker",
        action="store_true",
        help="No intentar instalar Docker Desktop con winget cuando falte.",
    )
    parser.add_argument(
        "--verificar",
        action="store_true",
        help="Comprobar requisitos e imagenes sin construir, descargar ni iniciar servicios.",
    )
    return parser.parse_args()


def main() -> int:
    """Orquesta una preparacion repetible y preserva datos existentes.

    Orchestrate repeatable preparation while preserving existing data.
    """

    args = parse_args()
    print("VINOVA PRO - preparacion completa del entorno local")
    print(f"Proyecto: {PROJECT_ROOT}")

    try:
        require_project_files()
        prepare_environment()
        if not docker_available():
            if args.no_instalar_docker:
                raise PreparationError("Docker no esta instalado. Instale Docker Desktop y vuelva a intentarlo.")
            install_docker_desktop_on_windows()

        wait_for_docker()
        require_compose()
        if args.verificar:
            ensure_required_images(allow_build=False, allow_retag=False)
            print("\n[OK] El modo repositorio/ZIP y sus imagenes requeridas son validos.")
            return 0
        initially_running = running_container_ids()
        download_and_build()
        run(["docker", "compose", "up", "--detach", "--no-build", "--pull", "never", "db", "redis", "mailpit"])
        wait_for_database()
        restore_backup_if_safe()
        initialize_application(create_admin=args.crear_admin)
        if not initially_running:
            run(["docker", "compose", "stop"])
    except (PreparationError, OSError) as exc:
        print(f"\n[ERROR] {exc}", file=sys.stderr)
        return 1

    print("\n[LISTO] VINOVA y todas sus dependencias locales quedaron preparadas.")
    print("Siguiente paso: ejecute 'python iniciar.py'.")
    if not args.crear_admin:
        print("Opcional: ejecute 'python descargar.py --crear-admin' para crear un administrador.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
