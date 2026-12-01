"""ES: Este módulo especifica regresiones ejecutables para el dominio de pruebas integrales.

EN: This module specifies executable regressions for the cross-domain tests domain.

Contexto existente / Existing context:
Regression coverage for 02 auth in the e2e domain.
"""

from __future__ import annotations

import pytest
from django.conf import settings

from apps.accounts.models import PermissionCode, Role, User, UserRole
from tests.e2e.helpers.base import VinovaE2EBase

pytestmark = pytest.mark.e2e


class TestAuthenticationAndNavigation(VinovaE2EBase):
    def test_02a_qa_profile_selector_uses_real_rbac_without_browser_credentials(self):
        permission, _ = PermissionCode.objects.get_or_create(
            code="dashboard.view",
            defaults={"module": "dashboard", "name": "Ver dashboard"},
        )
        role, _ = Role.objects.get_or_create(
            code="vendedor",
            defaults={"name": "Vendedor", "level": 30},
        )
        role.permissions.add(permission)
        user = User.objects.create_user(
            username="qa-r8-vendedor",
            email="qa-r8-vendedor@example.invalid",
            password="SyntheticE2EPassword2026!",
        )
        UserRole.objects.create(user=user, role=role)
        previous = (
            settings.DEBUG,
            getattr(settings, "VINOVA_ENVIRONMENT", ""),
            getattr(settings, "VINOVA_QA_PROFILE_LOGIN_ENABLED", False),
            getattr(settings, "VINOVA_QA_PROFILE_ACCOUNTS", {}),
        )
        try:
            settings.DEBUG = True
            settings.VINOVA_ENVIRONMENT = "local-qa"
            settings.VINOVA_QA_PROFILE_LOGIN_ENABLED = True
            settings.VINOVA_QA_PROFILE_ACCOUNTS = {"vendedor": user.username}
            self.page.set_viewport_size({"width": 390, "height": 844})
            self.page.goto(f"{self.live_server_url}/accounts/login/")

            qa_panel = self.page.locator(".qa-profile-login")
            assert qa_panel.is_visible()
            assert qa_panel.get_by_label("Perfil").locator("option").all_inner_texts() == [
                "Selecciona un perfil",
                "Vendedor",
            ]
            body = self.page.locator("body").inner_text()
            assert user.username not in body
            assert user.email not in body
            qa_panel.get_by_label("Perfil").select_option("vendedor")
            qa_panel.get_by_role("button", name="Abrir perfil temporal").click()
            self.page.wait_for_url(f"{self.live_server_url}/dashboard/")
            assert self.page.locator(".dashboard-welcome").is_visible()
            assert self.page.locator("body").inner_text().find("Sesión temporal QA: Vendedor.") >= 0
            user.refresh_from_db()
            assert user.role_codes() == ["vendedor"]
        finally:
            (
                settings.DEBUG,
                settings.VINOVA_ENVIRONMENT,
                settings.VINOVA_QA_PROFILE_LOGIN_ENABLED,
                settings.VINOVA_QA_PROFILE_ACCOUNTS,
            ) = previous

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

        assert self.page.locator(".topbar-search").count() == 0
        assert self.page.locator("[data-command-palette-trigger]").count() == 1

        self.page.goto(f"{self.live_server_url}/dashboard/vehicles/")
        assert self.page.locator('#staff-sidebar .side-nav a[aria-current="page"]').inner_text().strip() == "Vehículos"
        assert "Tunland" in self.page.locator("body").inner_text()

        brand = self.page.locator("#staff-sidebar .sidebar-brand-link")
        assert brand.get_attribute("href") == "/"
        brand.focus()
        assert brand.evaluate("element => document.activeElement === element")
        brand.click()
        self.page.wait_for_url(f"{self.live_server_url}/")

        # ES: R14 centraliza la marca de Staff en el inicio global; el acceso al área conserva su opción autorizada.
        # EN: R14 centralizes the Staff brand on the global home; workspace access keeps its authorized option.
        self.page.goto(f"{self.live_server_url}/")
        self.page.wait_for_url(f"{self.live_server_url}/")
        account_menu = self.page.locator(".public-account-menu")
        account_menu.locator("summary").click()
        assert account_menu.locator(".public-workspace-link").is_visible()
        assert self.page.locator(".public-nav-actions .nav-login").count() == 0
        self.page.keyboard.press("Escape")
        assert account_menu.get_attribute("open") is None
        assert account_menu.locator("summary").evaluate("element => element === document.activeElement")
        account_menu.locator("summary").click()

        panel_link = account_menu.locator(".public-workspace-link")
        panel_link.focus()
        assert panel_link.evaluate("element => document.activeElement === element")
        panel_link.press("Enter")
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
        self.page.goto(f"{self.live_server_url}/dashboard/")
        area_link = self.page.get_by_role("link", name="Abrir vista del área")
        link_box = area_link.bounding_box()
        area_link.hover()
        hover_box = area_link.bounding_box()
        assert link_box is not None and hover_box is not None
        assert link_box["width"] == hover_box["width"]
        assert link_box["height"] == hover_box["height"]
        assert area_link.evaluate("element => getComputedStyle(element).color") != "rgba(0, 0, 0, 0)"
        area_link.focus()
        assert area_link.evaluate("element => getComputedStyle(element).outlineStyle") == "solid"
        actions = self.page.locator(".dashboard-action")
        assert actions.count() == self.page.locator(".dashboard-action__icon svg").count()
        assert all(not value.strip() for value in self.page.locator(".dashboard-action__icon").all_inner_texts())
        assert self.page.evaluate(
            "document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"
        )

    def test_02d_staff_brand_alignment_responsive_light_dark(self):
        self.login()
        evidence_root = self.artifact_root / "staff-brand-home-link"

        for theme in ("light", "dark"):
            self.page.goto(f"{self.live_server_url}/dashboard/")
            self.page.evaluate("value => localStorage.setItem('vinova-theme', value)", theme)
            for width, height in ((1440, 900), (390, 844)):
                self.page.set_viewport_size({"width": width, "height": height})
                self.reload_page(wait_until="load")
                if width <= 900:
                    drawer_trigger = self.page.locator('[data-drawer-open="staff-sidebar"]')
                    drawer_trigger.click()
                    self.page.locator("#staff-sidebar.is-open").wait_for(state="visible")

                brand = self.page.locator("#staff-sidebar .sidebar-brand-link")
                mark = brand.locator(".brand-mark")
                image = mark.locator("img")
                assert brand.is_visible()
                assert brand.get_attribute("href") == "/"
                assert image.is_visible()
                assert image.get_attribute("src").endswith("/static/img/branding/VINOVA.svg")
                assert mark.bounding_box()["width"] >= 190
                assert mark.bounding_box()["height"] == 40
                assert 2.9 <= image.bounding_box()["width"] / image.bounding_box()["height"] <= 3.1
                assert self.page.evaluate(
                    "document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"
                )

                evidence_dir = evidence_root / theme
                evidence_dir.mkdir(parents=True, exist_ok=True)
                self.page.screenshot(path=str(evidence_dir / f"{width}x{height}.png"), full_page=True)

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
