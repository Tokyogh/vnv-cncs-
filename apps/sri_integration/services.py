"""ES: Este módulo implementa servicios de negocio y efectos transaccionales para el dominio de configuración SRI heredada.

EN: This module implements business services and transactional effects for the sri integration domain.

Contexto existente / Existing context:
Transactional business services for the sri integration domain.
"""

from __future__ import annotations

import hashlib
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from lxml import etree

from apps.audit.services import audit_log
from apps.common.modules import is_module_enabled
from apps.invoices.models import InvoiceRecord
from apps.sri_integration.models import SriConfiguration, SriElectronicDocument, SriEstablishment, SriSequence


def recompute_configuration_status(config: SriConfiguration) -> str:
    """ES: Calcula el estado; nunca confía en un valor enviado por el navegador.

    EN: Computes the status; it never trusts a browser-submitted value.
    """

    has_identity = bool(config.ruc and config.legal_name and config.matrix_address)
    has_sequence = SriSequence.objects.filter(
        establishment__configuration=config,
        establishment__is_active=True,
        document_type=SriSequence.DocumentType.INVOICE,
        is_active=True,
    ).exists()
    if not has_identity:
        status = SriConfiguration.Status.NOT_CONFIGURED
    elif config.is_enabled and config.environment == SriConfiguration.Environment.TEST and has_sequence:
        status = SriConfiguration.Status.READY_FOR_TESTS
    else:
        status = SriConfiguration.Status.DRAFT
    if config.status != status:
        SriConfiguration.objects.filter(pk=config.pk).update(status=status)
        config.status = status
    return status


@transaction.atomic
def update_sri_configuration(*, actor, config, form):
    before = {"environment": config.environment, "status": config.status, "ruc": config.ruc, "certificate_configured": bool(config.certificate_file)}
    config = form.save()
    recompute_configuration_status(config)
    after = {"environment": config.environment, "status": config.status, "ruc": config.ruc, "certificate_configured": bool(config.certificate_file)}
    audit_log(user=actor, action="sri.configuration.update", target=config, before=before, after=after)
    return config


@transaction.atomic
def create_or_update_establishment(*, actor, configuration, form):
    establishment = form.save(commit=False)
    establishment.configuration = configuration
    before = None if establishment._state.adding else {"code": establishment.establishment_code, "point": establishment.emission_point_code, "is_active": establishment.is_active}
    establishment.save()
    form.save_m2m()
    if establishment.is_default:
        SriEstablishment.objects.filter(configuration=configuration).exclude(pk=establishment.pk).update(is_default=False)
    recompute_configuration_status(configuration)
    after = {"code": establishment.establishment_code, "point": establishment.emission_point_code, "is_active": establishment.is_active, "is_default": establishment.is_default}
    audit_log(user=actor, action="sri.establishment.save", target=establishment, before=before, after=after)
    return establishment


@transaction.atomic
def create_or_update_sequence(*, actor, form):
    sequence = form.save()
    recompute_configuration_status(sequence.establishment.configuration)
    audit_log(user=actor, action="sri.sequence.save", target=sequence, after={"document_type": sequence.document_type, "next": sequence.next_number_preview, "is_active": sequence.is_active})
    return sequence


def _modulo_11_check_digit(value: str) -> str:
    factor = 2
    total = 0
    for digit in reversed(value):
        total += int(digit) * factor
        factor = 2 if factor == 7 else factor + 1
    result = 11 - (total % 11)
    if result == 11:
        result = 0
    elif result == 10:
        result = 1
    return str(result)


def build_invoice_access_key(*, invoice, config, establishment, sequential_number: int) -> str:
    """ES: Construye la clave numérica de 49 dígitos y su módulo 11.

    EN: Builds the 49-digit numeric access key and modulo-11 check digit.
    """

    environment_code = "1" if config.environment == SriConfiguration.Environment.TEST else "2"
    numeric_seed = f"{invoice.pk}:{invoice.issue_date.isoformat()}:{sequential_number}"
    numeric_code = int(hashlib.sha256(numeric_seed.encode()).hexdigest()[:12], 16) % 100_000_000
    base = (
        invoice.issue_date.strftime("%d%m%Y")
        + "01"
        + config.ruc
        + environment_code
        + establishment.establishment_code
        + establishment.emission_point_code
        + f"{sequential_number:09d}"
        + f"{numeric_code:08d}"
        + config.emission_type
    )
    if len(base) != 48 or not base.isdigit():
        raise ValidationError("La configuración no permite construir una clave de acceso SRI válida.")
    return base + _modulo_11_check_digit(base)


@transaction.atomic
def prepare_electronic_invoice(*, actor, invoice: InvoiceRecord) -> SriElectronicDocument:
    """ES: Reserva secuencial y crea un borrador idempotente; no firma ni transmite.

    EN: Reserves a sequence and creates an idempotent draft; it neither signs nor transmits.
    """

    if not is_module_enabled("sri"):
        raise ValidationError("El módulo SRI está deshabilitado en esta instalación.")
    if invoice.invoice_type != InvoiceRecord.InvoiceType.INVOICE:
        raise ValidationError("Solo una factura interna puede preparar un borrador tributario de factura.")
    if invoice.branch.company_id != invoice.company_id:
        raise ValidationError("La sucursal y la empresa de la factura no coinciden.")
    existing = SriElectronicDocument.objects.filter(invoice=invoice).first()
    if existing:
        return existing
    config = SriConfiguration.objects.select_for_update().filter(company=invoice.company).first()
    if not config or not config.is_enabled:
        raise ValidationError("La empresa no habilitó la preparación SRI.")
    if config.environment == SriConfiguration.Environment.PRODUCTION:
        raise ValidationError("La emisión SRI en producción está bloqueada.")
    establishment_query = SriEstablishment.objects.filter(configuration=config, is_active=True)
    establishment = establishment_query.filter(branch=invoice.branch).order_by("-is_default", "pk").first()
    establishment = establishment or establishment_query.filter(is_default=True).order_by("pk").first()
    if not establishment:
        raise ValidationError("No existe un establecimiento SRI activo para la sucursal.")
    sequence = (
        SriSequence.objects.select_for_update()
        .filter(establishment=establishment, document_type=SriSequence.DocumentType.INVOICE, is_active=True)
        .first()
    )
    if not sequence:
        raise ValidationError("No existe un secuencial SRI activo para facturas.")
    next_number = max(sequence.current_number + 1, sequence.start_number)
    if next_number > sequence.max_number:
        raise ValidationError("El secuencial SRI configurado está agotado.")
    access_key = build_invoice_access_key(
        invoice=invoice,
        config=config,
        establishment=establishment,
        sequential_number=next_number,
    )
    idempotency_key = hashlib.sha256(f"invoice:{invoice.pk}:sri-invoice".encode()).hexdigest()
    document = SriElectronicDocument.objects.create(
        invoice=invoice,
        configuration=config,
        establishment=establishment,
        environment=config.environment,
        schema_version=settings.VINOVA_SRI_SCHEMA_VERSION,
        sequential_number=next_number,
        access_key=access_key,
        idempotency_key=idempotency_key,
        created_by=actor,
    )
    sequence.current_number = next_number
    sequence.save(update_fields=["current_number", "updated_at"])
    audit_log(
        user=actor,
        action="sri.document.prepare",
        target=document,
        after={"status": document.status, "environment": document.environment, "invoice_id": invoice.pk},
    )
    return document


def _money(value) -> str:
    return str(Decimal(value or 0).quantize(Decimal("0.01")))


_VAT_PERCENTAGE_CODES = {
    Decimal("0.00"): "0",
    Decimal("5.00"): "5",
    Decimal("8.00"): "8",
    Decimal("12.00"): "2",
    Decimal("13.00"): "10",
    Decimal("14.00"): "3",
    Decimal("15.00"): "4",
}


def _vat_percentage_code(rate) -> str:
    normalized = Decimal(rate or 0).quantize(Decimal("0.01"))
    try:
        return _VAT_PERCENTAGE_CODES[normalized]
    except KeyError as exc:
        raise ValidationError(f"La tarifa IVA {normalized}% no está mapeada en la ficha SRI vigente.") from exc


def _append_tax(parent, *, rate, base, value, total=False) -> None:
    element = ElementTree.SubElement(parent, "totalImpuesto" if total else "impuesto")
    fields = [
        ("codigo", "2"),
        ("codigoPorcentaje", _vat_percentage_code(rate)),
    ]
    if not total:
        fields.append(("tarifa", _money(rate)))
    fields.extend(
        [
            ("baseImponible", _money(base)),
            ("valor", _money(value)),
        ]
    )
    for tag, field_value in fields:
        ElementTree.SubElement(element, tag).text = field_value


def build_unsigned_invoice_xml(*, document: SriElectronicDocument) -> bytes:
    """ES: Genera XML sin firma; no implica validación XSD ni aceptación del SRI.

    EN: Generates unsigned XML; it does not imply XSD validation or SRI acceptance.
    """

    invoice = document.invoice
    config = document.configuration
    customer_document = (invoice.customer_document or "").strip()
    if len(customer_document) not in {10, 13} or not customer_document.isdigit():
        raise ValidationError("El documento del comprador debe ser una cédula o RUC numérico para este flujo inicial.")
    buyer_id_type = "04" if len(customer_document) == 13 else "05"
    root = ElementTree.Element("factura", {"id": "comprobante", "version": document.schema_version})
    tax_info = ElementTree.SubElement(root, "infoTributaria")
    environment_code = "1" if document.environment == SriConfiguration.Environment.TEST else "2"
    values = [
        ("ambiente", environment_code),
        ("tipoEmision", config.emission_type),
        ("razonSocial", config.legal_name),
        ("nombreComercial", config.commercial_name),
        ("ruc", config.ruc),
        ("claveAcceso", document.access_key),
        ("codDoc", "01"),
        ("estab", document.establishment.establishment_code),
        ("ptoEmi", document.establishment.emission_point_code),
        ("secuencial", f"{document.sequential_number:09d}"),
        ("dirMatriz", config.matrix_address),
    ]
    for tag, value in values:
        if value:
            ElementTree.SubElement(tax_info, tag).text = str(value)
    invoice_info = ElementTree.SubElement(root, "infoFactura")
    invoice_values = [
        ("fechaEmision", invoice.issue_date.strftime("%d/%m/%Y")),
        ("dirEstablecimiento", document.establishment.address or config.matrix_address),
        ("obligadoContabilidad", "SI" if config.accounting_required else "NO"),
        ("tipoIdentificacionComprador", buyer_id_type),
        ("razonSocialComprador", invoice.customer_name),
        ("identificacionComprador", customer_document),
        ("totalSinImpuestos", _money(invoice.subtotal - invoice.discount_total)),
        ("totalDescuento", _money(invoice.discount_total)),
    ]
    for tag, value in invoice_values:
        ElementTree.SubElement(invoice_info, tag).text = str(value)
    tax_totals: dict[Decimal, dict[str, Decimal]] = {}
    for line in invoice.lines.all().order_by("pk"):
        rate = Decimal(line.tax_rate or 0).quantize(Decimal("0.01"))
        _vat_percentage_code(rate)
        base = (Decimal(line.line_subtotal or 0) - Decimal(line.discount_amount or 0)).quantize(Decimal("0.01"))
        tax = Decimal(line.line_tax or 0).quantize(Decimal("0.01"))
        expected_tax = (base * rate / Decimal("100")).quantize(Decimal("0.01"))
        if base < 0 or tax != expected_tax:
            raise ValidationError("Los impuestos de la línea no coinciden con su base y tarifa registradas.")
        bucket = tax_totals.setdefault(rate, {"base": Decimal("0.00"), "value": Decimal("0.00")})
        bucket["base"] += base
        bucket["value"] += tax
    if not tax_totals:
        raise ValidationError("La factura requiere al menos una línea tributaria.")
    if sum((item["value"] for item in tax_totals.values()), Decimal("0.00")) != Decimal(
        invoice.tax_total or 0
    ).quantize(Decimal("0.01")):
        raise ValidationError("El total de impuestos no coincide con las líneas de la factura.")
    total_taxes = ElementTree.SubElement(invoice_info, "totalConImpuestos")
    for rate, totals in sorted(tax_totals.items()):
        _append_tax(total_taxes, rate=rate, base=totals["base"], value=totals["value"], total=True)
    for tag, value in [
        ("propina", "0.00"),
        ("importeTotal", _money(invoice.total)),
        ("moneda", invoice.currency),
    ]:
        ElementTree.SubElement(invoice_info, tag).text = str(value)
    details = ElementTree.SubElement(root, "detalles")
    for line in invoice.lines.all().order_by("pk"):
        detail = ElementTree.SubElement(details, "detalle")
        for tag, value in [
            ("codigoPrincipal", str(line.pk)),
            ("descripcion", line.description),
            ("cantidad", str(line.quantity)),
            ("precioUnitario", str(line.unit_price)),
            ("descuento", _money(line.discount_amount)),
            ("precioTotalSinImpuesto", _money(line.line_subtotal - line.discount_amount)),
        ]:
            ElementTree.SubElement(detail, tag).text = value
        taxes = ElementTree.SubElement(detail, "impuestos")
        _append_tax(
            taxes,
            rate=line.tax_rate,
            base=Decimal(line.line_subtotal or 0) - Decimal(line.discount_amount or 0),
            value=line.line_tax,
        )
    xml_bytes = ElementTree.tostring(root, encoding="utf-8", xml_declaration=True)
    document.xml_sha256 = hashlib.sha256(xml_bytes).hexdigest()
    document.status = SriElectronicDocument.Status.XML_GENERATED
    document.save(update_fields=["xml_sha256", "status", "updated_at"])
    return xml_bytes


def validate_invoice_xml_xsd(*, actor, document: SriElectronicDocument, xml_bytes: bytes) -> SriElectronicDocument:
    """ES: Valida localmente con un XSD configurado, sin resolver red ni entidades.

    EN: Validates locally with a configured XSD, without network or entity resolution.
    """

    configured_path = settings.VINOVA_SRI_XSD_PATH
    if not configured_path:
        raise ValidationError("No existe una ruta XSD oficial configurada.")
    xsd_path = Path(configured_path).expanduser().resolve()
    if not xsd_path.is_file():
        raise ValidationError("El XSD configurado no está disponible.")
    if document.status != SriElectronicDocument.Status.XML_GENERATED:
        raise ValidationError("El documento debe tener un XML generado antes de validar el XSD.")
    if hashlib.sha256(xml_bytes).hexdigest() != document.xml_sha256:
        raise ValidationError("El XML no coincide con la huella registrada.")
    parser = etree.XMLParser(resolve_entities=False, no_network=True, recover=False, huge_tree=False)
    try:
        schema = etree.XMLSchema(etree.parse(str(xsd_path), parser))
        xml_document = etree.fromstring(xml_bytes, parser)
        schema.assertValid(xml_document)
    except (etree.XMLSchemaError, etree.XMLSyntaxError, etree.DocumentInvalid) as exc:
        SriElectronicDocument.objects.filter(pk=document.pk).update(
            status=SriElectronicDocument.Status.ERROR,
            last_error_code="xsd_validation_failed",
            last_error_detail="El XML no cumple el XSD configurado.",
        )
        document.refresh_from_db()
        audit_log(
            user=actor,
            action="sri.document.xsd_rejected",
            target=document,
            after={"status": document.status, "error_code": document.last_error_code},
        )
        raise ValidationError("El XML no cumple el XSD configurado.") from exc
    document.status = SriElectronicDocument.Status.XSD_VALIDATED
    document.last_error_code = ""
    document.last_error_detail = ""
    document.save(update_fields=["status", "last_error_code", "last_error_detail", "updated_at"])
    audit_log(
        user=actor,
        action="sri.document.xsd_validated",
        target=document,
        after={"status": document.status, "schema_version": document.schema_version},
    )
    return document
