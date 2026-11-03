"""ES: Registro explícito de ejecutores autorizados de operaciones críticas.

EN: Explicit registry of authorized critical-operation executors.
"""

from __future__ import annotations

from collections.abc import Callable


Executor = Callable[..., dict]
_EXECUTORS: dict[str, Executor] = {}


def register_executor(code: str):
    """ES: Registra una función una sola vez bajo un código estable.

    EN: Registers a function once under a stable code.
    """

    def decorator(function: Executor) -> Executor:
        if code in _EXECUTORS and _EXECUTORS[code] is not function:
            raise RuntimeError(f"Ejecutor crítico duplicado: {code}")
        _EXECUTORS[code] = function
        return function

    return decorator


def get_executor(code: str) -> Executor | None:
    return _EXECUTORS.get(code)
