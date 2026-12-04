#!/usr/bin/env python3
"""ES: Inicia el entorno local de VINOVA PRO ya preparado.

EN: Start an already prepared VINOVA PRO local environment.

El script no descarga ni reconstruye imagenes: arranca el stack existente,
comprueba su endpoint de salud y abre la aplicacion en el navegador.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

from descargar import PreparationError, ensure_required_images


PROJECT_ROOT = Path(__file__).resolve().parent
ENV_FILE = PROJECT_ROOT / ".env"
COMPOSE_FILE = PROJECT_ROOT / "docker-compose.yml"
APPLICATION_URL = "http://localhost:8000"
HEALTH_URL = "http://127.0.0.1:8000/health/live/"
MAILPIT_URL = "http://localhost:8025"


class StartupError(RuntimeError):
    """Representa un fallo controlado durante el arranque local.

    Represents a controlled failure during local startup.
    """


def run(command: list[str], *, check: bool = True, capture: bool = False) -> subprocess.CompletedProcess[str]:
    """Ejecuta Docker Compose desde la raiz oficial del proyecto.

    Run Docker Compose from the official project root.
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
        raise StartupError(f"No se encontro el comando: {command[0]}") from exc
    except subprocess.CalledProcessError as exc:
        raise StartupError(f"El comando fallo con codigo {exc.returncode}: {printable}") from exc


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


def health_is_ready() -> bool:
    """Consulta el endpoint publico de vida sin dependencias externas.

    Query the public liveness endpoint without external dependencies.
    """

    request = urllib.request.Request(HEALTH_URL, headers={"User-Agent": "VINOVA-local-launcher/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=3) as response:
            return 200 <= response.status < 300
    except (OSError, urllib.error.URLError):
        return False


def wait_for_application(timeout_seconds: int) -> None:
    """Espera la salud de Django y muestra diagnostico si no responde.

    Wait for Django health and show diagnostics when it does not respond.
    """

    deadline = time.monotonic() + timeout_seconds
    print(f"Esperando a VINOVA durante un maximo de {timeout_seconds} segundos...", flush=True)
    while time.monotonic() < deadline:
        if health_is_ready():
            print("[OK] VINOVA respondio correctamente.")
            return
        time.sleep(2)

    run(["docker", "compose", "ps"], check=False)
    run(["docker", "compose", "logs", "--tail", "80", "web"], check=False)
    raise StartupError("VINOVA no alcanzo el estado saludable. Revise el diagnostico anterior.")


def start_application(timeout_seconds: int, open_browser: bool) -> None:
    """Arranca solo imagenes ya preparadas y verifica la aplicacion.

    Start only prepared images and verify the application.
    """

    try:
        ensure_required_images(allow_build=False)
    except PreparationError as exc:
        raise StartupError(str(exc)) from exc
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
        ]
    )
    wait_for_application(timeout_seconds)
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
        if args.estado:
            run(["docker", "compose", "ps"])
        elif args.detener:
            run(["docker", "compose", "stop"])
            print("\n[LISTO] VINOVA fue detenido sin borrar datos.")
        else:
            start_application(args.espera, open_browser=not args.no_abrir)
    except (StartupError, OSError) as exc:
        print(f"\n[ERROR] {exc}", file=sys.stderr)
        print("Si es la primera vez, ejecute 'python descargar.py'.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
