"""ES: Matriz responsive F20 para superficies públicas, cliente y Staff.

EN: F20 responsive matrix for public, customer, and Staff surfaces.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from django.conf import settings

from apps.accounts.models import PermissionCode, Role, User, UserRole
from apps.customers.models import Customer
from apps.vehicles.models import CustomerVehicle
from tests.e2e.helpers.assertions import assert_controls_are_labeled, assert_no_document_overflow
from tests.e2e.helpers.base import VinovaE2EBase


pytestmark = pytest.mark.e2e

VIEWPORTS = (
    (320, 844),
    (360, 844),
    (375, 844),
    (390, 844),
    (430, 932),
    (768, 1024),
    (1024, 900),
    (1440, 900),
)


class TestF20ResponsiveMatrix(VinovaE2EBase):
    """ES: Recorre rutas reales sin inventar métricas. EN: Traverses real routes without invented metrics."""

    def setUp(self):
        super().setUp()
        permission, _ = PermissionCode.objects.get_or_create(
            code="portal.access",
            defaults={"module": "portal", "name": "Acceso al portal"},
        )
        role = Role.objects.create(code="f20-responsive-client", name="Cliente responsive F20")
        role.permissions.add(permission)
        self.portal_user = User.objects.create_user(
            username="f20-responsive-client",
            email="f20-responsive@example.com",
            password=self.password,
        )
        UserRole.objects.create(user=self.portal_user, role=role)
        self.portal_customer = Customer.objects.create(
            first_name="Cliente",
            last_name="Responsive F20",
            email=self.portal_user.email,
            account=self.portal_user,
            assigned_branch=self.branch,
            status=Customer.Status.ACTIVE,
        )
        CustomerVehicle.objects.create(customer=self.portal_customer, vehicle=self.vehicle)
        self.capture_root = Path(
            os.getenv("VINOVA_F20_RESPONSIVE_ROOT", str(self.artifact_root / "responsive-f20"))
        )
        self.capture_root.mkdir(parents=True, exist_ok=True)
        self.console_errors = []
        self.page_errors = []
        self.page.on(
            "console",
            lambda message: self.console_errors.append(message.text) if message.type == "error" else None,
        )
        self.page.on("pageerror", lambda error: self.page_errors.append(str(error)))

    def _login_portal(self):
        self.page.goto(f"{self.live_server_url}/accounts/login/", wait_until="networkidle")
        self.page.locator("input[name='username']").fill(self.portal_user.username)
        self.page.locator("input[name='password']").fill(self.password)
        self.page.get_by_role("button", name="Ingresar").click()
        self.page.wait_for_url(f"{self.live_server_url}/mi-cuenta/")

    def _clear_session(self):
        self.context.clear_cookies(name=settings.SESSION_COOKIE_NAME)

    def _assert_touch_targets(self, route: str, width: int):
        if width >= 768:
            return
        undersized = self.page.evaluate(
            """
            () => [...document.querySelectorAll('button,.btn,input:not([type=hidden]),select,textarea')]
              .filter(element => {
                const style = getComputedStyle(element);
                const isChoice = element.matches('input[type=checkbox],input[type=radio]');
                const target = isChoice ? (element.closest('label') || element) : element;
                const rect = target.getBoundingClientRect();
                if (style.display === 'none' || style.visibility === 'hidden' || rect.width === 0) return false;
                return rect.width < 24 || rect.height < 24;
              })
              .map(element => ({
                target: element.matches('input[type=checkbox],input[type=radio]') ? 'label' : 'control',
                tag: element.tagName,
                name: element.getAttribute('name') || '',
                text: (element.textContent || '').trim().slice(0, 40),
                width: Math.round((element.closest('label') || element).getBoundingClientRect().width),
                height: Math.round((element.closest('label') || element).getBoundingClientRect().height),
              }))
              .slice(0, 12)
            """
        )
        assert not undersized, f"Controles táctiles menores a 24 px en {route}/{width}: {undersized}"

    def _matrix(self, routes: tuple[str, ...], *, capture: set[str]):
        for width, height in VIEWPORTS:
            viewport = {"width": width, "height": height}
            self.page.set_viewport_size(viewport)
            for route in routes:
                response = self.page.goto(f"{self.live_server_url}{route}", wait_until="networkidle")
                assert response is not None and response.status == 200, (route, width, response.status if response else None)
                assert_no_document_overflow(self.page, route, viewport)
                assert_controls_are_labeled(self.page, route)
                self._assert_touch_targets(route, width)
                if route in capture:
                    label = route.strip("/").replace("/", "-") or "home"
                    self.page.screenshot(
                        path=str(self.capture_root / f"{label}-{width}.png"),
                        full_page=True,
                        timeout=120_000,
                    )
                self.page.keyboard.press("Tab")
                assert self.page.locator(":focus").count() == 1, f"Sin foco visible en {route}/{width}"

    def test_f20_public_portal_staff_at_eight_widths(self):
        public_routes = (
            "/",
            "/vehicles/",
            f"/vehicles/{self.vehicle.public_slug}/",
            "/leads/request/",
            "/accounts/login/",
            "/citas/",
        )
        self._matrix(
            public_routes,
            capture={"/", f"/vehicles/{self.vehicle.public_slug}/", "/leads/request/", "/citas/"},
        )

        self._login_portal()
        portal_routes = (
            "/mi-cuenta/",
            "/mi-cuenta/vehiculos/",
            "/mi-cuenta/citas/",
            "/mi-cuenta/notificaciones/",
        )
        self._matrix(portal_routes, capture={"/mi-cuenta/", "/mi-cuenta/citas/"})

        self._clear_session()
        self.login(self.admin)
        staff_routes = (
            "/dashboard/",
            "/dashboard/vehicles/",
            "/dashboard/inventory/",
            "/dashboard/citas/",
            "/dashboard/company/onboarding/",
            "/dashboard/security/policy/",
        )
        self._matrix(
            staff_routes,
            capture={"/dashboard/", "/dashboard/inventory/", "/dashboard/company/onboarding/"},
        )
        assert not self.console_errors, self.console_errors
        assert not self.page_errors, self.page_errors
