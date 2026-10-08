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

    def test_02b_staff_shell_sidebar_topbar(self):
        self.login()
        self.page.goto(f"{self.live_server_url}/dashboard/")

        sidebar = self.page.locator("#staff-sidebar")
        assert sidebar.is_visible()
        box = sidebar.bounding_box()
        assert 230 <= box["width"] <= 250

        active = self.page.locator('#staff-sidebar .side-nav a[aria-current="page"]')
        assert active.count() == 1
        assert active.first.inner_text().strip() == "Mi dashboard"
        background = active.first.evaluate("el => getComputedStyle(el).backgroundColor")
        assert background == "rgb(0, 107, 199)"

        search = self.page.locator(".topbar-search")
        assert search.count() == 1
        assert search.locator("input[name='q']").count() == 1

        self.page.goto(f"{self.live_server_url}/dashboard/vehicles/")
        assert self.page.locator('#staff-sidebar .side-nav a[aria-current="page"]').inner_text().strip() == "Vehículos"
        assert "Tunland" in self.page.locator("body").inner_text()

        brand = self.page.locator("#staff-sidebar .sidebar-brand-link")
        assert brand.get_attribute("href") == "/dashboard/"
        brand.focus()
        assert brand.evaluate("element => document.activeElement === element")
        brand.press("Enter")
        self.page.wait_for_url(f"{self.live_server_url}/dashboard/")
        assert self.page.locator('#staff-sidebar .side-nav a[aria-current="page"]').inner_text().strip() == "Mi dashboard"

        assert self.page.locator(".topbar-branch").count() == 1
        assert self.page.locator(".topbar-branch").inner_text().strip() != ""
        assert self.page.locator(".user-pill").is_visible()
        assert self.page.evaluate(
            "document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"
        )

    def test_02c_staff_executive_summary(self):
        self.login()
        self.page.goto(f"{self.live_server_url}/dashboard/admin/")

        assert self.page.locator('.adaptive-dashboard[data-dashboard-profile="admin"]').is_visible()
        assert self.page.locator(".dashboard-welcome").is_visible()
        assert self.page.locator(".adaptive-metric").count() >= 4
        assert self.page.locator(".adaptive-widget--actions").is_visible()
        actions = self.page.locator(".dashboard-action")
        assert actions.count() == self.page.locator(".dashboard-action__icon svg").count()
        assert all(not value.strip() for value in self.page.locator(".dashboard-action__icon").all_inner_texts())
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
            assert self.page.locator("#main-content").is_visible()
