from __future__ import annotations

import pytest

from tests.e2e.helpers.base import VinovaE2EBase

pytestmark = pytest.mark.e2e


class TestAuthenticationAndNavigation(VinovaE2EBase):
    def test_02a_login_split_layout(self):
        self.page.goto(f"{self.live_server_url}/accounts/login/")

        assert self.page.locator(".split-login").count() == 1
        assert self.page.locator(".login-visual").is_visible()
        assert self.page.locator(".login-form-panel").is_visible()
        assert self.page.get_by_role("heading", name="Bienvenido de vuelta").is_visible()
        assert self.page.get_by_role("heading", name="Iniciar sesión").is_visible()

        form = self.page.locator(".login-form-inner form")
        assert form.locator("input[name='username']").count() == 1
        assert form.locator("input[name='password']").count() == 1
        assert self.page.get_by_role("button", name="Ingresar").is_visible()
        assert self.page.locator(".login-form-foot").is_visible()

        assert self.page.evaluate(
            "document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"
        )

    def test_02_authentication_and_internal_navigation(self):
        self.login()
        routes = [
            "/dashboard/",
            "/dashboard/vehicles/",
            "/dashboard/customers/",
            "/dashboard/inventory/",
            "/dashboard/leads/",
            "/dashboard/sales/",
            "/dashboard/invoices/",
            "/dashboard/documents/",
            "/dashboard/reports/",
            "/dashboard/imports/",
            "/dashboard/privacy/",
            "/dashboard/continuity/",
            "/dashboard/security/",
            "/dashboard/integrations/",
            "/dashboard/help/",
            "/dashboard/quality/",
        ]
        for route in routes:
            response = self.page.goto(f"{self.live_server_url}{route}")
            assert response is not None and response.status < 400, f"Ruta interna falló: {route}"
            assert self.page.locator("main").is_visible()
