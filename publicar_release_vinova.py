#!/usr/bin/env python3
"""ES: Publica la Release portable descrita en portable/release-assets.json y carga sus assets.

EN: Publishes the portable Release described in portable/release-assets.json and uploads its assets.
"""

from __future__ import annotations

import getpass
import hashlib
import http.client
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OWNER, REPO = "Tokyogh", "vnv-cncs-"
DESCRIPTOR = json.loads((ROOT / "portable" / "release-assets.json").read_text(encoding="utf-8"))
TAG = str(DESCRIPTOR["tag"])
SOURCE_COMMIT = str(DESCRIPTOR["source_commit"])
DIST_ROOT = ROOT / "dist" / f"portable-release-{SOURCE_COMMIT[:8]}"
VERSION = str(DESCRIPTOR.get("version") or "2.0.2-lite-pro").split("-", 1)[0]
RELEASE_NAME = f"VINOVA Portable {VERSION} Lite Pro"
RELEASE_BODY = (
    f"VINOVA Portable {VERSION} Lite Pro.\n\n"
    f"Imágenes y paquete portable construidos para el commit {SOURCE_COMMIT}.\n"
    "Incluye imágenes Docker y paquete de datos para instalación mediante BAT."
)
API = f"https://api.github.com/repos/{OWNER}/{REPO}"
ASSETS = [
    {
        "path": DIST_ROOT / str(asset["name"]),
        "name": str(asset["name"]),
        "size": int(asset["bytes"]),
        "sha256": str(asset["sha256"]),
    }
    for asset in DESCRIPTOR["assets"]
]


def fail(message: str) -> None:
    raise RuntimeError(message)


def git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=ROOT, text=True, capture_output=True, check=False
    )
    if result.returncode:
        fail(result.stderr.strip() or f"Falló git {' '.join(args)}")
    return result.stdout.strip()


def verify_remote_tag() -> None:
    lines = git(
        "ls-remote", "--tags", "origin",
        f"refs/tags/{TAG}", f"refs/tags/{TAG}^{{}}"
    ).splitlines()
    tag_sha = peeled_sha = None
    for line in lines:
        parts = line.split()
        if len(parts) != 2:
            continue
        if parts[1] == f"refs/tags/{TAG}^{{}}":
            peeled_sha = parts[0]
        elif parts[1] == f"refs/tags/{TAG}":
            tag_sha = parts[0]
    resolved = peeled_sha or tag_sha
    if resolved != SOURCE_COMMIT:
        fail(
            "La etiqueta remota no apunta al commit de construcción esperado.\n"
            f"Esperado: {SOURCE_COMMIT}\nEncontrado: {resolved or 'no encontrada'}"
        )


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_local_assets() -> None:
    print("Verificando archivos locales...")
    for asset in ASSETS:
        path = asset["path"]
        if not path.is_file():
            fail(f"No existe: {path}")
        if path.stat().st_size != asset["size"]:
            fail(f"Tamaño incorrecto: {path.name}")
        if asset["size"] >= 2 * 2**30:
            fail(f"{path.name} supera el límite de 2 GiB por asset de GitHub.")
        actual = file_hash(path)
        if actual.lower() != asset["sha256"]:
            fail(
                f"SHA-256 incorrecto para {path.name}\n"
                f"Esperado: {asset['sha256']}\nEncontrado: {actual}"
            )
        print(f"  OK {path.name} ({asset['size']:,} bytes)")


def token_from_git() -> str | None:
    try:
        result = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            cwd=ROOT, text=True, capture_output=True, check=False, timeout=20
        )
        if result.returncode == 0:
            for line in result.stdout.splitlines():
                if line.startswith("password=") and line.partition("=")[2].strip():
                    return line.partition("=")[2].strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def get_token() -> str:
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    token = token or token_from_git()
    if not token:
        token = getpass.getpass("Token GitHub con permisos de Releases (entrada oculta): ")
    if not token.strip():
        fail("No se obtuvo una credencial de GitHub.")
    return token.strip()


def api(token: str, method: str, endpoint: str, payload=None):
    url = endpoint if endpoint.startswith("https://") else API + endpoint
    data = None if payload is None else json.dumps(payload).encode()
    request = urllib.request.Request(url, data=data, method=method)
    request.add_header("Authorization", f"Bearer {token}")
    request.add_header("Accept", "application/vnd.github+json")
    request.add_header("X-GitHub-Api-Version", "2022-11-28")
    request.add_header("User-Agent", "VINOVA-Release-Publisher")
    if data is not None:
        request.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            raw = response.read()
            return response.status, json.loads(raw.decode()) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        if exc.code == 404:
            return 404, {}
        fail(f"GitHub API HTTP {exc.code}: {raw}")
    except urllib.error.URLError as exc:
        fail(f"No se pudo conectar con GitHub: {exc}")


def get_or_create_release(token: str) -> dict:
    status, release = api(token, "GET", f"/releases/tags/{TAG}")
    if status == 200:
        print(f"Release existente: {release.get('html_url')}")
        return release
    print("Creando Release como borrador...")
    _, release = api(token, "POST", "/releases", {
        "tag_name": TAG,
        "target_commitish": SOURCE_COMMIT,
        "name": RELEASE_NAME,
        "body": RELEASE_BODY,
        "draft": True,
        "prerelease": False,
    })
    return release


def upload_asset(token: str, release: dict, asset: dict) -> None:
    current = {item["name"]: item for item in release.get("assets", [])}
    existing = current.get(asset["name"])
    if existing:
        digest = (existing.get("digest") or "").lower().removeprefix("sha256:")
        if existing.get("size") == asset["size"] and digest == asset["sha256"]:
            print(f"  Ya cargado y verificado: {asset['name']}")
            return
        fail(
            f"El asset {asset['name']} ya existe pero no coincide exactamente. "
            "No se sobrescribió."
        )

    upload_url = release.get("upload_url", "").split("{", 1)[0]
    if not upload_url:
        fail("GitHub no devolvió la URL de carga de assets.")
    parsed = urllib.parse.urlsplit(upload_url)
    target = parsed.path + "?" + urllib.parse.urlencode({"name": asset["name"]})

    print(f"  Subiendo {asset['name']} ({asset['size']:,} bytes)...")
    connection = http.client.HTTPSConnection(parsed.netloc, timeout=180)
    try:
        connection.putrequest("POST", target)
        connection.putheader("Authorization", f"Bearer {token}")
        connection.putheader("Accept", "application/vnd.github+json")
        connection.putheader("Content-Type", "application/octet-stream")
        connection.putheader("Content-Length", str(asset["size"]))
        connection.putheader("User-Agent", "VINOVA-Release-Publisher")
        connection.endheaders()

        sent = 0
        with asset["path"].open("rb") as stream:
            while True:
                chunk = stream.read(8 * 1024 * 1024)
                if not chunk:
                    break
                connection.send(chunk)
                sent += len(chunk)
                print(f"\r    {sent * 100 // asset['size']:3d}%", end="", flush=True)
        print()

        response = connection.getresponse()
        raw = response.read()
        if response.status not in (200, 201):
            fail(
                f"Falló la carga de {asset['name']}: HTTP {response.status}: "
                f"{raw.decode('utf-8', errors='replace')}"
            )
        uploaded = json.loads(raw.decode())
        remote_digest = (uploaded.get("digest") or "").lower().removeprefix("sha256:")
        if uploaded.get("size") != asset["size"]:
            fail(f"GitHub informa tamaño incorrecto para {asset['name']}.")
        if remote_digest and remote_digest != asset["sha256"]:
            fail(f"GitHub informa SHA-256 incorrecto para {asset['name']}.")
        print(f"  Cargado: {uploaded.get('name')}")
    finally:
        connection.close()


def publish_release(token: str, release: dict) -> dict:
    release_id = release["id"]
    _, current = api(token, "GET", f"/releases/{release_id}")
    remote = {item["name"]: item for item in current.get("assets", [])}
    for asset in ASSETS:
        item = remote.get(asset["name"])
        if not item:
            fail(f"Falta el asset remoto {asset['name']}.")
        if item.get("size") != asset["size"]:
            fail(f"Tamaño remoto incorrecto para {asset['name']}.")
        digest = (item.get("digest") or "").lower().removeprefix("sha256:")
        if digest and digest != asset["sha256"]:
            fail(f"SHA-256 remoto incorrecto para {asset['name']}.")
    if current.get("draft"):
        print("Publicando Release...")
        _, current = api(token, "PATCH", f"/releases/{release_id}", {"draft": False})
    return current


def main() -> None:
    print(f"VINOVA Portable {VERSION} — Publicación automática\n")
    verify_remote_tag()
    verify_local_assets()
    token = get_token()
    release = get_or_create_release(token)

    for asset in ASSETS:
        upload_asset(token, release, asset)
        _, release = api(token, "GET", f"/releases/{release['id']}")

    release = publish_release(token, release)
    print("\nPUBLICACIÓN COMPLETADA")
    print(f"Release: {release.get('html_url')}")
    print(f"Tag: {release.get('tag_name')}")
    for asset in release.get("assets", []):
        if asset["name"] in {item["name"] for item in ASSETS}:
            print(f"  - {asset['name']} ({asset['size']:,} bytes)")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelado.")
        sys.exit(130)
    except Exception as exc:
        print(f"\nERROR: {exc}")
        sys.exit(1)
