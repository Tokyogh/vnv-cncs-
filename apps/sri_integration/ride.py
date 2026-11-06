"""ES: Representación RIDE derivada exclusivamente de un comprobante autorizado.

EN: RIDE representation derived exclusively from an authorized receipt.

Se generan HTML y PDF autónomos y se guardan en almacenamiento privado. El RIDE
no sustituye la validación oficial del SRI ni el comprobante autorizado original.

Standalone HTML and PDF are generated and stored in private storage. RIDE does
not replace official SRI validation or the original authorized receipt.
"""

from __future__ import annotations

import textwrap
from html import escape

from django.db import transaction

from apps.audit.services import audit_log
from apps.sri_integration.artifacts import latest_artifact, store_artifact
from apps.sri_integration.models import SriDocumentArtifact, SriElectronicDocument
from apps.sri_integration.workflow import authorized_document_snapshot

PAGE_WIDTH = 595
PAGE_HEIGHT = 842
LEFT_MARGIN = 50
TOP_Y = 800
LINE_HEIGHT = 13
MAX_LINES_PER_PAGE = 54


def _money(value) -> str:
    return f"{value:.2f}"


def _ride_lines(snapshot: dict) -> list[str]:
    lines = [
        "REPRESENTACION IMPRESA DEL COMPROBANTE ELECTRONICO (RIDE)",
        "",
        f"Razon social: {snapshot['legal_name']}",
        f"Nombre comercial: {snapshot['commercial_name'] or '-'}",
        f"RUC: {snapshot['ruc']}",
        f"Ambiente: {snapshot['environment']}",
        f"Establecimiento / punto de emision: {snapshot['establishment']}-{snapshot['emission_point']}",
        f"Comprobante interno: {snapshot['invoice_number']}",
        f"Secuencial SRI: {snapshot['sequential']}",
        f"Fecha de emision: {snapshot['issue_date']}",
        f"Clave de acceso: {snapshot['access_key']}",
        f"Numero de autorizacion: {snapshot['authorization_number']}",
        f"Fecha de autorizacion: {snapshot['authorized_at']}",
        f"Cliente: {snapshot['customer_name']}",
        f"Identificacion: {snapshot['customer_document'] or '-'}",
        "",
        "DETALLE",
        "Descripcion | Cant. | P. unit. | Desc. | Subtotal | IVA % | Impuesto | Total",
    ]
    for line in snapshot["lines"]:
        lines.append(
            " | ".join(
                [
                    str(line["description"]),
                    _money(line["quantity"]),
                    _money(line["unit_price"]),
                    _money(line["discount_amount"]),
                    _money(line["line_subtotal"]),
                    _money(line["tax_rate"]),
                    _money(line["line_tax"]),
                    _money(line["line_total"]),
                ]
            )
        )
    lines.extend(
        [
            "",
            f"Subtotal: {_money(snapshot['subtotal'])} {snapshot['currency']}",
            f"Descuento: {_money(snapshot['discount_total'])} {snapshot['currency']}",
            f"IVA: {_money(snapshot['tax_total'])} {snapshot['currency']}",
            f"Total: {_money(snapshot['total'])} {snapshot['currency']}",
            "",
            "RIDE generado por VINOVA PRO a partir de un comprobante AUTORIZADO.",
            "No sustituye el comprobante autorizado original ni la consulta oficial del SRI.",
        ]
    )
    wrapped: list[str] = []
    for line in lines:
        if not line:
            wrapped.append("")
            continue
        wrapped.extend(textwrap.wrap(line, width=110, break_long_words=True) or [""])
    return wrapped


def build_ride_html(snapshot: dict) -> str:
    """ES: Construye HTML autónomo y escapado. EN: Builds standalone escaped HTML."""

    rows = "".join(
        "<tr>"
        f"<td>{escape(str(line['description']))}</td>"
        f"<td class='num'>{_money(line['quantity'])}</td>"
        f"<td class='num'>{_money(line['unit_price'])}</td>"
        f"<td class='num'>{_money(line['discount_amount'])}</td>"
        f"<td class='num'>{_money(line['line_subtotal'])}</td>"
        f"<td class='num'>{_money(line['tax_rate'])}</td>"
        f"<td class='num'>{_money(line['line_tax'])}</td>"
        f"<td class='num'>{_money(line['line_total'])}</td>"
        "</tr>"
        for line in snapshot["lines"]
    )
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RIDE {escape(snapshot['invoice_number'])}</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;color:#17324d;margin:24px;background:#f7fbff}}
main{{max-width:960px;margin:0 auto;background:#fff;padding:24px;border:1px solid #d7e6f2;border-radius:10px}}
h1{{font-size:18px;margin:0 0 12px}}
dl{{display:grid;grid-template-columns:max-content 1fr;gap:4px 16px;font-size:13px}}
dt{{font-weight:600;color:#3c5a76}} dd{{margin:0}}
table{{width:100%;border-collapse:collapse;margin-top:16px;font-size:12px}}
th,td{{border:1px solid #d7e6f2;padding:6px;text-align:left}}
th{{background:#eaf4fb}}
.num{{text-align:right;white-space:nowrap}}
.note{{margin-top:16px;font-size:11px;color:#5b7286}}
@media(max-width:640px){{body{{margin:8px}} main{{padding:12px}} dl{{grid-template-columns:1fr}} table{{display:block;overflow-x:auto}}}}
</style>
</head>
<body>
<main>
<h1>RIDE - {escape(snapshot['legal_name'])}</h1>
<dl>
<dt>RUC</dt><dd>{escape(snapshot['ruc'])}</dd>
<dt>Ambiente</dt><dd>{escape(snapshot['environment'])}</dd>
<dt>Comprobante interno</dt><dd>{escape(snapshot['invoice_number'])}</dd>
<dt>Establecimiento / punto</dt><dd>{escape(snapshot['establishment'])}-{escape(snapshot['emission_point'])}</dd>
<dt>Secuencial SRI</dt><dd>{escape(snapshot['sequential'])}</dd>
<dt>Fecha de emision</dt><dd>{escape(str(snapshot['issue_date']))}</dd>
<dt>Clave de acceso</dt><dd>{escape(snapshot['access_key'])}</dd>
<dt>Autorizacion</dt><dd>{escape(snapshot['authorization_number'])}</dd>
<dt>Fecha de autorizacion</dt><dd>{escape(str(snapshot['authorized_at']))}</dd>
<dt>Cliente</dt><dd>{escape(snapshot['customer_name'])}</dd>
<dt>Identificacion</dt><dd>{escape(snapshot['customer_document'] or '-')}</dd>
</dl>
<table>
<thead><tr><th>Descripcion</th><th>Cant.</th><th>P. unit.</th><th>Desc.</th><th>Subtotal</th><th>IVA %</th><th>Impuesto</th><th>Total</th></tr></thead>
<tbody>{rows}</tbody>
</table>
<dl>
<dt>Subtotal</dt><dd>{_money(snapshot['subtotal'])} {escape(snapshot['currency'])}</dd>
<dt>Descuento</dt><dd>{_money(snapshot['discount_total'])} {escape(snapshot['currency'])}</dd>
<dt>IVA</dt><dd>{_money(snapshot['tax_total'])} {escape(snapshot['currency'])}</dd>
<dt>Total</dt><dd>{_money(snapshot['total'])} {escape(snapshot['currency'])}</dd>
</dl>
<p class="note">RIDE generado por VINOVA PRO a partir de un comprobante AUTORIZADO. No sustituye el comprobante autorizado original ni la consulta oficial del SRI.</p>
</main>
</body>
</html>
"""


def _pdf_escape(value: str) -> bytes:
    encoded = value.encode("cp1252", errors="replace")
    return encoded.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")


def _content_stream(lines: list[str]) -> bytes:
    parts = [b"BT", b"/F1 9 Tf", f"{LEFT_MARGIN} {TOP_Y} Td".encode("ascii"), f"{LINE_HEIGHT} TL".encode("ascii")]
    for index, line in enumerate(lines):
        if index:
            parts.append(b"T*")
        parts.append(b"(" + _pdf_escape(line) + b") Tj")
    parts.append(b"ET")
    return b"\n".join(parts)


def build_ride_pdf(snapshot: dict) -> bytes:
    """ES: Genera un PDF autónomo válido sin dependencias externas.

    EN: Generates a valid standalone PDF without external dependencies.
    """

    lines = _ride_lines(snapshot)
    pages = [
        lines[index : index + MAX_LINES_PER_PAGE]
        for index in range(0, len(lines), MAX_LINES_PER_PAGE)
    ] or [["RIDE"]]
    objects: list[bytes] = []
    # ES: 1 catálogo, 2 páginas, 3 fuente; luego pares (página, contenido).
    # EN: 1 catalog, 2 pages, 3 font; then (page, content) pairs.
    page_object_numbers = [4 + index * 2 for index in range(len(pages))]
    kids = " ".join(f"{number} 0 R" for number in page_object_numbers)
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode("ascii"))
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    for page_number, page_lines in zip(page_object_numbers, pages):
        content_number = page_number + 1
        objects.append(
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_WIDTH} {PAGE_HEIGHT}] "
                f"/Resources << /Font << /F1 3 0 R >> >> /Contents {content_number} 0 R >>"
            ).encode("ascii")
        )
        stream = _content_stream(page_lines)
        objects.append(
            b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream"
        )

    buffer = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for number, body in enumerate(objects, start=1):
        offsets.append(len(buffer))
        buffer.extend(f"{number} 0 obj\n".encode("ascii"))
        buffer.extend(body)
        buffer.extend(b"\nendobj\n")
    xref_offset = len(buffer)
    buffer.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    buffer.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        buffer.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    buffer.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF\n"
        ).encode("ascii")
    )
    return bytes(buffer)


@transaction.atomic
def generate_ride(
    *, actor, document: SriElectronicDocument, force: bool = False
) -> dict[str, SriDocumentArtifact]:
    """ES: Genera y almacena RIDE HTML/PDF desde un documento autorizado.

    EN: Generates and stores HTML/PDF RIDE from an authorized document.
    """

    locked = SriElectronicDocument.objects.select_for_update().get(pk=document.pk)
    snapshot = authorized_document_snapshot(locked)
    existing_html = latest_artifact(locked, SriDocumentArtifact.Kind.RIDE_HTML)
    existing_pdf = latest_artifact(locked, SriDocumentArtifact.Kind.RIDE_PDF)
    if existing_html and existing_pdf and not force:
        return {"html": existing_html, "pdf": existing_pdf}
    html_artifact = store_artifact(
        document=locked,
        kind=SriDocumentArtifact.Kind.RIDE_HTML,
        content=build_ride_html(snapshot).encode("utf-8"),
        extension="html",
        content_type="text/html; charset=utf-8",
        actor=actor,
    )
    pdf_artifact = store_artifact(
        document=locked,
        kind=SriDocumentArtifact.Kind.RIDE_PDF,
        content=build_ride_pdf(snapshot),
        extension="pdf",
        content_type="application/pdf",
        actor=actor,
    )
    audit_log(
        user=actor,
        action="sri.document.ride",
        target=locked,
        after={
            "status": locked.status,
            "authorization_number": locked.authorization_number,
            "html_sha256": html_artifact.sha256,
            "pdf_sha256": pdf_artifact.sha256,
        },
    )
    return {"html": html_artifact, "pdf": pdf_artifact}
