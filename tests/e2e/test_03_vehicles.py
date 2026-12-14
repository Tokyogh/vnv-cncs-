"""ES: Este módulo especifica regresiones ejecutables para el dominio de pruebas integrales.

EN: This module specifies executable regressions for the cross-domain tests domain.

Contexto existente / Existing context:
Regression coverage for 03 vehicles in the e2e domain.
"""

from __future__ import annotations

import re
from decimal import Decimal

import pytest

from apps.accounts.models import PermissionCode, Role, User, UserRole
from apps.branches.models import Branch
from apps.vehicles.models import Vehicle
from tests.e2e.helpers.assertions import assert_no_document_overflow
from tests.e2e.helpers.base import VinovaE2EBase
from tests.e2e.helpers.forms import submit_and_wait_for_url, wait_for_database_object

pytestmark = pytest.mark.e2e


class TestVehicleFlow(VinovaE2EBase):
    def test_03_public_modal_contains_long_content_without_horizontal_overflow(self):
        self.brand.name = "Marca Comercial VINOVA de Extensión Controlada"
        self.brand.save(update_fields=["name"])
        self.vehicle_model.name = "Modelo Utilitario de Cabina Extendida"
        self.vehicle_model.save(update_fields=["name"])
        self.vehicle.version = "Edición Profesional 4x4 Superlarga"
        self.vehicle.description = (
            "Vehículo para operación comercial con una descripción extensa que debe "
            "adaptarse sin empujar los controles fuera del cuadro. "
            "PALABRAEXTREMADAMENTELARGASINSEPARADORES1234567890"
        )
        self.vehicle.price = Decimal("51961.00")
        self.vehicle.save(update_fields=["version", "description", "price"])

        for viewport in (
            {"width": 390, "height": 844},
            {"width": 768, "height": 1024},
            {"width": 1440, "height": 900},
        ):
            self.page.set_viewport_size(viewport)
            self.page.goto(f"{self.live_server_url}/vehicles/", wait_until="networkidle")
            opener = self.page.locator("button[hx-get$='/modal/']").first
            opener.click()
            modal = self.page.locator(".vehicle-modal")
            modal.wait_for(state="visible")

            assert modal.get_by_text("$51.961,00", exact=True).is_visible()
            assert self.page.locator(".vehicle-modal .modal-price").evaluate(
                "element => getComputedStyle(element).textAlign === 'left'"
            )
            assert self.page.locator(".vehicle-modal").evaluate(
                "element => element.scrollWidth <= element.clientWidth + 2"
            )
            assert self.page.locator(".vehicle-modal-aside").evaluate(
                """
                element => {
                  const parent = document.querySelector('.vehicle-modal').getBoundingClientRect();
                  const rect = element.getBoundingClientRect();
                  return rect.left >= parent.left - 2 && rect.right <= parent.right + 2;
                }
                """
            )
            assert self.page.locator(".vehicle-modal .modal-badges").evaluate(
                """
                element => {
                  const brand = document.querySelector('.vehicle-modal-aside > .eyebrow').getBoundingClientRect();
                  const badges = element.getBoundingClientRect();
                  return brand.bottom <= badges.top + 1;
                }
                """
            )
            gallery_tab = modal.get_by_role("tab", name="Galería")
            gallery_tab.focus()
            gallery_tab.press("ArrowRight")
            assert modal.get_by_role("tab", name="Vista 3D / Slide").get_attribute("aria-selected") == "true"
            modal.get_by_role("tab", name="Partes y especificaciones").click()
            assert modal.locator("[data-modal-panel='specs']").is_visible()
            assert_no_document_overflow(self.page, "/vehicles/ modal", viewport)
            if viewport["width"] == 390:
                modal.press("Escape")
            else:
                self.page.get_by_role("button", name="Cerrar ficha del vehículo").click()
            assert opener.evaluate("element => element === document.activeElement")

    def test_03_vehicle_creation_flow(self):
        self.login()
        self.page.goto(f"{self.live_server_url}/dashboard/vehicles/new/")
        self.page.locator("select[name='brand']").select_option(str(self.brand.pk))
        self.page.locator("select[name='model']").select_option(str(self.vehicle_model.pk))
        self.page.locator("select[name='branch']").select_option(str(self.branch.pk))
        self.page.locator("input[name='year']").fill("2025")
        self.page.locator("input[name='version']").fill("E2E Edition")
        self.page.locator("input[name='vin']").fill("VINQA000000000002")
        self.page.locator("input[name='price']").fill("42000")
        self.page.locator("select[name='status']").select_option(Vehicle.Status.AVAILABLE)
        submit_and_wait_for_url(
            self.page,
            self.page.get_by_role("button", name="Guardar vehículo"),
            re.compile(r".*/dashboard/vehicles/\d+/$"),
        )
        created = wait_for_database_object(
            lambda: Vehicle.objects.get(vin="VINQA000000000002"),
            description="el vehículo E2E",
        )
        assert f"/dashboard/vehicles/{created.pk}/" in self.page.url

    def test_03_cross_branch_commercial_inventory_is_responsive_and_read_only(self):
        sales_branch = Branch.objects.create(
            company=self.company,
            name="Sucursal Vendedora QA",
            code="QA-VENDEDORA",
            branch_type=Branch.BranchType.DEALERSHIP,
            city="Guayaquil",
        )
        permissions = []
        for code in ("dashboard.view", "vehicles.view"):
            permission, _ = PermissionCode.objects.get_or_create(
                code=code,
                defaults={"module": code.split(".")[0], "name": code},
            )
            permissions.append(permission)
        role = Role.objects.create(code="vendedor_vehiculos_qa", name="Vendedor vehículos QA")
        role.permissions.add(*permissions)
        seller = User.objects.create_user(
            username="qa-vendedor-vehiculos",
            email="qa-vendedor-vehiculos@example.com",
            password=self.password,
            branch=sales_branch,
        )
        UserRole.objects.create(user=seller, role=role, branch=sales_branch)

        self.login(seller)
        self.page.goto(f"{self.live_server_url}/dashboard/vehicles/")
        self.page.wait_for_load_state("networkidle")

        row = self.page.locator("tbody tr", has_text="Tunland QA")
        assert row.count() == 1
        assert row.locator('td[data-label="Sucursal"]', has_text="Matriz QA").is_visible()
        assert row.get_by_text("Consulta comercial").is_visible()
        assert row.get_by_text("Disponible", exact=True).is_visible()
        assert row.get_by_role("link", name="Gestionar").count() == 0
        assert self.vehicle.vin not in row.inner_text()

        self.page.locator("select[name='visibility']").select_option("other_branches")
        # ES: Vincula la espera al envío para que WebKit no valide la URL
        # anterior antes de que comience la navegación del formulario GET.
        # EN: Tie the wait to submission so WebKit cannot validate the old URL
        # before the GET form navigation starts.
        with self.page.expect_navigation(wait_until="networkidle"):
            self.page.get_by_role("button", name="Aplicar", exact=True).click()
        assert "visibility=other_branches" in self.page.url

        available_card = self.page.locator("a.metric-card", has_text="Disponibles")
        with self.page.expect_navigation(wait_until="networkidle"):
            available_card.click()
        assert "status=available" in self.page.url
        assert available_card.get_attribute("aria-current") == "page"

        for width, height in ((320, 900), (390, 844), (768, 1024), (1440, 900)):
            self.page.set_viewport_size({"width": width, "height": height})
            assert self.page.evaluate(
                "document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"
            )
            assert self.page.locator("a.metric-card", has_text="Disponibles").is_visible()
            sort_field = self.page.locator("select[name='sort']")
            apply_button = self.page.get_by_role("button", name="Aplicar", exact=True)
            assert sort_field.is_visible() and apply_button.is_visible()
            assert self.page.evaluate(
                """
                () => {
                  const first = document.querySelector("select[name='sort']").getBoundingClientRect();
                  const second = [...document.querySelectorAll('button')]
                    .find(button => button.textContent.trim() === 'Aplicar')
                    .getBoundingClientRect();
                  return first.right <= second.left || second.right <= first.left
                    || first.bottom <= second.top || second.bottom <= first.top;
                }
                """
            )
