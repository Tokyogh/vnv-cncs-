# -*- coding: utf-8 -*-
"""ES: Genera los assets del Release portable a partir de un paquete de build_portable.py.

EN: Generates the portable Release assets from a build_portable.py package.

Produce en dist/portable-release-<sha8>/ / Produces in dist/portable-release-<sha8>/:
- vinova-portable-data-<sha8>.zip: .env, manifiesto, base (pg_dump), roles, storage privado, multimedia,
  evidencia, fuente e instalador. Rutas relativas SIN prefijo «./» (el instalador antiguo las rechazaba).
  Paths are relative WITHOUT a «./» prefix (the old installer rejected them).
- vinova-portable-media-<sha8>-N.zip solo si la multimedia no cabe bajo el límite de 2 GiB de GitHub.
- vinova-images.tar (enlace físico o copia).
- release-assets.json (también en portable/) con revisión, URL, tamaño y SHA-256 de cada asset.

Uso / Usage:
  python scripts/portable/build_data_zip.py --package dist/VINOVA-PORTABLE-FULL-<sha8>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import zipfile

ROOT = Path(__file__).resolve().parents[2]
REPOSITORY = "Tokyogh/vnv-cncs-"
DESCRIPTOR = ROOT / "portable" / "release-assets.json"
# ES: GitHub admite assets < 2 GiB; se deja margen. EN: GitHub accepts assets < 2 GiB; keep a margin.
ASSET_LIMIT = 2 * 2**30 - 64 * 2**20
EXCLUDED_NAMES = {".env.runtime", ".vinova-portable-state.json", "release-assets.json"}
EXCLUDED_TOP = {"logs"}
IMAGE_ARCHIVE = "vinova-images.tar"


def sha256(path: Path) -> str:
    """ES: SHA-256 por bloques. EN: Chunked SHA-256."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 2**20), b""):
            digest.update(block)
    return digest.hexdigest()


def git(*arguments: str) -> str:
    """ES: Consulta Git. EN: Queries Git."""
    return subprocess.run(["git", *arguments], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def package_files(package: Path) -> list[tuple[str, Path]]:
    """ES: Archivos a publicar con su nombre POSIX relativo. EN: Files to publish with their relative POSIX name."""

    selected: list[tuple[str, Path]] = []
    for path in sorted(package.rglob("*")):
        relative = path.relative_to(package)
        if not path.is_file() or path.is_symlink():
            continue
        if relative.parts[0] in EXCLUDED_TOP or path.name in EXCLUDED_NAMES:
            continue
        if path.name == IMAGE_ARCHIVE or path.name.startswith(f"{IMAGE_ARCHIVE}.part") or path.suffix in {".descarga", ".part"}:
            continue
        selected.append((relative.as_posix(), path))
    return selected


def empty_directories(package: Path) -> list[str]:
    """ES: Carpetas vacías que el paquete espera (database, requisitos...). EN: Empty folders the package expects."""

    names = []
    for path in sorted(package.rglob("*")):
        relative = path.relative_to(package)
        if path.is_dir() and relative.parts[0] not in EXCLUDED_TOP and not any(path.iterdir()):
            names.append(relative.as_posix() + "/")
    return names


def write_zip(target: Path, entries: list[tuple[str, Path]], directories: list[str], stamp: tuple[int, ...]) -> None:
    """ES: ZIP determinista (orden y fecha fijos), manifest.json al final. EN: Deterministic ZIP, manifest.json last."""

    entries = sorted(entries, key=lambda item: (item[0] == "manifest.json", item[0]))
    partial = target.with_name(target.name + ".tmp")
    with zipfile.ZipFile(partial, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as bundle:
        for name in directories:
            info = zipfile.ZipInfo(name, date_time=stamp)
            info.external_attr = (0o40755 << 16) | 0x10
            bundle.writestr(info, b"")
        for name, path in entries:
            info = zipfile.ZipInfo(name, date_time=stamp)
            info.compress_type = zipfile.ZIP_STORED if path.suffix in {".zip", ".dump", ".tar", ".glb", ".avif", ".webp", ".png", ".jpg", ".jpeg"} else zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            with path.open("rb") as source, bundle.open(info, "w", force_zip64=True) as output:
                shutil.copyfileobj(source, output, length=8 * 2**20)
    partial.replace(target)


def validate_zip(target: Path) -> int:
    """ES: Comprueba rutas seguras, sin «./», y CRC de cada entrada. EN: Checks safe paths, no «./», and CRCs."""

    with zipfile.ZipFile(target) as bundle:
        for info in bundle.infolist():
            name = info.filename
            parts = name.rstrip("/").split("/")
            if name.startswith(("./", "/")) or ".." in parts or "." in parts or any(":" in part for part in parts) or "\\" in name:
                raise RuntimeError(f"Ruta no permitida en {target.name}: {name}")
        broken = bundle.testzip()
        if broken:
            raise RuntimeError(f"CRC inválido en {target.name}: {broken}")
        count = len(bundle.infolist())
    if target.stat().st_size >= ASSET_LIMIT:
        raise RuntimeError(f"{target.name} supera el límite de GitHub (2 GiB).")
    return count


def split_media(entries: list[tuple[str, Path]]) -> tuple[list[tuple[str, Path]], list[list[tuple[str, Path]]]]:
    """ES: Si todo no cabe en un asset, separa storage/media en lotes < 2 GiB. EN: Splits media into < 2 GiB batches."""

    total = sum(path.stat().st_size for _, path in entries)
    if total < ASSET_LIMIT:
        return entries, []
    media = [item for item in entries if item[0].startswith("storage/media/")]
    data = [item for item in entries if not item[0].startswith("storage/media/")]
    if sum(path.stat().st_size for _, path in data) >= ASSET_LIMIT:
        raise RuntimeError("Los datos sin multimedia superan 2 GiB; revise el contenido del paquete.")
    batches: list[list[tuple[str, Path]]] = [[]]
    size = 0
    for name, path in media:
        file_size = path.stat().st_size
        if file_size >= ASSET_LIMIT:
            raise RuntimeError(f"Un solo archivo multimedia supera 2 GiB: {name}")
        if size + file_size >= ASSET_LIMIT and batches[-1]:
            batches.append([])
            size = 0
        batches[-1].append((name, path))
        size += file_size
    return data, batches


def link_or_copy(source: Path, target: Path) -> None:
    """ES: Enlace físico o copia. EN: Hard link or copy."""
    if target.exists() and target.stat().st_size == source.stat().st_size and sha256(target) == sha256(source):
        return
    target.unlink(missing_ok=True)
    try:
        os.link(source, target)
    except OSError:
        shutil.copy2(source, target)


def main() -> int:
    """ES: Construye y valida los assets y el descriptor. EN: Builds and validates assets and descriptor."""

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--package", type=Path, required=True, help="carpeta generada por build_portable.py")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--revision", type=int, default=None, help="release_revision (por defecto: actual + 1)")
    args = parser.parse_args()

    package = args.package.resolve()
    manifest = json.loads((package / "manifest.json").read_text(encoding="utf-8"))
    commit = str(manifest["source_commit"])
    head = git("rev-parse", "HEAD")
    if head != commit:
        raise RuntimeError(f"El paquete es de {commit[:12]} pero HEAD es {head[:12]}: regenere el paquete para este commit.")
    for required in (".env", "manifest.json", "instalador.py", "docker-compose.yml", IMAGE_ARCHIVE, "database/vinova.dump"):
        if not (package / required).is_file():
            raise RuntimeError(f"El paquete no contiene {required}.")
    image_entry = next((image for image in manifest.get("images", []) if image), None)
    if not image_entry or manifest["files"].get(IMAGE_ARCHIVE) != sha256(package / IMAGE_ARCHIVE):
        raise RuntimeError("vinova-images.tar no coincide con el manifiesto.")

    short = commit[:8]
    output = (args.output or ROOT / "dist" / f"portable-release-{short}").resolve()
    output.mkdir(parents=True, exist_ok=True)
    commit_time = int(git("show", "-s", "--format=%ct", commit))
    stamp = time.gmtime(max(commit_time, 315532800))[:6]

    entries = package_files(package)
    data_entries, media_batches = split_media(entries)
    tag = f"vinova-portable-{short}"
    base_url = f"https://github.com/{REPOSITORY}/releases/download/{tag}"
    assets: list[dict[str, object]] = []

    tar_target = output / IMAGE_ARCHIVE
    link_or_copy(package / IMAGE_ARCHIVE, tar_target)
    if tar_target.stat().st_size >= ASSET_LIMIT:
        raise RuntimeError("vinova-images.tar supera 2 GiB; divídalo antes de publicar.")
    assets.append({"kind": "image_tar", "name": IMAGE_ARCHIVE})

    for index, batch in enumerate(media_batches, start=1):
        name = f"vinova-portable-media-{short}-{index}.zip"
        write_zip(output / name, batch, [], stamp)
        print(f"[release] {name}: {validate_zip(output / name)} entradas")
        assets.append({"kind": "media_zip", "name": name})

    data_name = f"vinova-portable-data-{short}.zip"
    write_zip(output / data_name, data_entries, empty_directories(package), stamp)
    print(f"[release] {data_name}: {validate_zip(output / data_name)} entradas (sin prefijo ./)")
    assets.append({"kind": "data_zip", "name": data_name})

    for asset in assets:
        path = output / str(asset["name"])
        asset.update({"url": f"{base_url}/{asset['name']}", "bytes": path.stat().st_size, "sha256": sha256(path)})

    previous = 0
    if DESCRIPTOR.is_file():
        previous = int(json.loads(DESCRIPTOR.read_text(encoding="utf-8")).get("release_revision") or 0)
    revision = args.revision or previous + 1
    if revision <= previous and args.revision is None:
        raise RuntimeError("La revisión debe ser mayor que la publicada.")
    descriptor = {
        "schema_version": 2,
        "release_revision": revision,
        "repository": REPOSITORY,
        "tag": tag,
        "version": manifest.get("version"),
        "source_commit": commit,
        "assets": assets,
    }
    rendered = json.dumps(descriptor, ensure_ascii=False, indent=2) + "\n"
    (output / "release-assets.json").write_text(rendered, encoding="utf-8")
    DESCRIPTOR.write_text(rendered, encoding="utf-8")
    # ES: La carpeta del paquete (copia por USB) lleva el mismo descriptor; está fuera del manifiesto y del ZIP.
    # EN: The package folder (USB copy) carries the same descriptor; it is outside the manifest and the ZIP.
    (package / "release-assets.json").write_text(rendered, encoding="utf-8")
    print(f"[release] Descriptor revisión {revision} → portable/release-assets.json")
    for asset in assets:
        print(f"[release]   {asset['kind']:<10} {asset['name']}  {int(asset['bytes']) / 2**20:,.1f} MiB  {asset['sha256'][:16]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
