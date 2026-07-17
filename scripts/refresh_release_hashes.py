#!/usr/bin/env python3
"""Regenera RELEASE-MANIFEST.json y SHA256SUMS.txt para la entrega."""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
MANIFEST_PATH = ROOT / "RELEASE-MANIFEST.json"
CHECKSUM_PATH = ROOT / "SHA256SUMS.txt"
MANIFEST_EXCLUSIONS = {
    "RELEASE-MANIFEST.json",
    "SHA256SUMS.txt",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    from scripts.build_release_zip import iter_source_files

    if not MANIFEST_PATH.is_file():
        raise SystemExit(
            "No se encontró RELEASE-MANIFEST.json en la raíz del proyecto."
        )

    dummy_output = ROOT.parent / "__vinova_refresh_dummy__.zip"
    files = sorted(
        iter_source_files(ROOT, dummy_output),
        key=lambda path: path.relative_to(ROOT).as_posix(),
    )

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest["generated_at"] = datetime.now(
        ZoneInfo("America/Guayaquil")
    ).isoformat(timespec="seconds")
    manifest_entries = [
        {
            "path": path.relative_to(ROOT).as_posix(),
            "size": path.stat().st_size,
            "sha256": sha256_file(path),
        }
        for path in files
        if path.relative_to(ROOT).as_posix() not in MANIFEST_EXCLUSIONS
    ]
    manifest["files"] = manifest_entries
    manifest["checksums"] = {
        entry["path"]: entry["sha256"] for entry in manifest_entries
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    checksum_files = [
        path
        for path in files
        if path.relative_to(ROOT).as_posix() != "SHA256SUMS.txt"
    ]
    checksum_lines = [
        f"{sha256_file(path)}  {path.relative_to(ROOT).as_posix()}"
        for path in checksum_files
    ]
    CHECKSUM_PATH.write_text(
        "\n".join(checksum_lines) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    print(f"Manifest actualizado: {len(manifest['files'])} archivos.")
    print(f"SHA256SUMS actualizado: {len(checksum_lines)} entradas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
