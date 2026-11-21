"""ES: Protege las distinciones de lenguaje empresarial definidas por RCT-07.

EN: Protects the business-language distinctions established by RCT-07.
"""

from pathlib import Path

from apps.enterprise.models import ApprovalPolicy
from apps.invoices.models import InvoiceRecord
from apps.notifications.models import NotificationMessage
from apps.privacy.models import DataSubjectRequest
from apps.reports.models import ReportExportJob
from apps.sri_integration.models import SriConfiguration, SriElectronicDocument


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _source(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_commercial_documents_are_not_presented_as_tax_receipts():
    invoice_list = _source("templates/invoices/internal/invoice_list.html")
    invoice_form = _source("templates/invoices/internal/invoice_form.html")
    portal_detail = _source("templates/portal/invoices/detail.html")

    assert InvoiceRecord.InvoiceType.INVOICE.label == "Documento comercial"
    assert InvoiceRecord.InvoiceType.RECEIPT.label == "Recibo interno"
    assert "Crear documento comercial" in invoice_list
    assert "Crear documento comercial desde operación" in invoice_form
    assert "Crear comprobante" not in invoice_list + invoice_form
    assert "Comprobante tributario autorizado por el SRI" in portal_detail
    assert "no se presenta como comprobante tributario autorizado" in portal_detail


def test_commercial_document_language_is_consistent_across_product_surfaces():
    dashboard = _source("apps/dashboard/services.py")
    report_home = _source("templates/reports/internal/home.html")
    help_content = _source("apps/help_center/content.py")
    portal_form = _source("apps/portal/forms.py")

    assert ReportExportJob.ReportType.INVOICES.label == "Documentos comerciales emitidos"
    assert NotificationMessage.MessageType.INVOICE.label == "Documento comercial"
    assert ApprovalPolicy.Action.INVOICE_VOID.label == "Anulación de documento comercial"
    assert "Crear documento comercial" in dashboard
    assert "Documentos comerciales en rango" in report_home
    assert "Un PDF comercial no es XML autorizado ni RIDE" in help_content
    assert "Buscar documentos comerciales" in portal_form


def test_sri_states_distinguish_local_processing_reception_and_authorization():
    assert SriConfiguration.Environment.PRODUCTION.label == "Producción (bloqueada)"
    assert (
        SriConfiguration.Status.READY_FOR_PRODUCTION.label
        == "Preparado para revisión productiva"
    )
    assert SriElectronicDocument.Status.SIGNED.label == "Firmado localmente (sin enviar)"
    assert SriElectronicDocument.Status.RECEIVED.label == "Recibido por SRI (no autorizado)"
    assert SriElectronicDocument.Status.AUTHORIZED.label == "Autorizado por SRI"


def test_configured_integrations_do_not_claim_provider_availability_or_delivery():
    sri_configuration = _source("templates/sri_integration/internal/configuration_form.html")
    delivery_detail = _source("templates/notifications/internal/message_detail.html")
    phone_provider = _source("apps/accounts/phone_verification.py")

    assert "no confirma disponibilidad del proveedor ni autorización tributaria" in sri_configuration
    assert "solo un callback autenticado confirma “Entregada”" in delivery_detail
    assert "La verificación telefónica no está disponible en este entorno" in phone_provider


def test_identity_review_is_not_described_as_official_verification():
    request_detail = _source("templates/privacy/internal/request_detail.html")

    assert (
        DataSubjectRequest.Status.VERIFIED.label
        == "Identidad revisada para la solicitud"
    )
    assert "Identidad revisada para esta solicitud" in request_detail
    assert "Identidad verificada" not in request_detail


def test_appointment_copy_keeps_request_and_confirmation_distinct():
    discovery = _source("templates/appointments/public/discover.html")
    portal_form = _source("templates/appointments/portal/form.html")

    assert "La solicitud no será una cita confirmada" in discovery
    assert "enviar este formulario no confirma automáticamente la cita" in portal_form


def test_reservation_sale_and_payment_are_presented_as_distinct_steps():
    sale_detail = _source("templates/sales/internal/sale_detail.html")

    assert ">Reservar</button>" in sale_detail
    assert ">Confirmar venta</button>" in sale_detail
    assert "<h2>Registrar pago</h2>" in sale_detail
