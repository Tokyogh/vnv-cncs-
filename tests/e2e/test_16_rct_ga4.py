"""ES: Pruebas de red RCT para carga consentida y aislamiento de GA4.

EN: RCT network tests for consented GA4 loading and private-surface isolation.
"""

from __future__ import annotations

import pytest
from django.conf import settings

from apps.enterprise.models import CompanyPublicSettings
from apps.privacy.cookies import encode_cookie_preferences
from tests.e2e.helpers.base import VinovaE2EBase


pytestmark = pytest.mark.e2e


class TestRctGoogleAnalytics(VinovaE2EBase):
    def test_ga4_allowed_events_have_mobile_touch_targets(self):
        self.login(self.admin)
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.goto(f"{self.live_server_url}/dashboard/company/analytics/", wait_until="networkidle")

        labels = self.page.locator('input[name="ga4_allowed_events"]')
        assert labels.count() > 0
        sizes = labels.evaluate_all(
            """inputs => inputs.map(input => {
              const target = input.closest('label') || input;
              const rect = target.getBoundingClientRect();
              return {width: Math.round(rect.width), height: Math.round(rect.height)};
            })"""
        )
        assert all(size["width"] >= 24 and size["height"] >= 24 for size in sizes), sizes

    def test_ga4_network_is_public_consent_bound_and_failure_safe(self):
        public_settings, _created = CompanyPublicSettings.objects.get_or_create(company=self.company)
        public_settings.ga4_enabled = True
        public_settings.ga4_measurement_id = "G-PSW1MY7HB4"
        public_settings.ga4_allowed_events = ["page_view", "view_item"]
        public_settings.full_clean()
        public_settings.save()
        self.context.add_cookies(
            [
                {
                    "name": settings.VINOVA_COOKIE_CONSENT_NAME,
                    "value": encode_cookie_preferences(
                        preferences=False,
                        analytics=True,
                        external_media=False,
                    ),
                    "url": self.live_server_url,
                }
            ]
        )

        google_requests = []
        self.page.on(
            "request",
            lambda request: google_requests.append(request.url)
            if request.url.startswith("https://www.googletagmanager.com/")
            else None,
        )
        self.page.route("https://www.googletagmanager.com/**", lambda route: route.abort())

        self.page.goto(f"{self.live_server_url}/?q=private-looking-value", wait_until="load")
        self.page.wait_for_timeout(250)

        assert google_requests == ["https://www.googletagmanager.com/gtag/js?id=G-PSW1MY7HB4"]
        assert self.page.locator(".public-header").is_visible()
        page_views = self.page.evaluate(
            """() => window.dataLayer
              .filter(item => item && item[0] === 'event' && item[1] === 'page_view')
              .map(item => item[2])"""
        )
        assert len(page_views) == 1
        assert page_views[0]["page_location"] == f"{self.live_server_url}/"
        assert "private-looking-value" not in str(page_views)

        google_requests.clear()
        self.login(self.admin)
        self.page.goto(f"{self.live_server_url}/dashboard/company/analytics/", wait_until="load")
        self.page.wait_for_timeout(250)

        assert google_requests == []
        assert self.page.locator('meta[name="vinova-ga4"]').count() == 0
        assert self.page.locator("h1").inner_text() == "Google Analytics 4"
