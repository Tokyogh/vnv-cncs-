"""ES: Finaliza Pytest sin esperar drivers Playwright bloqueados en Windows.

EN: Finish Pytest without waiting for blocked Playwright drivers on Windows.

Este lanzador se usa solo para escenarios E2E aislados cuyo navegador queda a
cargo del proceso. Pytest alcanza a escribir JUnit y devolver su código real;
después se vacían las salidas y se cierra el proceso para liberar la tubería del
driver sin invocar ``browser.close()`` indefinidamente.

This launcher is only used for isolated E2E scenarios whose browser is owned by
the process. Pytest writes JUnit and returns its real status first; output is
then flushed and the process exits so the driver pipe is released without an
unbounded ``browser.close()`` call.
"""

from __future__ import annotations

import os
import sys

import pytest


def main(argv: list[str] | None = None) -> None:
    """Ejecuta Pytest y conserva su código al cerrar. / Run Pytest and preserve its exit code."""

    exit_code = int(pytest.main(sys.argv[1:] if argv is None else argv))
    # ES: ``os._exit`` omite el cierre global que espera al driver bloqueado;
    # JUnit ya fue escrito cuando ``pytest.main`` retorna.
    # EN: ``os._exit`` skips global shutdown waiting on the blocked driver;
    # JUnit has already been written when ``pytest.main`` returns.
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(exit_code)


if __name__ == "__main__":
    main()
