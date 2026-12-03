"""ES: Este módulo especifica regresiones ejecutables para el dominio de pruebas integrales.

EN: This module specifies executable regressions for the cross-domain tests domain.

Contexto existente / Existing context:
Regression coverage for 02 auth in the e2e domain.
"""

from __future__ import annotations

import pytest
from django.conf import settings

from apps.accounts.models import PermissionCode, Role, User, UserRole
from apps.customers.models import Customer
from tests.e2e.helpers.base import VinovaE2EBase

pytestmark = pytest.mark.e2e


class TestAuthenticationAndNavigation(VinovaE2EBase):
    @staticmethod
    def _contrast_ratio(foreground: str, background: str) -> float:
        def luminance(css_rgb: str) -> float:
            channels = [int(value.strip()) / 255 for value in css_rgb[4:-1].split(",")]
            linear = [
                value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
                for value in channels
            ]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

        light = luminance(foreground)
        dark = luminance(background)
        return (max(light, dark) + 0.05) / (min(light, dark) + 0.05)

    def _assert_primary_button_legible(self, locator):
        assert locator.is_visible()
        assert locator.inner_text().strip()
        styles = locator.evaluate(
            """element => {
              const style = getComputedStyle(element);
              return {
                color: style.color,
                backgroundColor: style.backgroundColor,
                opacity: style.opacity,
                visibility: style.visibility,
                filter: style.filter,
                textShadow: style.textShadow,
              };
            }"""
        )
        assert styles["opacity"] == "1"
        assert styles["visibility"] == "visible"
        assert styles["filter"] == "none"
        assert self._contrast_ratio(styles["color"], styles["backgroundColor"]) >= 4.5
        return styles

    def test_02_primary_button_text_remains_legible_on_hover_in_all_surfaces(self):
        evidence_root = self.artifact_root / "r143-primary-hover"
        evidence_root.mkdir(parents=True, exist_ok=True)
        self.page.set_viewport_size({"width": 1440, "height": 900})

        for theme in ("light", "dark"):
            self.page.goto(f"{self.live_server_url}/citas/", wait_until="networkidle")
            self.page.evaluate("theme => document.documentElement.dataset.theme = theme", theme)
            self.page.mouse.move(1, 1)
            # ES: Espera la transición global de tema para comparar colores finales,
            # no un fotograma intermedio de la animación.
            # EN: Wait for the global theme transition so final colors are compared,
            # rather than an intermediate animation frame.
            self.page.wait_for_timeout(300)
            create_account = self.page.locator(".appointment-public-copy a.btn-primary")
            before = self._assert_primary_button_legible(create_account)
            create_account.screenshot(path=str(evidence_root / f"create-account-{theme}-before.png"))
            create_account.hover()
            self.page.wait_for_timeout(300)
            after = self._assert_primary_button_legible(create_account)
            create_account.screenshot(path=str(evidence_root / f"create-account-{theme}-after.png"))
            assert before["color"] == after["color"]
            assert before["backgroundColor"] != after["backgroundColor"]

        public_samples = (
            ("/", ".hero-actions .btn-primary"),
            ("/citas/", ".appointment-public-copy .btn-primary"),
            ("/accounts/login/", "button.btn-primary"),
        )
        for route, selector in public_samples:
            self.page.goto(f"{self.live_server_url}{route}", wait_until="networkidle")
            button = self.page.locator(selector).first
            self._assert_primary_button_legible(button)
            button.hover()
            self._assert_primary_button_legible(button)

        self.login(self.admin)
        for route in ("/dashboard/", "/dashboard/vehicles/"):
            self.page.goto(f"{self.live_server_url}{route}", wait_until="networkidle")
            button = self.page.locator(".btn-primary:visible").first
            self._assert_primary_button_legible(button)
            button.hover()
            self._assert_primary_button_legible(button)

        portal_permission, _ = PermissionCode.objects.get_or_create(
            code="portal.access",
            defaults={"module": "portal", "name": "Acceso al portal"},
        )
        portal_role = Role.objects.create(code="r143_portal", name="Cliente R14.3")
        portal_role.permissions.add(portal_permission)
        portal_user = User.objects.create_user(
            username="r143-portal",
            email="r143-portal@example.invalid",
            password=self.password,
        )
        UserRole.objects.create(user=portal_user, role=portal_role)
        self.customer.account = portal_user
        self.customer.status = Customer.Status.ACTIVE
        self.customer.save(update_fields=["account", "status", "updated_at"])
        self.context.clear_cookies(name=settings.SESSION_COOKIE_NAME)
        self.page.goto(f"{self.live_server_url}/accounts/login/")
        self.page.locator("input[name='username']").fill(portal_user.username)
        self.page.locator("input[name='password']").fill(self.password)
        self.page.get_by_role("button", name="Ingresar").click()
        self.page.wait_for_url(f"{self.live_server_url}/mi-cuenta/")
        self.page.goto(f"{self.live_server_url}/mi-cuenta/perfil/", wait_until="networkidle")
        portal_button = self.page.locator(".btn-primary:visible").first
        self._assert_primary_button_legible(portal_button)
        portal_button.hover()
        self._assert_primary_button_legible(portal_button)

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
            settings.DEBUG = False
            settings.VINOVA_ENVIRONMENT = "portable"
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
