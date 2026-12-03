#!/usr/bin/env python3
"""Prepara una PC nueva para ejecutar VINOVA PRO con Docker Compose.

Prepare a new computer to run VINOVA PRO with Docker Compose.

El flujo crea una configuracion local segura, obtiene las imagenes, construye
el runtime y deja la base de datos con migraciones y catalogos indispensables.
No crea datos demostrativos ni activa integraciones opcionales.
"""

from __future__ import annotations

import argparse
import os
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
WINDOWS_DOCKER_DESKTOP = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Docker" / "Docker" / "Docker Desktop.exe"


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


def download_and_build() -> None:
    """Descarga imagenes fijadas y construye todos los servicios necesarios.

    Download pinned images and build all required services.
    """

    run(["docker", "compose", "pull", "mailpit"])
    # ES: El Dockerfile exige hashes; el lock productivo es el runtime reproducible.
    # EN: The Dockerfile requires hashes; the production lock is the reproducible runtime.
    run(
        [
            "docker",
            "compose",
            "build",
            "--pull",
            "--build-arg",
            f"REQUIREMENTS_FILE={RUNTIME_REQUIREMENTS}",
        ]
    )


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
        initially_running = running_container_ids()
        download_and_build()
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
