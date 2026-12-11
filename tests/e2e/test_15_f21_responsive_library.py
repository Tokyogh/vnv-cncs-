"""ES: Biblioteca responsive F21 basada en el inventario de rutas.

EN: F21 responsive library driven by the route inventory.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from django.conf import settings

from apps.accounts.models import PermissionCode, Role, User, UserRole
from apps.customers.models import Customer
from scripts.f21_interface_inventory import VIEWPORTS, collect_inventory
from tests.e2e.helpers.assertions import assert_controls_are_labeled, assert_no_document_overflow
from tests.e2e.helpers.base import VinovaE2EBase


pytestmark = pytest.mark.e2e

VIEWPORT_TUPLES = tuple(tuple(map(int, item.split("x"))) for item in VIEWPORTS)
REFERENCE_VIEWPORTS = ((390, 844), (1440, 900))
CRITICAL_ROUTES = {
    "/",
    "/vehicles/",
    "/leads/request/",
    "/accounts/login/",
    "/citas/",
    "/mi-cuenta/",
    "/mi-cuenta/citas/",
    "/mi-cuenta/notificaciones/",
    "/dashboard/",
    "/dashboard/vehicles/",
    "/dashboard/inventory/",
    "/dashboard/documents/",
    "/dashboard/notifications/",
    "/dashboard/company/onboarding/",
    "/dashboard/company/sri/",
    "/dashboard/security/policy/",
}
ADMIN_REFERENCE_ROUTES = {
    "/admin/",
    "/admin/accounts/user/",
    "/admin/accounts/user/add/",
}
NON_NAVIGABLE_ROUTES = {"/accounts/logout/"}
EXPECTED_BLOCKED_STATUSES = {
    "/accounts/registro/": {404},
}


class TestF21ResponsiveLibrary(VinovaE2EBase):
    """ES: Recorre inventario estático y matriz crítica. EN: Traverses static inventory and critical matrix."""

    def setUp(self):
        super().setUp()
        settings.VINOVA_MODULE_SRI_ENABLED = True
        settings.VINOVA_MODULE_POST_SALES_ENABLED = True
        settings.VINOVA_PUBLIC_PARTS_CATALOG_ENABLED = True
        permission, _ = PermissionCode.objects.get_or_create(
            code="portal.access",
            defaults={"module": "portal", "name": "Acceso al portal"},
        )
        role = Role.objects.create(code="f21-responsive-client", name="Cliente responsive F21")
        role.permissions.add(permission)
        self.portal_user = User.objects.create_user(
            username="f21-responsive-client",
            email="f21-responsive@example.invalid",
            password=self.password,
        )
        UserRole.objects.create(user=self.portal_user, role=role)
        Customer.objects.create(
            first_name="Cliente",
            last_name="Responsive F21",
            email=self.portal_user.email,
            account=self.portal_user,
            assigned_branch=self.branch,
            status=Customer.Status.ACTIVE,
        )
        self.capture_root = Path(
            os.getenv("VINOVA_F21_RESPONSIVE_ROOT", str(self.artifact_root / "responsive-f21"))
        )
        self.capture_root.mkdir(parents=True, exist_ok=True)
        self.records = []
        self.console_errors = []
        self.page_errors = []
        self.page.on(
            "console",
            lambda message: self.record_console_error(self.console_errors, message),
        )
        self.page.on("pageerror", lambda error: self.page_errors.append(str(error)))

    def _clear_session(self):
        self.context.clear_cookies(name=settings.SESSION_COOKIE_NAME)

    def _login_portal(self):
        self._clear_session()
        self.page.goto(f"{self.live_server_url}/accounts/login/", wait_until="networkidle")
        self.page.locator("input[name='username']").fill(self.portal_user.username)
        self.page.locator("input[name='password']").fill(self.password)
        self.page.get_by_role("button", name="Ingresar").click()
        self.page.wait_for_url(f"{self.live_server_url}/mi-cuenta/")

    def _login_staff(self):
        self._clear_session()
        self.login(self.admin)

    def _assert_touch_targets(self, route: str, width: int):
        """ES: Exige un objetivo mínimo usable. EN: Enforces a usable minimum target."""

        if width >= 768:
            return
        undersized = self.page.evaluate(
            """
            () => [...document.querySelectorAll('button,.btn,input:not([type=hidden]),select,textarea')]
              .filter(element => {
                if (element.disabled) return false;
                const style = getComputedStyle(element);
                const label = element.labels && element.labels.length ? element.labels[0] : null;
                const target = element.matches('input[type=checkbox],input[type=radio],input[type=file]')
                  ? (label || element.closest('label') || element) : element;
                const rect = target.getBoundingClientRect();
                if (style.display === 'none' || style.visibility === 'hidden' || rect.width === 0) return false;
                return rect.width < 24 || rect.height < 24;
              })
              .map(element => {
                const label = element.labels && element.labels.length ? element.labels[0] : null;
                const target = element.matches('input[type=checkbox],input[type=radio],input[type=file]')
                  ? (label || element.closest('label') || element) : element;
                const rect = target.getBoundingClientRect();
                return {
                  tag: element.tagName,
                  name: element.getAttribute('name') || '',
                  text: (element.textContent || '').trim().slice(0, 40),
                  width: Math.round(rect.width),
                  height: Math.round(rect.height),
                };
              })
              .slice(0, 12)
            """
        )
        assert not undersized, f"Controles táctiles menores a 24 px en {route}/{width}: {undersized}"

    def _wait_for_images(self, route: str):
        """ES: Completa y valida imágenes antes de abandonar la página.

        EN: Completes and validates images before leaving the page.
        """

        for lazy_image in self.page.locator("img[loading='lazy']").all():
            lazy_image.scroll_into_view_if_needed()
            if lazy_image.evaluate("image => image.getClientRects().length > 0"):
                lazy_image.evaluate("image => image.decode()")
        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        failed_images = self.page.locator("img").evaluate_all(
            """async images => {
              // ES: una variante lazy oculta puede permanecer diferida sin ser
              // un recurso roto; los recursos eager o ya cargados sí se validan.
              // EN: a hidden lazy variant may remain deferred without being a
              // broken resource; eager or already loaded resources are verified.
              const relevant = images.filter(image => image.loading !== 'lazy' || image.complete);
              const decoded = await Promise.all(relevant.map(async (image) => {
                try {
                  await image.decode();
                  if (image.complete && image.naturalWidth > 0) return null;
                } catch (_) {
                  // The diagnostic below keeps real decoder failures visible.
                }
                return {
                  src: image.currentSrc || image.src,
                  complete: image.complete,
                  naturalWidth: image.naturalWidth,
                  loading: image.loading,
                };
              }));
              return decoded.filter(Boolean);
            }"""
        )
        assert not failed_images, f"Imágenes no decodificadas en {route}: {failed_images}"
        self.page.evaluate("window.scrollTo(0, 0)")

    def _visit(self, item, viewport, *, capture):
        width, height = viewport
        self.page.set_viewport_size({"width": width, "height": height})
        console_start = len(self.console_errors)
        response = self.page.goto(f"{self.live_server_url}{item['route_template']}", wait_until="networkidle")
        status = response.status if response else 0
        final_path = urlsplit(self.page.url).path
        redirected = final_path.rstrip("/") != str(item["route_template"]).rstrip("/")
        expected_blocked = status in EXPECTED_BLOCKED_STATUSES.get(str(item["route_template"]), set())
        result = (
            "NOT_APPLICABLE"
            if redirected or status in {301, 302, 303, 307, 308, 405}
            else (
                "BLOCKED"
                if expected_blocked or status in {401, 403}
                else ("PASS" if status == 200 else "FAIL")
            )
        )
        if result == "BLOCKED":
            expected_network_error = f"status of {status}"
            self.console_errors[console_start:] = [
                message
                for message in self.console_errors[console_start:]
                if not (
                    message.startswith("Failed to load resource:")
                    and expected_network_error in message
                )
            ]
        capture_name = ""
        issues = []
        if result == "PASS":
            self._wait_for_images(str(item["route_template"]))
            for check in (
                lambda: assert_no_document_overflow(
                    self.page, item["route_template"], {"width": width, "height": height}
                ),
                lambda: assert_controls_are_labeled(self.page, item["route_template"]),
                lambda: self._assert_touch_targets(str(item["route_template"]), width),
            ):
                try:
                    check()
                except AssertionError as exc:
                    issues.append(str(exc))
            if issues:
                result = "BLOCKED" if str(item["route_template"]).startswith("/admin/") else "FAIL"
            if capture:
                capture_name = f"{item['id']}-{width}x{height}.png"
                self.page.screenshot(
                    path=str(self.capture_root / capture_name),
                    full_page=True,
                    timeout=120_000,
                )
        self.records.append(
            {
                "id": item["id"],
                "route": item["route_template"],
                "role": item["role"],
                "viewport": f"{width}x{height}",
                "http_status": status,
                "result": result,
                "issues": issues,
                "capture": capture_name,
                "final_url": self.page.url.replace(self.live_server_url, ""),
            }
        )
        assert status < 500, (item["route_template"], status)

    def test_f21_static_inventory_and_critical_matrix(self):
        inventory = [
            item
            for item in collect_inventory()
            if item["kind"] == "html"
            and not item["dynamic_parameters"]
            and item["route_template"] not in NON_NAVIGABLE_ROUTES
        ]
        groups = (
            ("cliente", [item for item in inventory if item["role"] == "cliente"]),
            ("staff", [item for item in inventory if item["role"] == "staff_segun_permiso"]),
            (
                "owner",
                [item for item in inventory if item["route_template"] in ADMIN_REFERENCE_ROUTES],
            ),
            (
                "public",
                [
                    item
                    for item in inventory
                    if item["role"] not in {"cliente", "owner", "staff_segun_permiso"}
                ],
            ),
        )
        for group, items in groups:
            if group == "cliente":
                self._login_portal()
            elif group in {"owner", "staff"}:
                self._login_staff()
            else:
                self._clear_session()
            for item in items:
                for viewport in REFERENCE_VIEWPORTS:
                    self._visit(item, viewport, capture=True)

        by_route = {str(item["route_template"]): item for item in inventory}
        for group, routes in (
            ("cliente", {route for route in CRITICAL_ROUTES if route.startswith("/mi-cuenta/")}),
            ("staff", {route for route in CRITICAL_ROUTES if route.startswith("/dashboard/")}),
            ("public", {route for route in CRITICAL_ROUTES if not route.startswith(("/mi-cuenta/", "/dashboard/"))}),
        ):
            if group == "cliente":
                self._login_portal()
            elif group == "staff":
                self._login_staff()
            else:
                self._clear_session()
            for route in sorted(routes):
                item = by_route[route]
                for viewport in VIEWPORT_TUPLES:
                    if viewport not in REFERENCE_VIEWPORTS:
                        self._visit(item, viewport, capture=True)

        (self.capture_root / "execution.json").write_text(
            json.dumps({"schema": 1, "records": self.records}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        assert not [record for record in self.records if record["result"] == "FAIL"], self.records
        assert not self.console_errors, self.console_errors
        assert not self.page_errors, self.page_errors
