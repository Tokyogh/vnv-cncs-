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

from playwright.sync_api import sync_playwright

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


def browser_preflight(browsers: list[str]) -> tuple[dict[str, str], dict[str, str]]:
    """Resolve installed browser executables before running the functional suite."""

    resolved: dict[str, str] = {}
    missing: dict[str, str] = {}
    try:
        with sync_playwright() as playwright:
            for browser in browsers:
                explicit = os.getenv(f"VINOVA_E2E_{browser.upper()}_EXECUTABLE_PATH", "").strip()
                if not explicit and len(browsers) == 1:
                    explicit = os.getenv("VINOVA_E2E_EXECUTABLE_PATH", "").strip()
                executable = Path(explicit) if explicit else Path(getattr(playwright, browser).executable_path)
                if executable.is_file():
                    resolved[browser] = str(executable.resolve())
                else:
                    missing[browser] = str(executable)
    except Exception as exc:  # pragma: no cover - defensive infrastructure guard
        missing["playwright"] = f"{type(exc).__name__}: {exc}"
    return resolved, missing


def write_infrastructure_failure(output: Path, browsers: list[str], missing: dict[str, str], started: float) -> int:
    message = "Playwright no encontró los navegadores instalados: " + ", ".join(
        f"{name}={path}" for name, path in sorted(missing.items())
    )
    results = [
        {
            "browser": browser,
            "module": "Infraestructura E2E",
            "test": "browser_preflight",
            "status": "error",
            "duration_seconds": 0.0,
            "message": message,
        }
        for browser in browsers
    ]
    summary = {
        "schema_version": 1,
        "browsers": browsers,
        "duration_seconds": round(time.monotonic() - started, 3),
        "status": "failed",
        "counts": {"passed": 0, "failed": len(results), "skipped": 0},
        "module_matrix": {
            "Infraestructura E2E": {
                "passed": 0,
                "failed": 0,
                "error": len(results),
                "skipped": 0,
                "total": len(results),
            }
        },
        "results": results,
        "commands": [],
    }
    (output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(message, file=sys.stderr)
    print(json.dumps({"status": "failed", "counts": summary["counts"], "module_matrix": summary["module_matrix"]}, ensure_ascii=False, indent=2))
    return 1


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
    requested_output = Path(args.output)
    output = requested_output.resolve() if requested_output.is_absolute() else (root / requested_output).resolve()
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True, exist_ok=True)

    started = time.monotonic()
    resolved_browsers, missing_browsers = browser_preflight(browsers)
    if missing_browsers:
        return write_infrastructure_failure(output, browsers, missing_browsers, started)

    all_results: list[dict] = []
    commands = []
    return_code = 0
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
                "VINOVA_E2E_EXECUTABLE_PATH": resolved_browsers[browser],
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
