from pathlib import Path

import pytest
from django.conf import settings
from django.urls import reverse

from apps.leads.models import Lead


def _read(relative: str) -> str:
    return (Path(settings.BASE_DIR) / relative).read_text(encoding="utf-8")


def test_public_request_flow_uses_stable_success_contract():
    source = _read("tests/e2e/test_functional_flows.py")
    template = _read("templates/leads/public/request_success.html")

    assert 'get_by_role("button", name="Enviar solicitud")' in source
    assert "window.location.pathname.startsWith('/leads/request/success/')" in source
    assert 'Lead.objects.filter(email="publico.qa@example.com"' in source
    assert 'data-testid="lead-request-success"' in template
    assert 'id="lead-request-success-title"' in template



@pytest.mark.django_db
def test_public_success_page_renders_confirmation(client):
    lead = Lead.objects.create(
        full_name="Cliente Confirmación QA",
        email="confirmacion.qa@example.com",
        consent_data_processing=True,
    )
    session = client.session
    session["last_public_lead"] = str(lead.public_id)
    session.save()

    response = client.get(reverse("leads:public_success", kwargs={"public_id": lead.public_id}))

    assert response.status_code == 200
    assert b'data-testid="lead-request-success"' in response.content
    assert b'id="lead-request-success-title"' in response.content
    assert "Gracias por contactarnos" in response.content.decode("utf-8")
    assert lead.code.encode("utf-8") in response.content

def test_inventory_action_has_specific_accessible_name():
    source = _read("tests/e2e/test_functional_flows.py")
    template = _read("templates/inventory/internal/item_form.html")

    assert '>Guardar artículo</button>' in template
    assert 'get_by_role("button", name="Guardar artículo")' in source


def test_document_e2e_uses_allowed_pdf_and_verifies_persistence():
    source = _read("tests/e2e/test_functional_flows.py")

    assert 'NamedTemporaryFile(suffix=".pdf"' in source
    assert r'b"%PDF-1.4\n"' in source
    assert 'PrivateDocument.objects.get(title="Documento E2E")' in source
    assert 'NamedTemporaryFile(suffix=".txt"' not in source


def test_mobile_internal_filters_are_contained():
    css = _read("static/css/vinova.css")

    assert "v0.23.2.6 Final E2E and mobile overflow stabilization" in css
    assert ".internal-filter-form{display:grid" in css
    assert ".main-content{padding:18px}" in css
    assert ".responsive-table{overflow-x:auto" in css
    assert ".data-table{min-width:720px}" in css


def test_responsive_failure_reports_offending_elements():
    source = _read("tests/e2e/test_functional_flows.py")

    assert "const viewportWidth = document.documentElement.clientWidth" in source
    assert "item.right > viewportWidth + 2 || item.left < -2" in source
    assert "{offenders}" in source


def test_product_version_is_v02326():
    assert settings.VINOVA_PRODUCT_VERSION == "0.23.2.6"
    assert settings.SPECTACULAR_SETTINGS["VERSION"] == "0.23.2.6"
