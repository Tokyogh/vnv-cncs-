"""ES: Este módulo especifica regresiones ejecutables para el dominio de pruebas integrales.

EN: This module specifies executable regressions for the cross-domain tests domain.

Contexto existente / Existing context:
Regression coverage for base in the e2e helpers domain.
"""

from __future__ import annotations

import os
import time
from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from playwright.sync_api import Browser, Page, sync_playwright

from apps.privacy.cookies import encode_cookie_preferences
from tests.e2e.helpers.auth import login as perform_login
from tests.e2e.helpers.evidence import create_context, save_context_evidence
from tests.e2e.helpers.factories import create_core_data

os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")


class VinovaE2EBase(StaticLiveServerTestCase):
    """Shared isolated browser/database setup for one business scenario."""

    host = "127.0.0.1"
    password = "Vinova-QA-Password-2026!"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.browser_name = os.getenv("VINOVA_E2E_BROWSER", "chromium")
        cls.artifact_root = Path(os.getenv("VINOVA_E2E_ARTIFACT_ROOT", "run/qa/e2e")) / cls.browser_name
        cls.artifact_root.mkdir(parents=True, exist_ok=True)
        cls.playwright = sync_playwright().start()
        browser_type = getattr(cls.playwright, cls.browser_name)
        launch_kwargs = {"headless": True}
        if cls.browser_name == "chromium":
            launch_kwargs["args"] = ["--no-sandbox"]
        executable_path = os.getenv("VINOVA_E2E_EXECUTABLE_PATH", "").strip()
        if executable_path:
            launch_kwargs["executable_path"] = executable_path
        cls.browser: Browser = browser_type.launch(**launch_kwargs)

    @classmethod
    def tearDownClass(cls):
        # ES: En Windows, Firefox y WebKit pueden quedar bloqueados en
        # `browser.close()` aun después de cerrar el contexto. El runner aísla
        # esos escenarios y el cierre de la tubería al terminar cada Python
        # libera el navegador sin acumular procesos.
        # EN: On Windows, Firefox and WebKit may hang in `browser.close()` even
        # after the context is closed. The runner isolates those scenarios and
        # closing the pipe when each Python exits releases the browser without
        # accumulating processes.
        if os.getenv("VINOVA_E2E_PROCESS_OWNS_BROWSER_EXIT") == "1":
            super().tearDownClass()
            return
        try:
            cls.browser.close()
            cls.playwright.stop()
        finally:
            super().tearDownClass()

    def setUp(self):
        create_core_data(self)
        self.context = create_context(self.browser, self.artifact_root)
        # ES: Los escenarios que prueban tema, favoritos y vistas guardadas
        # declaran su precondición de consentimiento; la suite de privacidad
        # verifica por separado el rechazo y la revocación en backend.
        # EN: Scenarios covering theme, favorites, and saved views declare their
        # consent precondition; privacy tests separately verify rejection and
        # revocation on the backend.
        self.context.add_cookies(
            [
                {
                    "name": settings.VINOVA_COOKIE_CONSENT_NAME,
                    "value": encode_cookie_preferences(
                        preferences=True,
                        analytics=False,
                        external_media=False,
                    ),
                    "url": self.live_server_url,
                }
            ]
        )
        self.page: Page = self.context.new_page()
        self._screenshot_in_progress = False
        original_screenshot = self.page.screenshot

        def screenshot(*args, **kwargs):
            # ES: Playwright Firefox puede bloquearse sin respetar timeout tanto
            # en Staff como en F19. Se conserva un marcador auditable y se deja
            # la captura Firefox como opt-in hasta corregir el motor upstream.
            # EN: Playwright Firefox may hang without honoring timeouts on both
            # Staff and F19. Keep an auditable marker and make Firefox capture
            # opt-in until the upstream engine issue is fixed.
            firefox_capture_enabled = os.getenv("VINOVA_E2E_FIREFOX_SCREENSHOTS", "False").lower() in {
                "1",
                "true",
                "yes",
            }
            if self.browser_name == "firefox" and not firefox_capture_enabled:
                requested_path = kwargs.get("path")
                if requested_path:
                    marker = Path(f"{requested_path}.skipped.txt")
                    marker.parent.mkdir(parents=True, exist_ok=True)
                    marker.write_text(
                        "ES: Captura Firefox omitida por bloqueo reproducible de Playwright; las aserciones siguen activas.\n"
                        "EN: Firefox screenshot omitted due to a reproducible Playwright hang; assertions remain active.\n",
                        encoding="utf-8",
                    )
                return b""
            self._screenshot_in_progress = True
            try:
                return original_screenshot(*args, **kwargs)
            finally:
                self._screenshot_in_progress = False

        self.page.screenshot = screenshot

    def console_error_text(self, message) -> str | None:
        """Descarta el aviso CSP que WebKit emite al inyectar estilos de captura. / Drops WebKit's CSP warning from screenshot style injection."""

        if message.type != "error":
            return None
        location = message.location or {}
        if (
            self._screenshot_in_progress
            and location.get("lineNumber") == 0
            and "Refused to apply a stylesheet" in (message.text or "")
        ):
            return None
        return message.text

    def record_console_error(self, messages: list[str], message) -> None:
        text = self.console_error_text(message)
        if text is not None:
            messages.append(text)

    def tearDown(self):
        safe_name = self.id().rsplit(".", 1)[-1]
        save_context_evidence(self.context, self.page, self.artifact_root / safe_name)

    def wait_for_expression(self, expression: str, timeout: float = 5.0) -> None:
        """Espera una expresión sin `eval` bloqueable por CSP. / Poll an expression without CSP-sensitive eval."""

        deadline = time.monotonic() + timeout
        last_error: Exception | None = None
        while time.monotonic() < deadline:
            try:
                if self.page.evaluate(expression):
                    return
            except Exception as exc:
                last_error = exc
            self.page.wait_for_timeout(100)
        detail = f" ({last_error})" if last_error else ""
        raise AssertionError(f"No se cumplió la condición: {expression}{detail}")

    def reload_page(self, *, wait_until: str = "load", timeout: float = 60_000) -> None:
        """Recarga sin el bloqueo Firefox/Windows. / Reload without the Firefox/Windows hang."""

        if self.browser_name == "firefox" and os.name == "nt":
            self.page.goto(self.page.url, wait_until=wait_until, timeout=timeout)
            return
        self.page.reload(wait_until=wait_until, timeout=timeout)

    def login(self, user=None):
        perform_login(self.page, self.live_server_url, user or self.admin, self.password)
