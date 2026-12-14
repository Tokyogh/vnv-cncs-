"""ES: Este módulo especifica regresiones ejecutables para el dominio de pruebas integrales.

EN: This module specifies executable regressions for the cross-domain tests domain.

Contexto existente / Existing context:
Regression coverage for 06 sales in the e2e domain.
"""

from __future__ import annotations

import re
from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.leads.models import Lead
from apps.sales.models import SalePayment, SaleRecord
from tests.e2e.helpers.base import VinovaE2EBase
from tests.e2e.helpers.assertions import assert_controls_are_labeled, assert_no_document_overflow
from tests.e2e.helpers.forms import submit_and_wait_for_url, wait_for_database_object

pytestmark = pytest.mark.e2e


class TestSalesAndInvoicesFlow(VinovaE2EBase):
    def test_06_crm_sales_and_invoice_flow(self):
        self.login()
        self.page.goto(f"{self.live_server_url}/dashboard/leads/new/")
        self.page.locator("select[name='request_type']").select_option(Lead.RequestType.QUOTE)
        self.page.locator("select[name='status']").select_option(Lead.Status.NEW)
        self.page.locator("select[name='priority']").select_option(Lead.Priority.HIGH)
        self.page.locator("select[name='source']").select_option(Lead.Source.SHOWROOM)
        self.page.locator("input[name='full_name']").fill("Prospecto Pruebas")
        self.page.locator("input[name='email']").fill("prospecto.e2e@example.com")
        self.page.locator("select[name='branch']").select_option(str(self.branch.pk))
        submit_and_wait_for_url(
            self.page,
            self.page.get_by_role("button", name="Guardar lead"),
            re.compile(r".*/dashboard/leads/\d+/$"),
        )
        wait_for_database_object(
            lambda: Lead.objects.get(email="prospecto.e2e@example.com"),
            description="el lead E2E",
        )

        self.page.goto(f"{self.live_server_url}/dashboard/sales/new/")
        self.page.locator("select[name='kind']").select_option(SaleRecord.Kind.QUOTE)
        self.page.locator("select[name='customer']").select_option(str(self.customer.pk))
        self.page.locator("select[name='branch']").select_option(str(self.branch.pk))
        self.page.locator("select[name='advisor']").select_option(str(self.advisor.pk))
        self.page.locator("select[name='vehicle']").select_option(str(self.vehicle.pk))
        self.page.locator("select[name='source']").select_option(SaleRecord.Source.SHOWROOM)
        self.page.locator("input[name='vehicle_price']").fill("35000")
        self.page.locator("input[name='tax_rate']").fill("15")
        self.page.locator("input[name='valid_until']").fill((timezone.localdate() + timedelta(days=7)).isoformat())
        submit_and_wait_for_url(
            self.page,
            self.page.get_by_role("button").last,
            re.compile(r".*/dashboard/sales/\d+/$"),
        )
        sale = wait_for_database_object(
            lambda: SaleRecord.objects.get(customer=self.customer),
            description="la venta E2E",
        )
        assert sale.status == SaleRecord.Status.QUOTED

        sale.status = SaleRecord.Status.SOLD
        sale.total = Decimal("40250.00")
        sale.balance_due = sale.total
        sale.save(update_fields=["status", "total", "balance_due"])
        self.page.goto(f"{self.live_server_url}/dashboard/invoices/new/?sale={sale.pk}")
        self.page.locator("select[name='sale']").select_option(str(sale.pk))
        self.page.locator("input[name='issue_date']").fill(timezone.localdate().isoformat())
        submit_and_wait_for_url(
            self.page,
            self.page.get_by_role("button", name="Crear borrador"),
            re.compile(r".*/dashboard/invoices/\d+/$"),
        )
        invoice = sale.invoices.get()
        assert self.page.get_by_role("heading", name=invoice.number).is_visible()
        assert self.page.get_by_text("Estado del documento", exact=True).is_visible()
        assert self.page.get_by_label("Nota de emisión (opcional)").is_visible()
        assert self.page.get_by_label("Motivo de anulación").is_visible()
        for width in (320, 390, 768, 1440):
            viewport = {"width": width, "height": 900}
            self.page.set_viewport_size(viewport)
            assert_no_document_overflow(self.page, self.page.url, viewport)
            assert_controls_are_labeled(self.page, self.page.url)

        print_response = self.page.goto(f"{self.live_server_url}/dashboard/invoices/{invoice.pk}/print/")
        assert print_response is not None and print_response.status == 200
        assert self.page.get_by_text(
            "Este documento comercial no es un comprobante tributario autorizado por el SRI.",
            exact=True,
        ).is_visible()

    def test_06_sales_datetime_local_fields_render_html5_and_persist(self):
        reserved_until = (timezone.now() + timedelta(days=3)).replace(microsecond=0, second=27)
        sale = SaleRecord.objects.create(
            number="COT-FMT04-1",
            kind=SaleRecord.Kind.QUOTE,
            status=SaleRecord.Status.QUOTED,
            customer=self.customer,
            branch=self.branch,
            advisor=self.advisor,
            source=SaleRecord.Source.SHOWROOM,
            vehicle_price=Decimal("100.00"),
            tax_rate=Decimal("0.00"),
            total=Decimal("100.00"),
            balance_due=Decimal("100.00"),
            reserved_until=reserved_until,
        )
        self.login()
        detail_url = f"{self.live_server_url}/dashboard/sales/{sale.pk}/"
        self.page.goto(detail_url, wait_until="networkidle")

        reserve_input = self.page.locator("input[name='reserved_until']")
        assert reserve_input.count() == 1
        assert reserve_input.get_attribute("type") == "datetime-local"
        reserve_value = reserve_input.input_value()
        expected_reserved = timezone.localtime(reserved_until).strftime("%Y-%m-%dT%H:%M:%S")
        assert reserve_value == expected_reserved
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", reserve_value)
        assert "/" not in reserve_value

        paid_input = self.page.locator("input[name='paid_at']")
        assert paid_input.count() == 1
        assert paid_input.get_attribute("type") == "datetime-local"
        initial_paid = paid_input.input_value()
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?", initial_paid)
        assert "/" not in initial_paid
        assert paid_input.evaluate("el => el.validity.valid") is True

        paid_local = (timezone.localtime() + timedelta(hours=1)).replace(microsecond=0)
        paid_fill = paid_local.strftime("%Y-%m-%dT%H:%M")
        self.page.locator("select[name='method']").select_option(SalePayment.Method.CASH)
        self.page.locator("select[name='status']").select_option(SalePayment.Status.CONFIRMED)
        self.page.locator("input[name='amount']").fill("10.00")
        paid_input.fill(paid_fill)
        paid_state = paid_input.evaluate(
            "el => ({value: el.value, valid: el.validity.valid, msg: el.validationMessage, step: el.step, min: el.min})"
        )
        assert paid_state["valid"] is True, paid_state
        submit_and_wait_for_url(
            self.page,
            self.page.get_by_role("button", name="Registrar pago"),
            re.compile(r".*/dashboard/sales/\d+/$"),
        )

        payment = wait_for_database_object(
            lambda: SalePayment.objects.get(sale=sale),
            description="el pago E2E de ventas",
        )
        assert timezone.localtime(payment.paid_at).strftime("%Y-%m-%dT%H:%M") == paid_fill
        assert "/" not in timezone.localtime(payment.paid_at).strftime("%Y-%m-%dT%H:%M")
        assert self.page.get_by_text(paid_local.strftime("%d/%m/%Y %H:%M"), exact=False).first.is_visible()

        self.page.goto(detail_url, wait_until="networkidle")
        reloaded_reserve = self.page.locator("input[name='reserved_until']")
        assert reloaded_reserve.input_value() == expected_reserved
        assert "/" not in reloaded_reserve.input_value()
        reloaded_paid = self.page.locator("input[name='paid_at']").input_value()
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?", reloaded_paid)
        assert "/" not in reloaded_paid

    def test_06_invoice_date_fields_render_html5_iso_and_persist(self):
        sale = SaleRecord.objects.create(
            number="FAC-FMT03-1",
            kind=SaleRecord.Kind.SALE,
            status=SaleRecord.Status.SOLD,
            customer=self.customer,
            branch=self.branch,
            advisor=self.advisor,
            source=SaleRecord.Source.SHOWROOM,
            vehicle_price=Decimal("100.00"),
            tax_rate=Decimal("0.00"),
            total=Decimal("100.00"),
            balance_due=Decimal("100.00"),
        )
        self.login()
        self.page.goto(
            f"{self.live_server_url}/dashboard/invoices/new/?sale={sale.pk}",
            wait_until="networkidle",
        )

        issue_input = self.page.locator("input[name='issue_date']")
        due_input = self.page.locator("input[name='due_date']")
        assert issue_input.get_attribute("type") == "date"
        assert due_input.get_attribute("type") == "date"
        initial_issue = issue_input.input_value()
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", initial_issue), initial_issue
        assert initial_issue == timezone.localdate().isoformat()
        assert "/" not in initial_issue
        assert issue_input.evaluate("el => el.validity.valid") is True

        due_fill = (timezone.localdate() + timedelta(days=7)).isoformat()
        due_input.fill(due_fill)
        assert due_input.input_value() == due_fill
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", due_input.input_value())
        assert due_input.evaluate("el => el.validity.valid") is True

        self.page.locator("select[name='sale']").select_option(str(sale.pk))
        submit_and_wait_for_url(
            self.page,
            self.page.get_by_role("button", name="Crear borrador"),
            re.compile(r".*/dashboard/invoices/\d+/$"),
        )
        invoice = sale.invoices.get()
        assert invoice.issue_date.isoformat() == initial_issue
        assert invoice.due_date.isoformat() == due_fill
        detail_response = self.page.goto(
            f"{self.live_server_url}/dashboard/invoices/{invoice.pk}/print/"
        )
        assert detail_response is not None and detail_response.status == 200
