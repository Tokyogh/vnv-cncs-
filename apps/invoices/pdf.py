"""ES: Este módulo implementa el componente pdf para el dominio de facturación.

EN: This module implements the pdf component for the invoices domain.

Contexto existente / Existing context:
PDF rendering for the invoices domain.
"""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from textwrap import wrap


def _pdf_text(value) -> str:
    text = str(value or "").encode("latin-1", "replace").decode("latin-1")
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _money(value) -> str:
    normalized = Decimal(value or 0).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{normalized:,.2f}".translate(str.maketrans({",": ".", ".": ","}))


def _invoice_lines(invoice) -> list[str]:
    lines = [
        "VINOVA - DOCUMENTO COMERCIAL INTERNO",
        f"Numero: {invoice.number}",
        f"Tipo: {invoice.get_invoice_type_display()}",
        f"Fecha de emision: {invoice.issue_date:%d/%m/%Y}",
        f"Empresa: {invoice.company.commercial_name or invoice.company.legal_name}",
        f"Sucursal: {invoice.branch.name}",
        f"Venta origen: {invoice.sale.number if invoice.sale_id else 'N/D'}",
        "",
        f"Cliente: {invoice.customer_name}",
        f"Identificacion: {invoice.customer_document or 'N/D'}",
        f"Correo: {invoice.customer_email or 'N/D'}",
        "",
        "DETALLE",
    ]
    item_lines = list(invoice.lines.all())
    rendered_item_lines = 0
    rendered_items = 0
    for item in item_lines:
        description = " ".join(str(item.description).split())
        prefix = f"{item.quantity} x {description}"
        wrapped = (wrap(prefix, width=66) or [prefix])[:2]
        if rendered_item_lines + len(wrapped) > 20:
            break
        lines.extend(wrapped[:-1])
        lines.append(f"{wrapped[-1]}  USD {_money(item.line_total)}")
        rendered_item_lines += len(wrapped)
        rendered_items += 1
    if rendered_items < len(item_lines):
        lines.append(f"... {len(item_lines) - rendered_items} linea(s) adicional(es) en el expediente digital")
    lines.extend(
        [
            "",
            f"Subtotal: USD {_money(invoice.subtotal)}",
            f"Descuento: USD {_money(invoice.discount_total)}",
            f"Impuestos: USD {_money(invoice.tax_total)}",
            f"TOTAL: USD {_money(invoice.total)}",
            f"Pagado: USD {_money(invoice.amount_paid)}",
            f"Saldo: USD {_money(invoice.balance_due)}",
        ]
    )
    applications = list(invoice.payment_applications.all())
    if applications:
        lines.extend(["", "PAGOS APLICADOS"])
        for application in applications[:5]:
            source = (
                application.sale_payment.get_method_display()
                if application.sale_payment_id
                else "Registro manual"
            )
            lines.append(f"{source}: USD {_money(application.amount)}")
        if len(applications) > 5:
            lines.append(f"... {len(applications) - 5} pago(s) adicional(es)")
    if invoice.notes:
        lines.extend(["", "Observaciones:", *wrap(" ".join(invoice.notes.split()), width=78)[:3]])
    sri_document = getattr(invoice, "sri_electronic_document", None)
    if sri_document and sri_document.has_verifiable_authorization:
        lines.extend(
            [
                "",
                f"Referencia SRI autorizada: {sri_document.authorization_number}",
                f"Clave de acceso: {sri_document.access_key}",
                "Este PDF comercial no sustituye el XML autorizado ni su RIDE.",
            ]
        )
    else:
        lines.extend(["", "NO ES UN COMPROBANTE TRIBUTARIO AUTORIZADO POR EL SRI."])
    return lines[:52]


def render_invoice_pdf(invoice) -> bytes:
    """Render a deterministic PDF without external binaries or network calls."""
    commands = [
        "q",
        "0.075 0.165 0.290 rg",
        "36 754 523 58 re f",
        "Q",
        "BT",
        "/F2 18 Tf",
        "1 1 1 rg",
        "1 0 0 1 52 785 Tm",
        "(VINOVA - DOCUMENTO COMERCIAL) Tj",
        "/F1 9 Tf",
        "1 0 0 1 52 767 Tm",
        f"({_pdf_text(invoice.number)} - documento privado) Tj",
        "ET",
    ]
    y = 726
    for line in _invoice_lines(invoice)[1:]:
        font = "/F1 10 Tf"
        color = "0.10 0.13 0.18 rg"
        if line == "DETALLE":
            font = "/F2 11 Tf"
            color = "0.075 0.165 0.290 rg"
            y -= 4
        elif line.startswith("TOTAL:"):
            font = "/F2 12 Tf"
        commands.extend(
            [
                "BT",
                font,
                color,
                f"1 0 0 1 48 {y} Tm",
                f"({_pdf_text(line)}) Tj",
                "ET",
            ]
        )
        y -= 14 if line else 11
    commands.extend(
        [
            "0.72 0.75 0.80 RG",
            "48 52 m 547 52 l S",
            "BT",
            "/F1 8 Tf",
            "0.35 0.39 0.45 rg",
            "1 0 0 1 48 36 Tm",
            "(Generado por VINOVA - descarga privada auditada) Tj",
            "ET",
        ]
    )
    stream = "\n".join(commands).encode("latin-1")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
    ]
    output = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for number, body in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{number} 0 obj\n".encode("ascii"))
        output.extend(body)
        output.extend(b"\nendobj\n")
    xref_offset = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    output.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode(
            "ascii"
        )
    )
    return bytes(output)
