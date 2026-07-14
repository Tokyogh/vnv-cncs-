from __future__ import annotations

import pytest

from tests.e2e.helpers.base import VinovaE2EBase

pytestmark = pytest.mark.e2e


class TestAuthenticationAndNavigation(VinovaE2EBase):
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
