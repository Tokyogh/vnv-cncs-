"""ES: Este módulo especifica regresiones ejecutables para el dominio de pruebas integrales.

EN: This module specifies executable regressions for the cross-domain tests domain.

Contexto existente / Existing context:
Regression coverage for 05 inventory in the e2e domain.
"""

from __future__ import annotations

import re
from decimal import Decimal

import pytest

from apps.inventory.models import BranchStock, InventoryItem
from tests.e2e.helpers.assertions import assert_no_document_overflow
from tests.e2e.helpers.base import VinovaE2EBase
from tests.e2e.helpers.forms import submit_and_wait_for_url, wait_for_database_object

pytestmark = pytest.mark.e2e


class TestInventoryFlow(VinovaE2EBase):
    def test_05_item_can_be_published_and_is_visible_in_public_catalog(self):
        self.item.description = "Repuesto elegible con existencias verificadas para consulta pública."
        self.item.save(update_fields=["description"])
        BranchStock.objects.create(
            branch=self.branch,
            item=self.item,
            quantity=Decimal("8.00"),
        )

        self.login()
        detail_url = f"{self.live_server_url}/dashboard/inventory/{self.item.pk}/"
        self.page.goto(detail_url, wait_until="networkidle")
        with self.page.expect_navigation(wait_until="networkidle"):
            self.page.get_by_role("button", name="Publicar en catálogo").click()
        self.item.refresh_from_db()
        assert self.item.is_public is True
        assert self.page.get_by_text("Publicado", exact=True).is_visible()

        for viewport in (
            {"width": 390, "height": 844},
            {"width": 1440, "height": 900},
        ):
            self.page.set_viewport_size(viewport)
            self.page.goto(f"{self.live_server_url}/repuestos/", wait_until="networkidle")
            card = self.page.locator(".part-public-card", has_text=self.item.name)
            assert card.count() == 1
            assert card.get_by_text("Disponible en sedes seleccionadas", exact=True).is_visible()
            assert_no_document_overflow(self.page, "/repuestos/", viewport)
            card.get_by_role("button", name="Ver disponibilidad").click()
            dialog = self.page.locator(f"#part-dialog-{self.item.pk}")
            assert dialog.is_visible()
            assert dialog.get_by_text(self.branch.name, exact=True).is_visible()
            assert dialog.evaluate("element => element.scrollWidth <= element.clientWidth + 2")
            dialog.get_by_role("button", name="Cerrar", exact=True).click()

    def test_05_inventory_item_and_stock_flow(self):
        self.login()
        self.page.goto(f"{self.live_server_url}/dashboard/inventory/new/")
        self.page.locator("select[name='category']").select_option(str(self.category.pk))
        self.page.locator("input[name='name']").fill("Aceite E2E")
        self.page.locator("input[name='sku']").fill("OIL-E2E-001")
        self.page.locator("select[name='item_type']").select_option(InventoryItem.ItemType.OIL)
        self.page.locator("input[name='unit']").fill("litro")
        self.page.locator("input[name='price']").fill("12.50")
        self.page.locator("input[name='cost']").fill("7.00")
        self.page.locator("select[name='status']").select_option(InventoryItem.Status.ACTIVE)
        track = self.page.locator("input[name='track_stock']")
        if not track.is_checked():
            track.check()
        submit_and_wait_for_url(
            self.page,
            self.page.get_by_role("button", name="Guardar artículo"),
            re.compile(r".*/dashboard/inventory/\d+/$"),
        )
        created = wait_for_database_object(
            lambda: InventoryItem.objects.get(sku="OIL-E2E-001"),
            description="el artículo de inventario E2E",
        )
        assert f"/dashboard/inventory/{created.pk}/" in self.page.url
        movement_form = self.page.locator("form.inventory-inline-form")
        assert movement_form.count() == 1
        movement_form.locator("select[name='branch']").select_option(str(self.branch.pk))
        movement_form.locator("select[name='movement_type']").select_option("in")
        movement_form.locator("input[name='quantity']").fill("15")
        movement_form.locator("input[name='reference']").fill("E2E-IN")
        submit_and_wait_for_url(
            self.page,
            movement_form.get_by_role("button", name="Guardar movimiento"),
            re.compile(rf".*/dashboard/inventory/{created.pk}/$"),
        )
        created.refresh_from_db()
        assert created.stock_records.get(branch=self.branch).quantity == Decimal("15.00")

    def test_05_stock_minimum_input_keeps_html5_numeric_format(self):
        stock = BranchStock.objects.create(
            branch=self.branch,
            item=self.item,
            quantity=Decimal("4.00"),
            minimum_stock=Decimal("0.00"),
        )
        self.login()
        detail_url = f"{self.live_server_url}/dashboard/inventory/{self.item.pk}/"
        self.page.goto(detail_url, wait_until="networkidle")

        stock_form = self.page.locator("form.inventory-stock-settings-form")
        assert stock_form.count() == 1
        minimum_input = stock_form.locator("input[name='minimum_stock']")
        assert minimum_input.input_value() == "0.00"
        assert "," not in minimum_input.input_value()
        assert minimum_input.evaluate("el => el.validity.valid") is True

        def submit_minimum(raw_value: str, expected: str) -> None:
            minimum_input.fill(raw_value)
            assert minimum_input.evaluate("el => el.validity.valid") is True
            with self.page.expect_navigation(wait_until="networkidle"):
                stock_form.get_by_role("button", name="Actualizar").click()
            stock.refresh_from_db()
            assert stock.minimum_stock == Decimal(expected)
            persisted = self.page.locator("input[name='minimum_stock']")
            assert persisted.input_value() == expected
            assert "," not in persisted.input_value()
            assert persisted.evaluate("el => el.validity.valid") is True

        submit_minimum("1000", "1000.00")
        submit_minimum("325239.96", "325239.96")

        blocked = self.page.locator("input[name='minimum_stock']")
        blocked.fill("-1")
        assert blocked.evaluate("el => el.validity.valid") is False
        stock_form.get_by_role("button", name="Actualizar").click()
        self.page.wait_for_timeout(300)
        blocked.evaluate("el => { el.value = 'abc'; }")
        assert blocked.input_value() == ""
        assert blocked.evaluate("el => el.validity.valid") is False
        stock.refresh_from_db()
        assert stock.minimum_stock == Decimal("325239.96")
        assert self.page.url == detail_url
