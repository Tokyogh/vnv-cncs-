from __future__ import annotations

import os
import tempfile
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.utils import timezone
from playwright.sync_api import Browser, Page, sync_playwright

from apps.accounts.models import PermissionCode, Role, User, UserRole
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.documents.models import PrivateDocument
from apps.inventory.models import InventoryCategory, InventoryItem
from apps.leads.models import Lead
from apps.sales.models import SaleRecord
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel

os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")

pytestmark = [
    pytest.mark.e2e,
    pytest.mark.skipif(os.getenv("VINOVA_E2E_ACTIVE") != "1", reason="E2E se ejecuta solo mediante Vinova QA Bot"),
]


class VinovaFunctionalFlowsE2E(StaticLiveServerTestCase):
    """Recorridos E2E de los flujos empresariales críticos.

    La suite usa la interfaz web real, CSRF, sesiones y permisos. Los datos viven
    únicamente en la base de pruebas creada por Django.
    """

    host = "127.0.0.1"
    password = "Vinova-QA-Password-2026!"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.browser_name = os.getenv("VINOVA_E2E_BROWSER", "chromium")
        cls.artifact_root = Path(os.getenv("VINOVA_E2E_ARTIFACT_ROOT", "run/qa/e2e")) / cls.browser_name
        cls.artifact_root.mkdir(parents=True, exist_ok=True)
        cls.playwright = sync_playwright().start()
        browser_type = getattr(cls.playwright, cls.browser_name)
        launch_kwargs = {"headless": True}
        if cls.browser_name == "chromium":
            launch_kwargs["args"] = ["--no-sandbox"]
            executable_path = os.getenv("VINOVA_E2E_EXECUTABLE_PATH", "")
            if not executable_path and Path("/usr/bin/chromium").exists():
                executable_path = "/usr/bin/chromium"
            if executable_path:
                launch_kwargs["executable_path"] = executable_path
        cls.browser: Browser = browser_type.launch(**launch_kwargs)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        super().tearDownClass()

    def setUp(self):
        self.company = Company.objects.create(
            legal_name="Vinova QA Motors S.A.",
            commercial_name="Vinova QA",
            ruc="1799999999001",
        )
        self.branch = Branch.objects.create(
            company=self.company,
            name="Matriz QA",
            code="QA-MTR",
            branch_type=Branch.BranchType.DEALERSHIP,
            city="Quito",
        )
        self.admin = User.objects.create_superuser(
            username="qa-admin",
            email="qa-admin@example.com",
            password=self.password,
            branch=self.branch,
        )
        self.brand = VehicleBrand.objects.create(name="Foton QA")
        self.vehicle_model = VehicleModel.objects.create(brand=self.brand, name="Tunland QA")
        self.vehicle = Vehicle.objects.create(
            brand=self.brand,
            model=self.vehicle_model,
            branch=self.branch,
            year=2026,
            version="G7",
            vin="VINQA000000000001",
            public_slug="foton-tunland-qa",
            status=Vehicle.Status.AVAILABLE,
            published_at=timezone.now(),
            price=Decimal("35000.00"),
            short_description="Vehículo QA disponible",
        )
        self.customer = Customer.objects.create(
            first_name="Elena",
            last_name="Pruebas",
            identification_number="0912345678",
            email="elena.qa@example.com",
            phone="0999999999",
            assigned_branch=self.branch,
            assigned_advisor=self.admin,
        )
        self.category = InventoryCategory.objects.create(name="Accesorios QA", slug="accesorios-qa")
        self.item = InventoryItem.objects.create(
            category=self.category,
            name="Kit QA",
            sku="KIT-QA-001",
            item_type=InventoryItem.ItemType.ACCESSORY,
            price=Decimal("80.00"),
            cost=Decimal("50.00"),
        )
        record_video = os.getenv("VINOVA_E2E_RECORD_VIDEO", "False").lower() in {"1", "true", "yes"}
        kwargs = {"viewport": {"width": 1440, "height": 1000}, "locale": "es-EC"}
        if record_video:
            kwargs["record_video_dir"] = str(self.artifact_root / "videos")
        self.context = self.browser.new_context(**kwargs)
        self.context.tracing.start(screenshots=True, snapshots=True, sources=True)
        self.page: Page = self.context.new_page()

    def tearDown(self):
        safe_name = self.id().rsplit(".", 1)[-1]
        destination = self.artifact_root / safe_name
        destination.mkdir(parents=True, exist_ok=True)
        try:
            self.page.screenshot(path=str(destination / "final.png"), full_page=True)
        finally:
            self.context.tracing.stop(path=str(destination / "trace.zip"))
            self.context.close()

    def login(self, user: User | None = None):
        user = user or self.admin
        self.page.goto(f"{self.live_server_url}/accounts/login/")
        self.page.locator("input[name='username']").fill(user.username)
        self.page.locator("input[name='password']").fill(self.password)
        self.page.get_by_role("button", name="Ingresar").click()
        self.page.wait_for_function("() => window.location.pathname.startsWith('/dashboard/')")
        self.page.wait_for_load_state("networkidle")

        assert self.page.locator("#main-content").is_visible()
        assert self.page.locator("nav[aria-label='Navegación interna']").is_visible()
        assert self.page.get_by_role("button", name="Salir").is_visible()
        assert self.page.locator("input[name='username']").count() == 0
        assert self.page.locator("input[name='password']").count() == 0

    def test_01_public_catalog_and_requests(self):
        self.page.goto(f"{self.live_server_url}/")
        assert self.page.get_by_role("main").is_visible()
        self.page.goto(f"{self.live_server_url}/vehicles/")
        assert self.page.locator("input[name='q']").count() == 1
        self.page.locator("input[name='q']").fill("Tunland")
        self.page.locator("form").first.evaluate("form => form.submit()")
        self.page.wait_for_load_state("networkidle")
        assert "Tunland QA" in self.page.locator("body").inner_text()

        self.page.goto(f"{self.live_server_url}/leads/request/")
        self.page.locator("select[name='request_type']").select_option(Lead.RequestType.INFORMATION)
        self.page.locator("input[name='full_name']").fill("Cliente Público QA")
        self.page.locator("input[name='email']").fill("publico.qa@example.com")
        consent = self.page.locator("input[name='consent_data_processing']")
        if consent.count():
            consent.check()
        self.page.get_by_role("button", name="Enviar solicitud").click()
        self.page.wait_for_function("() => window.location.pathname.startsWith('/leads/request/success/')")
        self.page.wait_for_load_state("networkidle")

        assert Lead.objects.filter(email="publico.qa@example.com", full_name="Cliente Público QA").exists()
        assert self.page.locator('[data-testid="lead-request-success"]').is_visible()
        assert self.page.get_by_role("heading", name="Gracias por contactarnos").is_visible()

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
        self.page.get_by_role("button", name="Guardar vehículo").click()
        self.page.wait_for_load_state("networkidle")
        assert Vehicle.objects.filter(vin="VINQA000000000002").exists()
        assert "/dashboard/vehicles/" in self.page.url

    def test_04_customer_creation_flow(self):
        self.login()
        self.page.goto(f"{self.live_server_url}/dashboard/customers/new/")
        self.page.locator("select[name='customer_type']").select_option(Customer.CustomerType.NATURAL)
        self.page.locator("input[name='identification_number']").fill("0922222222")
        self.page.locator("input[name='first_name']").fill("María")
        self.page.locator("input[name='last_name']").fill("E2E")
        self.page.locator("input[name='email']").fill("maria.e2e@example.com")
        self.page.locator("input[name='phone']").fill("0988888888")
        self.page.locator("select[name='assigned_branch']").select_option(str(self.branch.pk))
        self.page.get_by_role("button", name="Guardar cliente").click()
        self.page.wait_for_load_state("networkidle")
        assert Customer.objects.filter(email="maria.e2e@example.com").exists()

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
        self.page.get_by_role("button", name="Guardar artículo").click()
        self.page.wait_for_load_state("networkidle")
        created = InventoryItem.objects.get(sku="OIL-E2E-001")
        self.page.goto(f"{self.live_server_url}/dashboard/inventory/{created.pk}/stock/new/")
        self.page.locator("select[name='branch']").select_option(str(self.branch.pk))
        self.page.locator("select[name='movement_type']").select_option("in")
        self.page.locator("input[name='quantity']").fill("15")
        self.page.locator("input[name='reference']").fill("E2E-IN")
        self.page.get_by_role("button").last.click()
        self.page.wait_for_load_state("networkidle")
        assert created.branch_stocks.get(branch=self.branch).quantity == Decimal("15.00")

    def test_06_crm_sales_and_invoice_flow(self):
        self.login()
        self.page.goto(f"{self.live_server_url}/dashboard/leads/new/")
        self.page.locator("select[name='request_type']").select_option(Lead.RequestType.QUOTE)
        self.page.locator("select[name='status']").select_option(Lead.Status.NEW)
        self.page.locator("select[name='priority']").select_option(Lead.Priority.HIGH)
        self.page.locator("select[name='source']").select_option(Lead.Source.SHOWROOM)
        self.page.locator("input[name='full_name']").fill("Prospecto E2E")
        self.page.locator("input[name='email']").fill("prospecto.e2e@example.com")
        self.page.locator("select[name='branch']").select_option(str(self.branch.pk))
        self.page.get_by_role("button", name="Guardar lead").click()
        self.page.wait_for_load_state("networkidle")
        assert Lead.objects.filter(email="prospecto.e2e@example.com").exists()

        self.page.goto(f"{self.live_server_url}/dashboard/sales/new/")
        self.page.locator("select[name='kind']").select_option(SaleRecord.Kind.QUOTE)
        self.page.locator("select[name='customer']").select_option(str(self.customer.pk))
        self.page.locator("select[name='branch']").select_option(str(self.branch.pk))
        self.page.locator("select[name='advisor']").select_option(str(self.admin.pk))
        self.page.locator("select[name='vehicle']").select_option(str(self.vehicle.pk))
        self.page.locator("select[name='source']").select_option(SaleRecord.Source.SHOWROOM)
        self.page.locator("input[name='vehicle_price']").fill("35000")
        self.page.locator("input[name='tax_rate']").fill("15")
        self.page.locator("input[name='valid_until']").fill((timezone.localdate() + timedelta(days=7)).isoformat())
        self.page.get_by_role("button").last.click()
        self.page.wait_for_load_state("networkidle")
        sale = SaleRecord.objects.get(customer=self.customer)
        assert sale.status == SaleRecord.Status.QUOTED

        sale.status = SaleRecord.Status.SOLD
        sale.total = Decimal("40250.00")
        sale.balance_due = sale.total
        sale.save(update_fields=["status", "total", "balance_due"])
        self.page.goto(f"{self.live_server_url}/dashboard/invoices/new/?sale={sale.pk}")
        self.page.locator("select[name='sale']").select_option(str(sale.pk))
        self.page.locator("input[name='issue_date']").fill(timezone.localdate().isoformat())
        self.page.get_by_role("button", name="Crear borrador").click()
        self.page.wait_for_load_state("networkidle")
        assert sale.invoices.exists()

    def test_07_documents_reports_imports_and_help(self):
        self.login()
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as handle:
            handle.write(
                b"%PDF-1.4\n"
                b"1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
                b"2 0 obj<</Type/Pages/Count 0>>endobj\n"
                b"trailer<</Root 1 0 R>>\n%%EOF\n"
            )
            upload_path = handle.name
        try:
            self.page.goto(f"{self.live_server_url}/dashboard/documents/upload/")
            self.page.locator("input[name='title']").fill("Documento E2E")
            self.page.locator("select[name='document_type']").select_option("other")
            self.page.locator("input[name='file']").set_input_files(upload_path)
            self.page.locator("select[name='branch']").select_option(str(self.branch.pk))
            self.page.get_by_role("button", name="Guardar documento").click()
            self.page.wait_for_load_state("networkidle")
            document = PrivateDocument.objects.get(title="Documento E2E")
            assert document.branch_id == self.branch.pk
            assert f"/dashboard/documents/{document.pk}/" in self.page.url
            assert self.page.get_by_role("heading", name="Documento E2E").is_visible()
        finally:
            Path(upload_path).unlink(missing_ok=True)

        for route in [
            "/dashboard/reports/",
            "/dashboard/imports/",
            "/dashboard/integrations/",
            "/dashboard/help/",
            "/dashboard/quality/",
        ]:
            response = self.page.goto(f"{self.live_server_url}{route}")
            assert response is not None and response.status < 400

    def test_08_privacy_security_continuity_and_audit(self):
        self.login()
        for route in [
            "/dashboard/privacy/",
            "/dashboard/security/",
            "/security/sessions/",
            "/dashboard/continuity/",
            "/dashboard/audit/",
        ]:
            response = self.page.goto(f"{self.live_server_url}{route}")
            assert response is not None and response.status < 400
            assert self.page.locator("main").is_visible()

    def test_09_role_and_permission_boundaries(self):
        permission = PermissionCode.objects.create(module="sales", code="sales.quote", name="Cotizar")
        dashboard_permission = PermissionCode.objects.create(module="dashboard", code="dashboard.view", name="Dashboard")
        role = Role.objects.create(code="vendedor-e2e", name="Vendedor E2E")
        role.permissions.add(permission, dashboard_permission)
        seller = User.objects.create_user(
            username="seller-e2e",
            email="seller.e2e@example.com",
            password=self.password,
            branch=self.branch,
        )
        UserRole.objects.create(user=seller, role=role, branch=self.branch)
        self.login(seller)
        response = self.page.goto(f"{self.live_server_url}/dashboard/sales/")
        assert response is not None and response.status == 200
        response = self.page.goto(f"{self.live_server_url}/dashboard/security/")
        assert response is not None and response.status == 403
        response = self.page.goto(f"{self.live_server_url}/dashboard/quality/")
        assert response is not None and response.status == 403

    def test_10_responsive_keyboard_and_accessibility_basics(self):
        self.login()
        pages = ["/dashboard/customers/", "/dashboard/sales/", "/dashboard/inventory/"]
        for viewport in ({"width": 390, "height": 844}, {"width": 768, "height": 1024}, {"width": 1440, "height": 900}):
            self.page.set_viewport_size(viewport)
            for route in pages:
                self.page.goto(f"{self.live_server_url}{route}")
                overflow = self.page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth + 2")
                offenders = self.page.evaluate("""
                    () => {
                      const viewportWidth = document.documentElement.clientWidth;
                      return [...document.querySelectorAll('body *')]
                        .map(element => {
                          const rect = element.getBoundingClientRect();
                          return {
                            tag: element.tagName,
                            id: element.id,
                            className: typeof element.className === 'string' ? element.className : '',
                            left: Math.round(rect.left),
                            right: Math.round(rect.right),
                            width: Math.round(rect.width),
                          };
                        })
                        .filter(item => item.right > viewportWidth + 2 || item.left < -2)
                        .slice(0, 12);
                    }
                """)
                assert not overflow, f"Desbordamiento horizontal en {route} con {viewport}: {offenders}"
                unlabeled = self.page.evaluate("""
                    [...document.querySelectorAll('input:not([type=hidden]),select,textarea')].filter(el => {
                      if (el.getAttribute('aria-label') || el.getAttribute('aria-labelledby')) return false;
                      if (el.id && document.querySelector(`label[for="${el.id}"]`)) return false;
                      return !el.closest('label');
                    }).length
                """)
                assert unlabeled == 0, f"Controles sin etiqueta en {route}"
        self.page.goto(f"{self.live_server_url}/dashboard/customers/")
        self.page.keyboard.press("Tab")
        assert self.page.locator(":focus").count() == 1
