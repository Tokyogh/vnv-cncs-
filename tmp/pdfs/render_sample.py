from datetime import date
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import pymupdf
from pypdf import PdfReader

from apps.invoices.pdf import render_invoice_pdf


class Lines:
    def all(self):
        return [
            SimpleNamespace(
                description="Mantenimiento preventivo 20.000 km",
                quantity=Decimal("1.00"),
                line_total=Decimal("115.00"),
            ),
            SimpleNamespace(
                description="Filtro de aceite y revisión general del vehículo",
                quantity=Decimal("1.00"),
                line_total=Decimal("34.50"),
            ),
        ]


invoice = SimpleNamespace(
    number="FAC-MTR-000123",
    issue_date=date(2026, 10, 9),
    company=SimpleNamespace(
        commercial_name="VINOVA Automotores",
        legal_name="VINOVA Automotores S.A.",
    ),
    branch=SimpleNamespace(name="Matriz Quito"),
    customer_name="Ana Portal",
    customer_document="0912345678",
    customer_email="ana@example.com",
    lines=Lines(),
    subtotal=Decimal("130.00"),
    discount_total=Decimal("0.00"),
    tax_total=Decimal("19.50"),
    total=Decimal("149.50"),
    notes="Gracias por confiar en VINOVA.",
    get_invoice_type_display=lambda: "Factura",
)
pdf_path = Path("tmp/pdfs/b6-invoice-sample.pdf")
pdf_path.write_bytes(render_invoice_pdf(invoice))
reader = PdfReader(str(pdf_path))
text = reader.pages[0].extract_text()
assert "revisión general del vehículo" in text
assert "TOTAL: USD 149.50" in text
doc = pymupdf.open(str(pdf_path))
pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
pix.save("tmp/pdfs/b6-invoice-sample.png")
print({"pages": len(reader.pages), "bytes": pdf_path.stat().st_size, "render": [pix.width, pix.height]})
