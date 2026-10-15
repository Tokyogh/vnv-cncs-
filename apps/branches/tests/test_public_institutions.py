from decimal import Decimal

import pytest
from django.test import override_settings
from django.urls import reverse

from apps.branches.forms import BranchForm
from apps.branches.models import Branch
from apps.branches.api.serializers import BranchSerializer
from apps.companies.models import Company


pytestmark = pytest.mark.django_db


@pytest.fixture
def institution_company():
    return Company.objects.create(
        legal_name="Red Instituciones S.A.",
        commercial_name="Red Instituciones",
        ruc="1795555555001",
        is_active=True,
    )


def make_branch(company, *, code, name, branch_type, **overrides):
    values = {
        "company": company,
        "code": code,
        "name": name,
        "branch_type": branch_type,
        "city": "Quito",
        "province": "Pichincha",
        "address": "Av. Pública 123",
        "opening_hours": "Lunes a viernes",
        "services": ["Atención", "Asesoría"],
        "is_public": True,
        "is_active": True,
    }
    values.update(overrides)
    return Branch.objects.create(**values)


def test_public_directory_exposes_only_active_public_supported_records(client, institution_company):
    visible = make_branch(
        institution_company,
        code="PUB-1",
        name="Institución visible",
        branch_type=Branch.BranchType.AFFILIATED_INSTITUTION,
        latitude=Decimal("-0.180653"),
        longitude=Decimal("-78.467834"),
    )
    make_branch(
        institution_company,
        code="PRIVATE",
        name="Sede privada",
        branch_type=Branch.BranchType.DEALERSHIP,
        is_public=False,
    )
    make_branch(
        institution_company,
        code="INACTIVE",
        name="Sede inactiva",
        branch_type=Branch.BranchType.SERVICE_CENTER,
        is_active=False,
    )
    make_branch(
        institution_company,
        code="WAREHOUSE",
        name="Bodega no comercial",
        branch_type=Branch.BranchType.WAREHOUSE,
    )

    response = client.get(reverse("institutions:list"))
    body = response.content.decode()

    assert response.status_code == 200
    assert list(response.context["institutions"]) == [visible]
    assert "Institución visible" in body
    assert "Sede privada" not in body
    assert "Sede inactiva" not in body
    assert "Bodega no comercial" not in body
    assert 'data-lat="-0.180653"' in body
    assert 'aria-current="page">Instituciones</a>' in body


def test_directory_counts_types_and_keeps_all_records_for_client_filters(client, institution_company):
    make_branch(institution_company, code="INST", name="Aliado", branch_type=Branch.BranchType.AFFILIATED_INSTITUTION)
    make_branch(institution_company, code="DEALER", name="Concesionario", branch_type=Branch.BranchType.DEALERSHIP)
    make_branch(institution_company, code="CARE", name="Atención", branch_type=Branch.BranchType.SERVICE_CENTER)

    response = client.get(reverse("institutions:list"), {"tipo": "dealership"})

    assert response.status_code == 200
    assert response.context["active_type"] == "dealership"
    assert response.context["institution_counts"] == {"institution": 1, "dealership": 1, "service_center": 1}
    assert len(response.context["institutions"]) == 3
    assert b'data-initial-type="dealership"' in response.content
    assert b"data-clear-institution-filters" in response.content
    assert b"Limpiar filtros" in response.content


def test_directory_rejects_unknown_filter_without_query_expansion(client, institution_company):
    make_branch(institution_company, code="INST", name="Aliado", branch_type=Branch.BranchType.AFFILIATED_INSTITUTION)

    response = client.get(reverse("institutions:list"), {"tipo": "<script>alert(1)</script>"})

    assert response.status_code == 200
    assert response.context["active_type"] == ""
    assert b"<script>alert(1)</script>" not in response.content


def test_directory_map_provider_is_optional_and_public_key_is_never_required(client, institution_company):
    make_branch(institution_company, code="MAP", name="Mapa", branch_type=Branch.BranchType.DEALERSHIP)

    with override_settings(MAPTILER_PUBLIC_KEY=""):
        without_key = client.get(reverse("institutions:list"))
    assert without_key.status_code == 200
    assert b"maplibre-gl.js" not in without_key.content
    assert b"MAPTILER_PUBLIC_KEY" not in without_key.content
    assert b"Mapa no disponible" in without_key.content

    with override_settings(MAPTILER_PUBLIC_KEY="public-browser-key"):
        with_key = client.get(reverse("institutions:list"))
    assert b"maplibre-gl@4.7.1" in with_key.content
    assert b'data-maptiler-key="public-browser-key"' in with_key.content


def test_branch_form_normalizes_public_services_without_changing_access_flags(institution_company):
    form = BranchForm(
        data={
            "company": institution_company.pk,
            "name": "Sede administrada",
            "code": "FORM-1",
            "branch_type": Branch.BranchType.SERVICE_CENTER,
            "city": "Cuenca",
            "province": "Azuay",
            "address": "Centro",
            "phone": "+593 7 000 0000",
            "email": "sede@example.com",
            "description": "Atención segura",
            "opening_hours": "09h00 - 17h00",
            "latitude": "-2.900128",
            "longitude": "-79.005896",
            "services_text": "Atención, Garantías\nAtención; Repuestos",
            "is_public": True,
            "is_active": True,
        }
    )

    assert form.is_valid(), form.errors
    branch = form.save()
    assert branch.services == ["Atención", "Garantías", "Repuestos"]
    assert branch.is_public is True
    assert branch.is_active is True


def test_inactive_company_hides_its_otherwise_public_branch(client):
    company = Company.objects.create(
        legal_name="Empresa Inactiva S.A.", commercial_name="Inactiva", ruc="1795555555002", is_active=False
    )
    make_branch(company, code="HIDDEN", name="No visible", branch_type=Branch.BranchType.DEALERSHIP)

    response = client.get(reverse("institutions:list"))

    assert response.status_code == 200
    assert list(response.context["institutions"]) == []
    assert b"No visible" not in response.content


def test_branch_api_rejects_non_list_services(institution_company):
    serializer = BranchSerializer(
        data={
            "company": institution_company.pk,
            "name": "Sede API",
            "code": "API-1",
            "branch_type": Branch.BranchType.DEALERSHIP,
            "city": "Quito",
            "services": {"unexpected": "shape"},
            "is_public": True,
            "is_active": True,
        }
    )

    assert serializer.is_valid() is False
    assert "services" in serializer.errors
