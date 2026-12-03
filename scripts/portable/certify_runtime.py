# -*- coding: utf-8 -*-
"""ES: Certifica por navegador una instancia local de VINOVA Portable.

EN: Browser-certifies a local VINOVA Portable instance.

La utilidad no modifica credenciales ni guarda capturas. Lee una cuenta QA desde
el almacén privado, ejecuta el ingreso normal y emite solo resultados técnicos.
The utility does not modify credentials or save screenshots. It reads a QA
account from private storage, uses the normal login, and emits technical results.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright


PUBLIC_PATHS = ("/", "/vehicles/", "/accounts/login/", "/health/live/", "/health/ready/")


def credential_for(path: Path, username: str) -> tuple[str, str]:
    """ES: Obtiene una credencial sin mostrarla. EN: Gets one credential without displaying it."""
    current: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8-sig").splitlines() + [""]:
        if ":" in raw:
            key, value = raw.split(":", 1)
            current[key.strip().upper()] = value.strip()
            continue
        candidate = current.get("USUARIO/EMAIL", "")
        if candidate.casefold() == username.casefold() and current.get("CONTRASEÑA"):
            return candidate, current["CONTRASEÑA"]
        if not raw.strip():
            current = {}
    raise RuntimeError(f"No se encontró la cuenta QA solicitada: {username}")


def certify_browser(browser_type, name: str, base_url: str, username: str, password: str) -> dict[str, object]:
    """ES: Verifica páginas, responsive e ingreso. EN: Verifies pages, responsive layout, and login."""
    browser = browser_type.launch(headless=True)
    context = browser.new_context(viewport={"width": 390, "height": 844})
    page = context.new_page()
    console_errors: list[str] = []
    page.on("console", lambda message: console_errors.append(message.text) if message.type == "error" else None)
    statuses: dict[str, int] = {}
    overflows: list[str] = []
    try:
        for path in PUBLIC_PATHS:
            response = page.goto(urljoin(base_url, path), wait_until="domcontentloaded", timeout=60_000)
            statuses[path] = response.status if response else 0
            if path not in {"/health/live/", "/health/ready/"}:
                overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                if overflow:
                    overflows.append(path)

        login_url = urljoin(base_url, "/accounts/login/")
        page.goto(login_url, wait_until="domcontentloaded", timeout=60_000)
        qa_shortcut_visible = page.locator(".qa-profile-login").count() > 0
        consent = page.get_by_role("button", name="Rechazar opcionales")
        if consent.count():
            consent.click()
            page.wait_for_load_state("domcontentloaded", timeout=60_000)
        page.locator("[name='username']").fill(username)
        page.locator("[name='password']").fill(password)
        page.locator("form.form-stack button[type='submit'], form.form-stack button:not([type])").first.click()
        try:
            page.wait_for_url(lambda url: "/accounts/login/" not in url, timeout=60_000)
        except PlaywrightTimeoutError:
            pass
        authenticated = "/accounts/login/" not in page.url
        feedback = " | ".join(page.locator(".message, .errorlist").all_inner_texts()) if not authenticated else ""
        return {
            "browser": name,
            "statuses": statuses,
            "mobile_overflow": overflows,
            "console_errors": console_errors,
            "qa_shortcut_visible": qa_shortcut_visible,
            "authenticated": authenticated,
            "login_feedback": feedback,
            "final_path": page.url.removeprefix(base_url),
            "passed": all(status == 200 for status in statuses.values())
            and not overflows
            and not console_errors
            and not qa_shortcut_visible
            and authenticated,
        }
    finally:
        context.close()
        browser.close()


def parse_args() -> argparse.Namespace:
    """ES: Define una certificación local explícita. EN: Defines an explicit local certification."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--credentials-file", type=Path, default=Path("private/qa_credentials.txt"))
    parser.add_argument("--username", default="qa.superadmin@example.invalid")
    parser.add_argument("--browsers", nargs="+", default=["chromium", "firefox", "webkit"])
    return parser.parse_args()


def main() -> int:
    """ES: Ejecuta y resume sin filtrar secretos. EN: Runs and summarizes without leaking secrets."""
    args = parse_args()
    base_url = args.base_url.rstrip("/") + "/"
    username, password = credential_for(args.credentials_file, args.username)
    results: list[dict[str, object]] = []
    with sync_playwright() as playwright:
        for name in args.browsers:
            if name not in {"chromium", "firefox", "webkit"}:
                raise RuntimeError(f"Navegador no soportado: {name}")
            results.append(certify_browser(getattr(playwright, name), name, base_url, username, password))
    print(json.dumps({"base_url": base_url, "results": results}, ensure_ascii=False, indent=2))
    return 0 if all(result["passed"] for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
