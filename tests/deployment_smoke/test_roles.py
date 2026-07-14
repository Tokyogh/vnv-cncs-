from __future__ import annotations

import os

from tests.deployment_smoke.helpers.browser import BrowserSession
from tests.deployment_smoke.helpers.runtime import run_check, skip_check

__test__ = False

ROLE_CASES = {
    "auditor": {"expected": {200}, "route": "/dashboard/audit/"},
    "client": {"expected": {403}, "route": "/dashboard/"},
    "inactive": {"expected": {401}, "route": "/dashboard/"},
}


def run(state, session=None):  # noqa: ANN001
    if session is None:
        return
    run_check(
        state,
        code="roles.primary_account",
        scenario="roles",
        title="Cuenta técnica autorizada",
        callback=lambda: _primary(session),
    )
    for role, spec in ROLE_CASES.items():
        username = os.getenv(f"VINOVA_SMOKE_{role.upper()}_USERNAME", "").strip()
        password = os.getenv(f"VINOVA_SMOKE_{role.upper()}_PASSWORD", "").strip()
        if not username or not password:
            skip_check(
                state,
                code=f"roles.{role}",
                scenario="roles",
                title=f"Matriz de rol: {role}",
                message=f"No se configuraron credenciales técnicas para {role}.",
                required=False,
            )
            continue
        run_check(
            state,
            code=f"roles.{role}",
            scenario="roles",
            title=f"Matriz de rol: {role}",
            callback=lambda role=role, username=username, password=password, spec=spec: _role_case(
                state, role, username, password, spec
            ),
        )


def _primary(session) -> dict:  # noqa: ANN001
    page = session.goto("/dashboard/")
    if "/accounts/login/" in page.url:
        raise AssertionError("La cuenta técnica perdió autenticación.")
    return {"url": page.url}


def _role_case(state, role: str, username: str, password: str, spec: dict) -> dict:  # noqa: ANN001
    output = state.output_dir / "role-evidence" / role
    with BrowserSession(
        base_url=state.config.base_url,
        browser_name=state.config.browser,
        timeout_seconds=state.config.timeout_seconds,
        headless=state.config.headless,
        output_dir=output,
        record_video=False,
    ) as role_session:
        try:
            role_session.login(username, password)
            authenticated = True
        except AssertionError:
            authenticated = False
        if role == "inactive":
            if authenticated:
                raise AssertionError("El usuario inactivo logró iniciar sesión.")
            return {"login_blocked": True}
        if not authenticated:
            raise AssertionError(f"El usuario {role} no pudo iniciar sesión.")
        page = role_session.goto(spec["route"])
        response = page.request.get(page.url)
        status = response.status
        if role == "client":
            if "/accounts/profile/" not in page.url and status != 403:
                raise AssertionError("El cliente accedió al panel interno.")
        elif status not in spec["expected"]:
            raise AssertionError(f"El rol {role} recibió HTTP {status} en {spec['route']}.")
        shot = role_session.screenshot(f"role-{role}")
        return {"status_code": status, "url": page.url, "evidence": [str((output / shot).relative_to(state.output_dir))]}
