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
