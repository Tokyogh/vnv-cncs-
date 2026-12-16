#!/usr/bin/env python3
"""ES: Deja http://127.0.0.1:8088 (VINOVA Portable) sirviendo el código actual de esta carpeta.

EN: Makes http://127.0.0.1:8088 (VINOVA Portable) serve the current code of this folder.

Pasos / Steps:
1. Docker listo (lo arranca si está apagado) y puerto 8088 de ESTA carpeta (si otra lo ocupa, se detiene).
2. Identidad: commit + cambios locales sin commit.
3. Si cambió la huella de la imagen web: respaldo pg_dump y reconstrucción SOLO de la imagen web.
4. Versión de estáticos nueva (evita la caché del navegador).
5. Recrea app_init (migraciones), web, celery_worker, celery_beat y nginx con --no-build --pull never.
6. Comprueba por HTTP que lo servido es este commit, esta huella y estos estáticos.
Nunca borra volúmenes, imágenes, respaldos ni la base de datos. Never deletes volumes, images, backups or data.
"""

from __future__ import annotations

import argparse
import hashlib
import logging
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PORTABLE = ROOT / "portable"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(PORTABLE))

import instalador as inst  # noqa: E402
from descargar import build_fingerprint  # noqa: E402
from scripts.portable import build_portable as bp  # noqa: E402

PROJECT = inst.DEFAULT_PROJECT
PORT = inst.DEFAULT_HTTP_PORT
BACKUP_DIR = PORTABLE / "backups"
STATIC_PROBE = ROOT / "static" / "js" / "vinova.js"


def git(*arguments: str) -> subprocess.CompletedProcess[str]:
    """ES: Consulta Git sin modificar nada. EN: Queries Git without changing anything."""

    try:
        return subprocess.run(
            ["git", *arguments], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False
        )
    except FileNotFoundError:
        return subprocess.CompletedProcess(["git"], 127, "", "git no instalado")


def source_identity() -> tuple[str, str, list[str]]:
    """ES: Commit, rama y archivos con cambios locales. EN: Commit, branch and locally changed files."""

    head = git("rev-parse", "HEAD")
    if head.returncode:
        return "sin-git", "", []
    branch = git("branch", "--show-current").stdout.strip() or "HEAD separado"
    dirty = [line[3:] for line in git("status", "--porcelain=v1", "--untracked-files=all").stdout.splitlines() if line.strip()]
    return head.stdout.strip(), branch, dirty


def web_build_definition() -> dict[str, object]:
    """ES: Mismo contexto y argumentos que el generador portable. EN: Same context and args as the portable builder."""

    for service, _tag, build in bp.portable_build_definitions():
        if service == "web":
            return build
    raise inst.InstallError("No se encontró la definición de build web.")


def image_labels(reference: str) -> dict[str, str]:
    """ES: Etiquetas OCI de una imagen local. EN: OCI labels of a local image."""

    probe = inst.run(["docker", "image", "inspect", reference, "--format", "{{json .Config.Labels}}"], check=False, capture=True)
    if probe.returncode:
        return {}
    import json

    try:
        return json.loads(probe.stdout.strip() or "{}") or {}
    except json.JSONDecodeError:
        return {}


def backup_database(env: dict[str, str]) -> Path:
    """ES: pg_dump completo (formato custom) antes de migrar; se valida con pg_restore --list.

    EN: Full pg_dump (custom format) before migrating; validated with pg_restore --list.
    """

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    target = BACKUP_DIR / f"vinova-pre-actualizar-{time.strftime('%Y%m%d-%H%M%S')}.dump"
    base = [
        "docker", "compose", "--ansi", "never", "--project-name", PROJECT,
        "--env-file", str(inst.RUNTIME_ENV_FILE), "-f", str(inst.COMPOSE_FILE), "exec", "-T", "db",
    ]
    logging.info("Respaldo previo de la base: %s", target.relative_to(ROOT))
    with target.open("wb") as stream:
        dump = subprocess.run(
            [*base, "pg_dump", "-U", env["POSTGRES_USER"], "-d", env["POSTGRES_DB"], "--format=custom", "--no-owner", "--no-acl"],
            cwd=PORTABLE, stdout=stream, stderr=subprocess.PIPE, check=False,
        )
    if dump.returncode or target.stat().st_size == 0:
        target.unlink(missing_ok=True)  # ES: Archivo incompleto recién creado. EN: Incomplete file just created.
        raise inst.InstallError(f"pg_dump falló; no se cambió nada: {dump.stderr.decode('utf-8', 'replace')[-600:]}")
    with target.open("rb") as stream:
        listing = subprocess.run([*base, "pg_restore", "--list"], cwd=PORTABLE, stdin=stream, capture_output=True, check=False)
    if listing.returncode:
        raise inst.InstallError(f"El respaldo {target.name} no es legible por pg_restore; no se continúa.")
    logging.info("Respaldo verificado: %.2f MiB.", target.stat().st_size / 2**20)
    return target


def build_web_image(fingerprint: str, head: str) -> None:
    """ES: Reconstruye solo la imagen web con la huella actual. EN: Rebuilds only the web image with the current fingerprint."""

    build = web_build_definition()
    requirements = (build.get("args") or {}).get("REQUIREMENTS_FILE", "production.lock")
    logging.info("Reconstruyendo la imagen web (solo cambia lo modificado; puede tardar unos minutos)...")
    inst.run([
        "docker", "build", "--progress", "plain",
        "--build-arg", f"VINOVA_BUILD_FINGERPRINT={fingerprint}",
        "--build-arg", f"VCS_REF={head}",
        "--build-arg", f"BUILD_DATE={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}",
        "--build-arg", f"VINOVA_BUILD_VERSION={bp.RELEASE_VERSION}-local",
        "--build-arg", f"VINOVA_BUILD_REPOSITORY={bp.REPOSITORY_URL}",
        "--build-arg", f"REQUIREMENTS_FILE={requirements}",
        "-t", inst.APP_IMAGE, str(build["context"]),
    ])
    if image_labels(inst.APP_IMAGE).get("io.vinova.build.fingerprint") != fingerprint:
        raise inst.InstallError("La imagen reconstruida no conserva la huella esperada.")


def fetch(url: str, headers: dict[str, str] | None = None) -> bytes:
    """ES: GET simple sin caché. EN: Simple uncached GET."""

    from urllib.request import Request

    request = Request(url, headers={"User-Agent": "VINOVA-Actualizar/1.0", "Cache-Control": "no-cache", **(headers or {})})
    # ES: Sin proxy: siempre es 127.0.0.1. EN: No proxy: always 127.0.0.1.
    with inst.LOCAL_OPENER.open(request, timeout=15) as response:
        return response.read()


def verify_served(env: dict[str, str], *, revision: str, fingerprint: str, static_version: str) -> list[str]:
    """ES: Comprueba commit, huella, estáticos y versión de caché servidos. EN: Verifies served commit, fingerprint, statics."""

    base = f"http://127.0.0.1:{PORT}"
    findings: list[str] = []
    status, payload = inst.http_json(f"{base}/health/live/", headers={"X-Vinova-Startup-Token": env["VINOVA_STARTUP_TOKEN"]})
    if status != 200 or payload.get("revision") != revision or payload.get("fingerprint") != fingerprint:
        raise inst.InstallError(
            f"8088 no sirve la versión esperada (revisión={payload.get('revision')}, huella={str(payload.get('fingerprint'))[:12]})."
        )
    findings.append(f"Revisión servida: {revision}")
    findings.append(f"Huella de imagen servida: {fingerprint[:12]}")
    if STATIC_PROBE.is_file():
        served = fetch(f"{base}/static/js/vinova.js?v={static_version}")
        if hashlib.sha256(served).digest() != hashlib.sha256(STATIC_PROBE.read_bytes()).digest():
            raise inst.InstallError("Los estáticos servidos (static/js/vinova.js) no coinciden con los de esta carpeta.")
        findings.append("Estáticos servidos = estáticos de la carpeta (static/js/vinova.js).")
    for path in ("/accounts/login/", "/"):
        try:
            html = fetch(base + path).decode("utf-8", "replace")
        except OSError:
            continue
        if f"v={static_version}" in html:
            findings.append(f"Versión de caché en las páginas: ?v={static_version}")
            break
    else:
        findings.append(f"Aviso: no se encontró ?v={static_version} en / ni en /accounts/login/ (revise manualmente).")
    return findings


def main() -> int:
    """ES: Orquesta la actualización de 8088. EN: Orchestrates the 8088 update."""

    parser = argparse.ArgumentParser(description="Actualiza VINOVA Portable (8088) con el código de esta carpeta.")
    parser.add_argument("--sin-respaldo", action="store_true", help="No hacer pg_dump aunque cambie la imagen (no recomendado).")
    args = parser.parse_args()
    log_path = inst.setup_logging()
    logging.info("Registro: %s", log_path)
    try:
        state = inst.load_state()
        if not state.get("installed") or not inst.RUNTIME_ENV_FILE.is_file():
            raise inst.InstallError("VINOVA Portable no está instalado en esta carpeta. Ejecute primero portable\\INSTALAR-VINOVA.bat.")
        inst.ensure_docker_running()
        inst.ensure_http_port(PROJECT, PORT)

        head, branch, dirty = source_identity()
        logging.info("Commit: %s (%s)", head[:12], branch)
        if dirty:
            logging.info("+ %s cambio(s) local(es) sin commit: %s%s", len(dirty), ", ".join(dirty[:15]), " ..." if len(dirty) > 15 else "")
        else:
            logging.info("Sin cambios locales: se sirve exactamente el commit.")

        fingerprint = build_fingerprint(web_build_definition())
        current = image_labels(inst.APP_IMAGE).get("io.vinova.build.fingerprint")
        image_changed = current != fingerprint
        logging.info("Huella web actual: %s · imagen en uso: %s", fingerprint[:12], (current or "ninguna")[:12])

        env = inst.configure_ports(state, inst.load_env(), project=PROJECT, http_port=PORT)
        inst.compose(PROJECT, "up", "-d", "--no-build", "--pull", "never", "db", "redis", "mailpit")
        inst.wait_service(PROJECT, "db")
        first_run = not state.get("local_build")
        if (image_changed or first_run) and not args.sin_respaldo:
            state["last_update_backup"] = backup_database(env).name
            inst.save_state(state)
        if image_changed:
            build_web_image(fingerprint, head)
        else:
            logging.info("La imagen web ya corresponde al código actual; no se reconstruye.")

        revision = head if not dirty else f"{head}+cambios-locales-{fingerprint[:12]}"
        static_version = f"{bp.RELEASE_VERSION}-{fingerprint[:12]}"
        state["local_build"] = {
            "image_id": inst.image_id_of(inst.APP_IMAGE),
            "fingerprint": fingerprint,
            "revision": revision,
            "static_version": static_version,
            "local_changes": len(dirty),
            "built_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }
        inst.save_state(state)
        inst.set_runtime_identity(env, {}, state)

        inst.bring_up_dependencies(PROJECT, env)
        inst.run_app_init(PROJECT)
        inst.compose(PROJECT, "up", "-d", "--no-build", "--pull", "never", "--force-recreate", "--no-deps",
                     "web", "celery_worker", "celery_beat")
        for service in ("web", "celery_worker", "celery_beat"):
            inst.wait_service(PROJECT, service, timeout=300)
        # ES: Nginx resuelve «web» al arrancar y Docker Desktop puede conservar reenvíos de puerto viejos tras
        # reiniciarse: se recrean nginx y mailpit para que 8088/8026 apunten a los contenedores actuales.
        # EN: Nginx resolves «web» at startup and Docker Desktop may keep stale port forwards after a restart:
        # recreate nginx and mailpit so 8088/8026 point to the current containers.
        inst.recreate_edge(PROJECT)
        inst.wait_http(PORT, env=env)

        findings = verify_served(env, revision=revision, fingerprint=fingerprint, static_version=static_version)
        logging.info("=" * 60)
        logging.info("8088 actualizado: http://127.0.0.1:%s/", PORT)
        for line in findings:
            logging.info("  %s", line)
        logging.info("  Commit + cambios locales: %s%s", head[:12], f" + {len(dirty)} archivo(s)" if dirty else " (limpio)")
        if state.get("last_update_backup"):
            logging.info("  Último respaldo previo: portable\\backups\\%s", state["last_update_backup"])
        logging.info("Si el navegador muestra algo viejo, recargue con Ctrl+F5.")
        return 0
    except KeyboardInterrupt:
        logging.error("Interrumpido. Vuelva a ejecutar ACTUALIZAR.bat: continúa sin perder datos.")
        return 130
    except (inst.InstallError, OSError, subprocess.SubprocessError) as error:
        logging.error("%s", error)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
