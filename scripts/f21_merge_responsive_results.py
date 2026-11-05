#!/usr/bin/env python3
"""ES: Incorpora resultados E2E F21 en la matriz responsive versionada.

EN: Merges F21 E2E results into the versioned responsive matrix.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path


DEFAULT_MATRIX = Path("docs/capturas-responsive/matriz-cobertura.csv")
DEFAULT_SUMMARY = Path("docs/capturas-responsive/RESULTADOS_EJECUCION.md")


def _justification(record: dict[str, object]) -> str:
    """ES: Resume evidencia sin publicar rutas privadas. EN: Summarizes evidence without private paths."""

    result = str(record["result"])
    issues = [str(issue).replace("\n", " ") for issue in record.get("issues", [])]
    if result == "PASS":
        return "Chromium QA: HTTP 200; sin overflow, controles sin etiqueta ni objetivos táctiles menores de 24 px."
    if result == "BLOCKED" and issues:
        return "Captura generada; revisión manual pendiente: " + " | ".join(issues)
    if result == "BLOCKED":
        return f"Gate o precondición esperada en QA (HTTP {record['http_status']})."
    if result == "NOT_APPLICABLE":
        return "La navegación redirigió o no produjo una pantalla independiente en esta precondición."
    return "Fallo reproducido en Chromium QA: " + (" | ".join(issues) or f"HTTP {record['http_status']}")


def merge_results(execution_path: Path, matrix_path: Path, summary_path: Path) -> None:
    """ES: Actualiza filas coincidentes y escribe resumen. EN: Updates matching rows and writes a summary."""

    payload = json.loads(execution_path.read_text(encoding="utf-8"))
    records = payload["records"]
    by_key = {(str(item["id"]), str(item["viewport"])): item for item in records}

    with matrix_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = list(reader.fieldnames or ())
        rows = list(reader)

    matched = 0
    for row in rows:
        record = by_key.get((row["id"], row["viewport"]))
        if record is None:
            continue
        matched += 1
        row["result"] = str(record["result"])
        row["justification"] = _justification(record)
        capture = str(record.get("capture", ""))
        row["capture"] = f"evidence://responsive-f21/{capture}" if capture else ""

    if matched != len(records):
        raise SystemExit(f"La matriz solo reconoció {matched} de {len(records)} resultados.")

    with matrix_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    results = Counter(str(item["result"]) for item in records)
    routes = {str(item["route"]) for item in records}
    captures = sum(bool(item.get("capture")) for item in records)
    summary = [
        "# Resultados de ejecución responsive F21",
        "",
        "La evidencia completa permanece fuera de Git en `private/qa_reports/`.",
        "",
        f"- registros ejecutados: **{len(records)}**;",
        f"- rutas únicas navegadas: **{len(routes)}**;",
        f"- capturas reales: **{captures}**;",
        "- resultados: " + ", ".join(f"{key}={value}" for key, value in sorted(results.items())) + ".",
        "",
        "`BLOCKED` conserva gates esperados y revisiones manuales; no equivale a aprobación.",
        "",
    ]
    summary_path.write_text("\n".join(summary), encoding="utf-8")


def main() -> None:
    """ES: Procesa argumentos reproducibles. EN: Processes reproducible arguments."""

    parser = argparse.ArgumentParser()
    parser.add_argument("execution", type=Path)
    parser.add_argument("--matrix", type=Path, default=DEFAULT_MATRIX)
    parser.add_argument("--summary", type=Path, default=DEFAULT_SUMMARY)
    args = parser.parse_args()
    merge_results(args.execution, args.matrix, args.summary)


if __name__ == "__main__":
    main()
