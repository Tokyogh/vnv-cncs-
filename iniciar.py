#!/usr/bin/env python3
"""ES: Inicia el entorno local de VINOVA PRO ya preparado.

EN: Start an already prepared VINOVA PRO local environment.

El script no descarga ni reconstruye imagenes: arranca el stack existente,
comprueba su endpoint de salud y abre la aplicacion en el navegador.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

from descargar import (
    RUNTIME_REQUIREMENTS,
    PreparationError,
    build_fingerprint,
    compose_model,
    ensure_required_images,
    inspect_image,
)


PROJECT_ROOT = Path(__file__).resolve().parent
ENV_FILE = PROJECT_ROOT / ".env"
COMPOSE_FILE = PROJECT_ROOT / "docker-compose.yml"
APPLICATION_URL = "http://localhost:8000"
HEALTH_URL = "http://127.0.0.1:8000/health/live/"
MAILPIT_URL = "http://localhost:8025"
EXPECTED_BRANCH = "integration/lite-pro"
EXPECTED_REMOTE_SLUG = "github.com/tokyogh/vnv-cncs-"
STATIC_PROBE = PROJECT_ROOT / "static" / "js" / "vinova.js"
STATIC_PROBE_URL = f"{APPLICATION_URL}/static/js/vinova.js"


class StartupError(RuntimeError):
    """Representa un fallo controlado durante el arranque local.

    Represents a controlled failure during local startup.
    """


def run(
    command: list[str],
    *,
    check: bool = True,
    capture: bool = False,
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Ejecuta Docker Compose desde la raiz oficial del proyecto.

    Run Docker Compose from the official project root.
    """

    printable = subprocess.list2cmdline(command)
    print(f"\n> {printable}", flush=True)
    try:
        environment = os.environ.copy()
        environment.update(extra_env or {})
        return subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            check=check,
            text=True,
            capture_output=capture,
            env=environment,
        )
    except FileNotFoundError as exc:
        raise StartupError(f"No se encontro el comando: {command[0]}") from exc
    except subprocess.CalledProcessError as exc:
        raise StartupError(f"El comando fallo con codigo {exc.returncode}: {printable}") from exc


def probe(command: list[str], *, timeout: int = 20) -> subprocess.CompletedProcess[str]:
    """Ejecuta una consulta sin ruido y sin alterar el repositorio. / Run a quiet read-only probe."""

    try:
        return subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            check=False,
            text=True,
            capture_output=True,
            timeout=timeout,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
        return subprocess.CompletedProcess(command, 127, "", str(exc))


def normalized_remote(value: str) -> str:
    """Normaliza URL HTTPS/SSH para comprobar el repositorio oficial."""

    normalized = value.strip().lower().replace("\\", "/").removesuffix(".git")
    if normalized.startswith("git@"):
        normalized = normalized.replace(":", "/", 1)
    return normalized


def git_source_identity(*, allow_dirty: bool, skip_remote: bool) -> tuple[str, bool]:
    """Valida carpeta, rama, remoto, commit y cambios antes de arrancar."""

    root = probe(["git", "rev-parse", "--show-toplevel"])
    if root.returncode:
        print("[AVISO] Esta copia no contiene metadatos Git; se validara por huella de contenido e imagen.")
        return "archive", False
    if Path(root.stdout.strip()).resolve() != PROJECT_ROOT:
        raise StartupError(f"Git identifica otra raiz de proyecto: {root.stdout.strip()}")

    branch = probe(["git", "branch", "--show-current"]).stdout.strip()
    revision = probe(["git", "rev-parse", "HEAD"]).stdout.strip()
    remote = probe(["git", "remote", "get-url", "origin"])
    if branch != EXPECTED_BRANCH:
        raise StartupError(
            f"La carpeta esta en la rama '{branch or 'HEAD separado'}', pero VINOVA estable exige "
            f"'{EXPECTED_BRANCH}'. Use la copia estable sin descartar sus cambios actuales."
        )
    if remote.returncode or EXPECTED_REMOTE_SLUG not in normalized_remote(remote.stdout):
        raise StartupError("El remoto 'origin' no corresponde a Tokyogh/vnv-cncs-; revise esta copia antes de iniciar.")

    dirty_lines = [line for line in probe(["git", "status", "--porcelain=v1", "--untracked-files=all"]).stdout.splitlines() if line]
    if dirty_lines:
        preview = ", ".join(line[3:] for line in dirty_lines[:8])
        suffix = "..." if len(dirty_lines) > 8 else ""
        message = f"Hay {len(dirty_lines)} cambio(s) local(es): {preview}{suffix}"
        if not allow_dirty:
            raise StartupError(message + ". Confirme su intencion con --permitir-cambios-locales o use una copia limpia.")
        print(f"[AVISO] {message}. La huella incluira el contenido local.")

    if not skip_remote:
        remote_head = probe(["git", "ls-remote", "--exit-code", "origin", f"refs/heads/{EXPECTED_BRANCH}"], timeout=30)
        if remote_head.returncode:
            print("[AVISO] No fue posible consultar origin; no se pudo confirmar si existe un commit remoto mas reciente.")
        else:
            remote_revision = remote_head.stdout.split()[0]
            if revision != remote_revision:
                raise StartupError(
                    f"La revision local {revision[:12]} difiere de origin/{EXPECTED_BRANCH} {remote_revision[:12]}. "
                    "Ejecute 'git fetch origin' y revise/integre los cambios sin usar reset destructivo."
                )
            print(f"[OK] Git estable sincronizado: {EXPECTED_BRANCH} @ {revision[:12]}.")
    else:
        print(f"[AVISO] Comparacion remota omitida; revision local: {revision[:12]}.")
    return revision, bool(dirty_lines)


def web_source_fingerprint() -> str:
    """Calcula la misma huella exigida a la imagen web preparada."""

    model = compose_model()
    services = model.get("services") or {}
    web = services.get("web") if isinstance(services, dict) else None
    if not isinstance(web, dict) or not isinstance(web.get("build"), dict):
        raise StartupError("Compose no define un build verificable para el servicio web.")
    build = dict(web["build"])
    args = dict(build.get("args") or {})
    args["REQUIREMENTS_FILE"] = RUNTIME_REQUIREMENTS
    build["args"] = args
    return build_fingerprint(build)


def docker_web_inventory() -> list[dict[str, object]]:
    """Inventaria servicios web Compose y sus carpetas sin modificar contenedores."""

    identifiers = probe(
        ["docker", "ps", "--all", "--quiet", "--filter", "label=com.docker.compose.service=web"]
    ).stdout.split()
    if not identifiers:
        return []
    inspected = probe(["docker", "inspect", *identifiers])
    if inspected.returncode:
        raise StartupError("Docker no permitio inspeccionar los contenedores web existentes.")
    try:
        return json.loads(inspected.stdout)
    except json.JSONDecodeError as exc:
        raise StartupError("Docker devolvio un inventario de contenedores ilegible.") from exc


def published_ports(container: dict[str, object]) -> set[int]:
    ports = ((container.get("NetworkSettings") or {}).get("Ports") or {})
    published: set[int] = set()
    for bindings in ports.values():
        for binding in bindings or []:
            try:
                published.add(int(binding.get("HostPort", "")))
            except (TypeError, ValueError):
                continue
    return published


def container_summary(container: dict[str, object]) -> tuple[str, str, str]:
    labels = (container.get("Config") or {}).get("Labels") or {}
    return (
        str(container.get("Name", "")).lstrip("/"),
        str(labels.get("com.docker.compose.project.working_dir", "")),
        str(container.get("Id", "")),
    )


def validate_port_before_start() -> None:
    """Bloquea otro proyecto que ya publique 8000 y reporta copias adicionales."""

    expected_root = os.path.normcase(str(PROJECT_ROOT.resolve()))
    inventory = docker_web_inventory()
    for container in inventory:
        name, working_dir, _ = container_summary(container)
        same_root = working_dir and os.path.normcase(str(Path(working_dir).resolve())) == expected_root
        if not same_root:
            print(f"[AVISO] Otra copia de VINOVA detectada: {name} ({working_dir or 'origen desconocido'}).")
            if 8000 in published_ports(container):
                raise StartupError(
                    f"El puerto 8000 lo publica '{name}' desde '{working_dir}'. Detenga esa copia de forma segura antes de iniciar esta."
                )
    if not any(8000 in published_ports(item) for item in inventory):
        try:
            with socket.create_connection(("127.0.0.1", 8000), timeout=0.4):
                raise StartupError("El puerto 8000 responde, pero no pertenece a un servicio web Compose identificable.")
        except (ConnectionRefusedError, TimeoutError, OSError):
            pass


def compose_web_container_id() -> str:
    result = run(["docker", "compose", "ps", "--quiet", "web"], capture=True)
    identifier = result.stdout.strip()
    if not identifier:
        raise StartupError("Compose no identifico el contenedor web recien iniciado.")
    return identifier


def verify_port_owner(expected_id: str) -> None:
    owners = [item for item in docker_web_inventory() if 8000 in published_ports(item)]
    if len(owners) != 1 or not str(owners[0].get("Id", "")).startswith(expected_id):
        names = ", ".join(container_summary(item)[0] for item in owners) or "ninguno"
        raise StartupError(f"El puerto 8000 no pertenece exclusivamente al web esperado (detectado: {names}).")
    name, working_dir, full_id = container_summary(owners[0])
    print(f"[OK] localhost:8000 -> {name} ({full_id[:12]}) desde {working_dir}.")


def verified_image_summary(fingerprint: str) -> None:
    model = compose_model()
    web = ((model.get("services") or {}).get("web") or {})
    reference = str(web.get("image") or f"{model.get('name', PROJECT_ROOT.name)}-web")
    image = inspect_image(reference)
    labels = ((image or {}).get("Config") or {}).get("Labels") or {}
    actual = labels.get("io.vinova.build.fingerprint")
    if actual != fingerprint:
        raise StartupError(f"La imagen {reference} no coincide con la huella actual; ejecute 'python descargar.py'.")
    print(f"[OK] Imagen web {str((image or {}).get('Id', ''))[:19]} con huella {fingerprint[:12]}.")


def validate_preparation() -> None:
    """Comprueba que descargar.py ya dejo el entorno utilizable.

    Check that descargar.py has already left a usable environment.
    """

    if not COMPOSE_FILE.is_file():
        raise StartupError("No se encontro docker-compose.yml; ejecute este archivo dentro de la carpeta completa de VINOVA.")
    if not ENV_FILE.is_file():
        raise StartupError("Falta .env. Ejecute primero 'python descargar.py'.")
    if shutil.which("docker") is None:
        raise StartupError("Docker no esta instalado. Ejecute primero 'python descargar.py'.")

    docker_info = run(["docker", "info"], check=False, capture=True)
    if docker_info.returncode != 0:
        raise StartupError("Docker no esta activo. Abra Docker Desktop y vuelva a ejecutar iniciar.py.")
    run(["docker", "compose", "config", "--quiet"])


def health_identity(token: str) -> dict[str, str] | None:
    """Consulta el endpoint publico de vida sin dependencias externas.

    Query the public liveness endpoint without external dependencies.
    """

    request = urllib.request.Request(
        HEALTH_URL,
        headers={"User-Agent": "VINOVA-local-launcher/2.0", "X-Vinova-Startup-Token": token},
    )
    try:
        with urllib.request.urlopen(request, timeout=3) as response:
            if not 200 <= response.status < 300:
                return None
            payload = json.loads(response.read().decode("utf-8"))
            return payload if isinstance(payload, dict) else None
    except (OSError, ValueError, urllib.error.URLError):
        return None


def wait_for_application(timeout_seconds: int, *, token: str, revision: str, fingerprint: str) -> None:
    """Espera la salud de Django y muestra diagnostico si no responde.

    Wait for Django health and show diagnostics when it does not respond.
    """

    deadline = time.monotonic() + timeout_seconds
    print(f"Esperando a VINOVA durante un maximo de {timeout_seconds} segundos...", flush=True)
    while time.monotonic() < deadline:
        identity = health_identity(token)
        if identity and all(
            (
                identity.get("startup_token") == token,
                identity.get("revision") == revision,
                identity.get("fingerprint") == fingerprint,
            )
        ):
            print(f"[OK] Django confirmo revision {revision[:12]} y huella {fingerprint[:12]}.")
            return
        time.sleep(2)

    run(["docker", "compose", "ps"], check=False)
    run(["docker", "compose", "logs", "--tail", "80", "web"], check=False)
    raise StartupError("VINOVA no confirmo la identidad esperada. Puede estar respondiendo una instancia anterior.")


def verify_static_probe(token: str) -> None:
    """Compara un estatico servido con el archivo de esta copia."""

    if not STATIC_PROBE.is_file():
        raise StartupError(f"No existe el archivo estatico de control: {STATIC_PROBE}")
    request = urllib.request.Request(
        f"{STATIC_PROBE_URL}?startup={token}",
        headers={"User-Agent": "VINOVA-local-launcher/2.0", "Cache-Control": "no-cache"},
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            served = response.read()
    except (OSError, urllib.error.URLError) as exc:
        raise StartupError("No fue posible verificar los archivos estaticos servidos.") from exc
    expected_hash = hashlib.sha256(STATIC_PROBE.read_bytes()).hexdigest()
    if hashlib.sha256(served).hexdigest() != expected_hash:
        raise StartupError("Django sirve archivos estaticos distintos a los de esta carpeta.")
    print(f"[OK] Estaticos actuales verificados: {STATIC_PROBE.relative_to(PROJECT_ROOT)}.")


def start_application(
    timeout_seconds: int,
    open_browser: bool,
    *,
    revision: str,
    fingerprint: str,
) -> None:
    """Arranca solo imagenes ya preparadas y verifica la aplicacion.

    Start only prepared images and verify the application.
    """

    try:
        ensure_required_images(allow_build=False)
    except PreparationError as exc:
        raise StartupError(str(exc)) from exc
    verified_image_summary(fingerprint)
    validate_port_before_start()
    token = secrets.token_urlsafe(24)
    runtime_identity = {
        "VINOVA_SOURCE_REVISION": revision,
        "VINOVA_SOURCE_FINGERPRINT": fingerprint,
        "VINOVA_STARTUP_TOKEN": token,
    }
    run(
        [
            "docker",
            "compose",
            "up",
            "--detach",
            "--no-build",
            "--pull",
            "never",
            "--remove-orphans",
        ],
        extra_env=runtime_identity,
    )
    container_id = compose_web_container_id()
    verify_port_owner(container_id)
    wait_for_application(timeout_seconds, token=token, revision=revision, fingerprint=fingerprint)
    verify_static_probe(token)
    run(["docker", "compose", "ps"])

    print("\n[LISTO] VINOVA PRO esta en ejecucion.")
    print(f"Aplicacion: {APPLICATION_URL}")
    print(f"Correo local: {MAILPIT_URL}")
    if open_browser:
        webbrowser.open(APPLICATION_URL, new=2)


def parse_args() -> argparse.Namespace:
    """Expone operaciones cotidianas sin scripts adicionales.

    Expose daily operations without additional scripts.
    """

    parser = argparse.ArgumentParser(description="Inicia el entorno local preparado de VINOVA PRO.")
    parser.add_argument(
        "--no-abrir",
        action="store_true",
        help="No abrir automaticamente la aplicacion en el navegador.",
    )
    parser.add_argument(
        "--espera",
        type=int,
        default=180,
        metavar="SEGUNDOS",
        help="Tiempo maximo de espera del endpoint de salud (predeterminado: 180).",
    )
    parser.add_argument(
        "--estado",
        action="store_true",
        help="Mostrar el estado actual sin iniciar servicios.",
    )
    parser.add_argument(
        "--detener",
        action="store_true",
        help="Detener los servicios conservando datos y volumenes.",
    )
    parser.add_argument(
        "--permitir-cambios-locales",
        action="store_true",
        help="Iniciar conscientemente una copia estable modificada; la huella de contenido sigue siendo obligatoria.",
    )
    parser.add_argument(
        "--sin-remoto",
        action="store_true",
        help="Omitir la consulta de origin cuando se trabaja sin red; muestra una advertencia visible.",
    )
    return parser.parse_args()


def main() -> int:
    """Valida el entorno y ejecuta la operacion solicitada.

    Validate the environment and execute the requested operation.
    """

    args = parse_args()
    if args.espera < 1:
        print("[ERROR] --espera debe ser mayor que cero.", file=sys.stderr)
        return 2

    print("VINOVA PRO - iniciador local")
    print(f"Proyecto: {PROJECT_ROOT}")

    try:
        validate_preparation()
        if args.detener:
            run(["docker", "compose", "stop"])
            print("\n[LISTO] VINOVA fue detenido sin borrar datos.")
        else:
            revision, dirty = git_source_identity(
                allow_dirty=args.permitir_cambios_locales,
                skip_remote=args.sin_remoto,
            )
            fingerprint = web_source_fingerprint()
            if revision == "archive":
                revision = f"archive-{fingerprint[:16]}"
            elif dirty:
                revision = f"{revision}-dirty-{fingerprint[:12]}"
            print(f"[INFO] Fuente efectiva: {revision}; huella: {fingerprint}.")
        if args.estado:
            run(["docker", "compose", "ps"])
            validate_port_before_start()
        elif not args.detener:
            start_application(
                args.espera,
                open_browser=not args.no_abrir,
                revision=revision,
                fingerprint=fingerprint,
            )
    except (StartupError, OSError) as exc:
        print(f"\n[ERROR] {exc}", file=sys.stderr)
        print("Si es la primera vez, ejecute 'python descargar.py'.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
