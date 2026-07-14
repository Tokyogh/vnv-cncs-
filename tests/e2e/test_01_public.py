from __future__ import annotations

import re

import pytest

from apps.leads.models import Lead
from tests.e2e.helpers.base import VinovaE2EBase
from tests.e2e.helpers.forms import submit_and_wait_for_url, submit_form_and_wait_for_url

pytestmark = pytest.mark.e2e


class TestPublicCatalogAndRequests(VinovaE2EBase):
    def test_01_public_catalog_and_requests(self):
        self.page.goto(f"{self.live_server_url}/")
        assert self.page.get_by_role("main").is_visible()
        self.page.goto(f"{self.live_server_url}/vehicles/")
        assert self.page.locator("input[name='q']").count() == 1
        self.page.locator("input[name='q']").fill("Tunland")
        submit_form_and_wait_for_url(
            self.page,
            self.page.locator("form").first,
            re.compile(r".*/vehicles/\?.*q=Tunland.*"),
        )
        assert "Tunland QA" in self.page.locator("body").inner_text()

        self.page.goto(f"{self.live_server_url}/leads/request/")
        self.page.locator("select[name='request_type']").select_option(Lead.RequestType.INFORMATION)
        self.page.locator("input[name='full_name']").fill("Cliente Público QA")
        self.page.locator("input[name='email']").fill("publico.qa@example.com")
        consent = self.page.locator("input[name='consent_data_processing']")
        if consent.count():
            consent.check()
        submit_and_wait_for_url(
            self.page,
            self.page.get_by_role("button", name="Enviar solicitud"),
            re.compile(r".*/leads/request/success/.*"),
        )

        self.page.wait_for_function("() => window.location.pathname.startsWith('/leads/request/success/')")

        assert Lead.objects.filter(email="publico.qa@example.com", full_name="Cliente Público QA").exists()
        assert self.page.locator('[data-testid="lead-request-success"]').is_visible()
        assert self.page.get_by_role("heading", name="Gracias por contactarnos").is_visible()
