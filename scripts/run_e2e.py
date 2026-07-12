#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

MODULE_BY_TEST = {
    "test_01": "Público y solicitudes",
    "test_02": "Autenticación y navegación",
    "test_03": "Vehículos",
    "test_04": "Clientes",
    "test_05": "Inventario",
    "test_06": "CRM, ventas y facturación",
    "test_07": "Documentos, reportes e importaciones",
    "test_08": "Privacidad, seguridad y continuidad",
    "test_09": "Roles y permisos",
    "test_10": "Responsive y accesibilidad",
}


def module_for(name: str) -> str:
    return next((module for prefix, module in MODULE_BY_TEST.items() if name.startswith(prefix)), "Otros")


def parse_junit(path: Path, browser: str) -> list[dict]:
    if not path.exists():
        return [{"browser": browser, "module": "Infraestructura E2E", "test": "junit", "status": "error", "message": "No se generó JUnit XML."}]
    root = ET.parse(path).getroot()
    results = []
    for case in root.iter("testcase"):
        name = case.attrib.get("name", "sin_nombre")
        status = "passed"
        message = ""
        if case.find("failure") is not None:
            status = "failed"
            message = (case.find("failure").attrib.get("message") or "")[:500]
        elif case.find("error") is not None:
            status = "error"
            message = (case.find("error").attrib.get("message") or "")[:500]
        elif case.find("skipped") is not None:
            status = "skipped"
            message = (case.find("skipped").attrib.get("message") or "")[:500]
        results.append(
            {
                "browser": browser,
                "module": module_for(name),
                "test": name,
                "status": status,
                "duration_seconds": float(case.attrib.get("time", 0) or 0),
                "message": message,
            }
        )
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Ejecuta recorridos E2E de Vinova Pro con Playwright.")
    parser.add_argument("--browsers", default="chromium", help="Lista separada por comas: chromium,firefox,webkit")
    parser.add_argument("--output", default="run/qa/e2e")
    parser.add_argument("--record-video", action="store_true")
    args = parser.parse_args()

    browsers = [item.strip() for item in args.browsers.split(",") if item.strip()]
    invalid = sorted(set(browsers) - {"chromium", "firefox", "webkit"})
    if invalid:
        parser.error(f"Navegadores no permitidos: {', '.join(invalid)}")

    root = Path(__file__).resolve().parent.parent
    output = (root / args.output).resolve()
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True, exist_ok=True)

    all_results: list[dict] = []
    commands = []
    return_code = 0
    started = time.monotonic()
    for browser in browsers:
        browser_dir = output / browser
        browser_dir.mkdir(parents=True, exist_ok=True)
        junit = browser_dir / "junit.xml"
        env = os.environ.copy()
        env.update(
            {
                "VINOVA_E2E_ACTIVE": "1",
                "VINOVA_E2E_BROWSER": browser,
                "VINOVA_E2E_ARTIFACT_ROOT": str(output),
                "VINOVA_E2E_RECORD_VIDEO": "True" if args.record_video else "False",
                "DJANGO_ALLOW_ASYNC_UNSAFE": "true",
            }
        )
        command = [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "tests/e2e/test_functional_flows.py",
            "--junitxml",
            str(junit),
        ]
        commands.append(command)
        process = subprocess.run(command, cwd=root, env=env, check=False)
        return_code = max(return_code, process.returncode)
        all_results.extend(parse_junit(junit, browser))

    matrix: dict[str, dict] = defaultdict(lambda: {"passed": 0, "failed": 0, "error": 0, "skipped": 0, "total": 0})
    for result in all_results:
        row = matrix[result["module"]]
        row[result["status"]] = row.get(result["status"], 0) + 1
        row["total"] += 1

    summary = {
        "schema_version": 1,
        "browsers": browsers,
        "duration_seconds": round(time.monotonic() - started, 3),
        "status": "passed" if return_code == 0 else "failed",
        "counts": {
            "passed": sum(item["status"] == "passed" for item in all_results),
            "failed": sum(item["status"] in {"failed", "error"} for item in all_results),
            "skipped": sum(item["status"] == "skipped" for item in all_results),
        },
        "module_matrix": dict(sorted(matrix.items())),
        "results": all_results,
        "commands": commands,
    }
    (output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": summary["status"], "counts": summary["counts"], "module_matrix": summary["module_matrix"]}, ensure_ascii=False, indent=2))
    return return_code


if __name__ == "__main__":
    raise SystemExit(main())
