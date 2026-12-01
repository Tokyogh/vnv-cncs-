"""ES: Registra evidencia E2E antes del cierre potencialmente bloqueable.

EN: Record E2E evidence before the potentially blocking shutdown phase.

El plugin conserva por caso el resultado emitido por Pytest y escribe un
marcador atómico cuando se alcanza el resumen terminal. No altera resultados,
expectativas, fixtures ni códigos de salida.

The plugin preserves each result reported by Pytest and atomically writes a
marker when terminal summary is reached. It does not alter results,
expectations, fixtures, or exit codes.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

_EXPECTED: list[str] = []
_REPORTS: dict[str, dict[str, dict]] = {}


def _write_state(*, terminal_exit_code: int | None = None) -> None:
    """Persiste progreso atómico por fases. / Atomically persist phase progress."""

    requested = os.getenv("VINOVA_E2E_COMPLETION_PATH", "").strip()
    if not requested:
        return
    results = []
    for nodeid in _EXPECTED:
        phases = _REPORTS.get(nodeid, {})
        decisive = next((item for item in phases.values() if item["status"] == "failed"), None)
        if decisive is None:
            decisive = next((item for item in phases.values() if item["status"] == "skipped"), None)
        if decisive is None:
            decisive = phases.get("call")
        if decisive is not None:
            results.append({"nodeid": nodeid, **decisive})
    complete = bool(_EXPECTED) and all("teardown" in _REPORTS.get(nodeid, {}) for nodeid in _EXPECTED)
    inferred_exit_code = int(any(item["status"] == "failed" for item in results))
    payload = {
        "schema_version": 1,
        "complete": complete,
        "exit_code": terminal_exit_code if terminal_exit_code is not None else inferred_exit_code,
        "expected_tests": len(_EXPECTED),
        "expected_nodeids": _EXPECTED,
        "results": results,
    }
    destination = Path(requested)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(destination)


def pytest_collection_modifyitems(session, config, items) -> None:
    """Registra la colección esperada. / Record the expected collection."""

    _EXPECTED[:] = [item.nodeid for item in items]
    _REPORTS.clear()
    _write_state()


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_logreport(report) -> None:
    """Conserva cada fase y su resultado. / Preserve every phase and its result."""

    _REPORTS.setdefault(report.nodeid, {})[report.when] = {
        "status": report.outcome,
        "duration_seconds": round(float(report.duration or 0), 6),
        "message": str(report.longrepr)[:2_000] if report.failed else "",
        "phase": report.when,
    }
    _write_state()


@pytest.hookimpl(tryfirst=True)
def pytest_terminal_summary(terminalreporter, exitstatus, config) -> None:
    """Escribe el marcador final atómico. / Write the final atomic marker."""

    _write_state(terminal_exit_code=int(exitstatus))
