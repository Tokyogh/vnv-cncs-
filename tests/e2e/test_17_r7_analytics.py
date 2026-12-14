"""ES: Valida filtros temporales y responsive del centro BI de R7.

EN: Validates R7 BI temporal filters and responsive behavior.
"""

import re

import pytest

from tests.e2e.helpers.base import VinovaE2EBase
from tests.e2e.helpers.assertions import assert_controls_are_labeled, assert_no_document_overflow

pytestmark = pytest.mark.e2e


class TestR7AnalyticsFilters(VinovaE2EBase):
    def test_17_r7_temporal_presets_crm_and_errors_are_actionable(self):
        self.login(self.admin)
        self.page.set_viewport_size({"width": 320, "height": 900})
        response = self.page.goto(f"{self.live_server_url}/dashboard/analytics/")
        assert response is not None and response.status == 200
        assert self.page.get_by_role("heading", name="Analítica comercial").is_visible()
        assert self.page.get_by_role("heading", name="Operaciones por estado").is_visible()
        assert self.page.get_by_text("Contactos captados", exact=True).is_visible()
        assert self.page.get_by_role("heading", name="Actividad CRM agregada").is_visible()
        assert self.page.get_by_role("heading", name="Clientes nuevos por estado").is_visible()
        assert self.page.get_by_role("heading", name="Embudo comercial", exact=True).is_visible()
        assert self.page.get_by_role("heading", name="Facturación y documentos").is_visible()
        charts = self.page.locator("[data-bi-chart]")
        assert charts.count() == 4
        assert all(chart.is_visible() for chart in charts.all())
        assert self.page.locator('[data-bi-chart="monthly-sales"] .analytics-column-chart').is_visible()
        assert self.page.locator('[data-bi-chart="branch-sales"] .analytics-bar-chart').is_visible()
        assert self.page.locator('[data-bi-chart="lead-sources"] .analytics-donut').is_visible()
        assert self.page.locator('[data-bi-chart="sales-funnel"] .analytics-funnel').is_visible()
        for width in (320, 360, 375, 390, 430, 768, 1024, 1440):
            viewport = {"width": width, "height": 900}
            self.page.set_viewport_size(viewport)
            assert_no_document_overflow(self.page, "/dashboard/analytics/", viewport)
            assert_controls_are_labeled(self.page, "/dashboard/analytics/")

        evidence_root = self.artifact_root / "r143-analytics"
        evidence_root.mkdir(parents=True, exist_ok=True)
        self.page.set_viewport_size({"width": 1440, "height": 1000})
        self.page.screenshot(path=str(evidence_root / "analytics-light.png"), full_page=True)
        self.page.evaluate("document.documentElement.dataset.theme = 'dark'")
        self.page.screenshot(path=str(evidence_root / "analytics-dark.png"), full_page=True)
        self.page.evaluate("document.documentElement.dataset.theme = 'light'")

        # ES: El id del control evita colisionar con el aria-label descriptivo del gráfico por periodo.
        # EN: The control id avoids colliding with the descriptive aria-label of the period chart.
        self.page.locator(".analytics-advanced-filters summary").click()
        self.page.locator("#id_period").select_option("previous_quarter")
        self.page.get_by_label("Agrupación").select_option("quarter")
        self.page.get_by_label("Estado comercial").select_option("sold")
        self.page.get_by_label("Tipo de operación").select_option("sale")
        self.page.get_by_role("button", name="Actualizar").click()
        trend_basis = self.page.get_by_text("Agrupación trimestral")
        trend_basis.wait_for(state="visible")
        assert "period=previous_quarter" in self.page.url
        assert "granularity=quarter" in self.page.url
        assert "sale_status=sold" in self.page.url
        assert "operation_kind=sale" in self.page.url
        assert trend_basis.is_visible()

        self.page.locator("#id_period").select_option("custom")
        self.page.get_by_label("Desde").fill("2026-11-26")
        self.page.get_by_label("Hasta").fill("2026-11-25")
        self.page.get_by_role("button", name="Actualizar").click()
        error = self.page.get_by_text("La fecha final debe ser posterior a la inicial.")
        error.wait_for(state="visible")
        assert error.is_visible()
        assert self.page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")

    def test_17_r7_html5_date_filters_use_iso_values(self):
        self.login(self.admin)
        self.page.goto(f"{self.live_server_url}/dashboard/analytics/", wait_until="networkidle")

        for name in ("start_date", "end_date"):
            control = self.page.locator(f"input[name='{name}']")
            assert control.count() == 1
            assert control.get_attribute("type") == "date"
            value = control.input_value()
            assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", value), (name, value)
            assert "/" not in value
            assert control.evaluate("el => el.validity.valid") is True

        self.page.locator("input[name='start_date']").fill("2026-11-01")
        self.page.locator("input[name='end_date']").fill("2026-11-25")
        self.page.locator("#id_period").select_option("custom")
        self.page.get_by_role("button", name="Actualizar").click()
        self.page.wait_for_load_state("networkidle")

        assert "start_date=2026-11-01" in self.page.url
        assert "end_date=2026-11-25" in self.page.url
        start = self.page.locator("input[name='start_date']")
        end = self.page.locator("input[name='end_date']")
        assert start.input_value() == "2026-11-01"
        assert end.input_value() == "2026-11-25"
        assert "/" not in start.input_value()
        assert "/" not in end.input_value()
