from __future__ import annotations

import pytest

from tests.e2e.helpers.assertions import assert_controls_are_labeled, assert_no_document_overflow
from tests.e2e.helpers.base import VinovaE2EBase

pytestmark = pytest.mark.e2e


class TestResponsiveKeyboardAndAccessibility(VinovaE2EBase):
    def test_10_responsive_keyboard_and_accessibility_basics(self):
        self.login()
        pages = ["/dashboard/customers/", "/dashboard/sales/", "/dashboard/inventory/"]
        viewports = (
            {"width": 390, "height": 844},
            {"width": 768, "height": 1024},
            {"width": 1440, "height": 900},
        )
        for viewport in viewports:
            self.page.set_viewport_size(viewport)
            for route in pages:
                self.page.goto(f"{self.live_server_url}{route}")
                assert_no_document_overflow(self.page, route, viewport)
                assert_controls_are_labeled(self.page, route)
        self.page.goto(f"{self.live_server_url}/dashboard/customers/")
        self.page.keyboard.press("Tab")
        assert self.page.locator(":focus").count() == 1

    def test_11_staff_mobile_shell_drawer_and_primary_content(self):
        self.login()
        routes = [
            "/dashboard/admin/",
            "/dashboard/vehicles/",
            "/dashboard/inventory/",
            "/dashboard/leads/",
            "/dashboard/sales/",
            "/dashboard/invoices/",
            "/accounts/users/",
        ]
        for width in (320, 360, 390, 430, 768):
            viewport = {"width": width, "height": 844 if width < 600 else 1024}
            self.page.set_viewport_size(viewport)
            for route in routes:
                self.page.goto(f"{self.live_server_url}{route}")
                assert_no_document_overflow(self.page, route, viewport)
                assert self.page.locator("#staff-sidebar").get_attribute("aria-hidden") == "true"
                topbar = self.page.locator(".topbar").bounding_box()
                assert topbar is not None and topbar["y"] < viewport["height"]

        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.goto(f"{self.live_server_url}/dashboard/admin/")
        menu = self.page.get_by_role("button", name="Menú", exact=True)
        menu.click()
        assert menu.get_attribute("aria-expanded") == "true"
        assert self.page.locator("#staff-sidebar").get_attribute("aria-hidden") == "false"
        assert self.page.locator("body").evaluate("element => element.classList.contains('drawer-open')")
        self.page.get_by_role("button", name="Cerrar menú").click()
        assert menu.get_attribute("aria-expanded") == "false"
        menu.click()
        self.page.locator('[data-drawer-overlay="staff-sidebar"]').click(position={"x": 380, "y": 400})
        assert menu.get_attribute("aria-expanded") == "false"
        menu.click()
        self.page.keyboard.press("Escape")
        assert menu.get_attribute("aria-expanded") == "false"
        assert menu.evaluate("element => element === document.activeElement")

    def test_12_public_mobile_navigation_drawer(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.goto(f"{self.live_server_url}/")
        menu = self.page.get_by_role("button", name="Menú", exact=True)
        drawer = self.page.locator("#public-nav-drawer")

        assert drawer.get_attribute("aria-hidden") == "true"
        menu.click()
        assert drawer.get_attribute("aria-hidden") == "false"
        assert drawer.get_by_role("link", name="Vehículos", exact=True).is_visible()
        self.page.keyboard.press("Escape")
        assert drawer.get_attribute("aria-hidden") == "true"
        assert menu.evaluate("element => element === document.activeElement")
        assert_no_document_overflow(self.page, "/", {"width": 390, "height": 844})
