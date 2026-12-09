"""ES: Este módulo especifica regresiones ejecutables para el dominio de paneles.

EN: This module specifies executable regressions for the dashboard domain.

Contexto existente / Existing context:
Regression coverage for tests in the dashboard domain.
"""

import json
import re

import pytest

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.dashboard.services import dashboard_manifest_for_user, dashboard_profile_for_user
from apps.enterprise.models import CompanyPublicSettings


def assign_role(user, *, code, permission_codes):
    permissions = [
        PermissionCode.objects.create(module=value.split(".")[0], code=value, name=value)
        for value in permission_codes
    ]
    role = Role.objects.create(code=code, name=code.replace("_", " ").title())
    role.permissions.add(*permissions)
    UserRole.objects.create(user=user, role=role)
    return role


@pytest.mark.django_db
def test_public_home_is_available_without_login(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Concesionaria automotriz" in response.content
    assert b"Usuarios y roles" not in response.content


@pytest.mark.django_db
def test_public_home_restores_safe_defaults_for_company_without_settings(client):
    Company.objects.create(
        legal_name="Vinova Legacy S.A.",
        commercial_name="Vinova Legacy",
        ruc="1799999999052",
    )

    response = client.get("/")

    assert response.status_code == 200
    assert b'id="servicios"' in response.content
    assert b'id="nosotros"' not in response.content
    assert CompanyPublicSettings.objects.count() == 1


def _public_navigation(response):
    html = response.content.decode()
    match = re.search(r'<nav class="public-nav".*?</nav>', html, re.DOTALL)
    assert match is not None
    return match.group()


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("path", "active_label"),
    (
        ("/vehicles/", "Vehículos"),
        ("/leads/request/", "Contacto"),
    ),
)
def test_public_navigation_marks_only_the_resolved_section(client, path, active_label):
    navigation = _public_navigation(client.get(path))

    assert navigation.count('aria-current="page"') == 1
    assert f'aria-current="page">{active_label}</a>' in navigation


@pytest.mark.django_db
def test_public_home_marks_inicio_as_the_only_navigation_section(client):
    navigation = _public_navigation(client.get("/"))

    assert navigation.count('aria-current="page"') == 1
    assert 'aria-current="page">Inicio</a>' in navigation


@pytest.mark.django_db
def test_about_remains_available_from_home_and_footer_without_crowding_navbar(client):
    response = client.get("/")
    navigation = _public_navigation(response)

    assert ">Nosotros</a>" not in navigation
    assert 'href="/nosotros/#nosotros">Nosotros</a>' in response.content.decode()
    assert 'id="nosotros"' not in response.content.decode()
    about_response = client.get("/nosotros/")
    assert about_response.status_code == 200
    assert 'id="nosotros"' in about_response.content.decode()


@pytest.mark.django_db
def test_services_remain_available_from_home_without_crowding_navbar(client):
    response = client.get("/")
    navigation = _public_navigation(response)

    assert ">Servicios</a>" not in navigation
    assert b'id="servicios"' in response.content
    assert client.get("/servicios/").status_code == 200


@pytest.mark.django_db
def test_authenticated_staff_user_can_open_public_home_without_losing_session(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="staff-public-home",
        email="staff-public-home@example.com",
        password="x",
        is_staff=True,
    )
    assign_role(user, code="staff_public_home", permission_codes=("dashboard.view",))
    client.force_login(user)

    response = client.get("/")

    assert response.status_code == 200
    assert response.context["user"] == user
    assert "Área de trabajo" in response.content.decode()
    assert b"Iniciar sesi" not in response.content


@pytest.mark.django_db
def test_public_home_copy_does_not_explain_internal_operation(client):
    body = client.get("/").content.decode().lower()

    for phrase in (
        "panel interno",
        "panel de trabajadores",
        "módulo de vehículos",
        "operación interna",
        "permisos administrativos",
        "infraestructura",
    ):
        assert phrase not in body


@pytest.mark.django_db
def test_public_home_never_counts_or_renders_private_branches(client):
    company = Company.objects.create(
        legal_name="Empresa pública controlada S.A.",
        commercial_name="Empresa controlada",
        ruc="1799999999077",
    )
    CompanyPublicSettings.objects.create(company=company)
    Branch.objects.create(
        company=company,
        name="Punto visible",
        code="VISIBLE",
        city="Quito",
        is_public=True,
    )
    Branch.objects.create(
        company=company,
        name="Bodega privada",
        code="PRIVATE",
        city="Quito",
        is_public=False,
    )
    Branch.objects.create(
        company=company,
        name="Bodega marcada pública",
        code="WAREHOUSE",
        city="Quito",
        branch_type=Branch.BranchType.WAREHOUSE,
        is_public=True,
    )

    response = client.get("/")
    body = response.content.decode()

    assert response.context["public_branch_count"] == 1
    assert "Punto visible" in body
    assert "Bodega privada" not in body
    assert "Bodega marcada pública" not in body


@pytest.mark.django_db
def test_hiding_public_branches_keeps_services_and_about_available(client):
    company = Company.objects.create(
        legal_name="Empresa sin directorio S.A.",
        commercial_name="Empresa sin directorio",
        ruc="1799999999078",
    )
    CompanyPublicSettings.objects.create(company=company, show_public_branches=False)

    for path in ("/", "/servicios/"):
        body = client.get(path).content.decode()
        assert 'id="servicios"' in body
        assert 'id="nosotros"' not in body
        assert 'id="concesionarias"' not in body

    about_body = client.get("/nosotros/").content.decode()
    assert 'id="nosotros"' in about_body
    assert 'id="concesionarias"' not in about_body


@pytest.mark.django_db
def test_internal_dashboard_requires_login(client):
    response = client.get("/dashboard/")
    assert response.status_code == 302
    assert "/accounts/login/" in response.headers["Location"]


@pytest.mark.django_db
def test_common_user_dashboard_redirects_to_profile(client, django_user_model):
    user = django_user_model.objects.create_user(username="cliente", email="cliente@example.com", password="x")
    client.force_login(user)
    response = client.get("/dashboard/")
    assert response.status_code == 302
    assert response.headers["Location"] == "/accounts/profile/"


@pytest.mark.django_db
def test_role_router_sends_seller_to_seller_dashboard(client, django_user_model):
    user = django_user_model.objects.create_user(username="seller", email="seller@example.com", password="x")
    perms = []
    for code in ["dashboard.view", "sales.quote", "sales.reserve", "customers.view", "vehicles.view"]:
        module = code.split(".")[0]
        perms.append(PermissionCode.objects.create(module=module, code=code, name=code))
    role = Role.objects.create(code="vendedor", name="Vendedor")
    role.permissions.add(*perms)
    UserRole.objects.create(user=user, role=role)
    client.force_login(user)
    response = client.get("/dashboard/")
    assert response.status_code == 200
    assert b"Ventas y atenci" in response.content
    assert b"/dashboard/seller/" in response.content
    response = client.get("/dashboard/seller/")
    assert response.status_code == 200
    assert b"Dashboard vendedor" in response.content
    assert b"Usuarios y roles" not in response.content


@pytest.mark.django_db
def test_admin_dashboard_exposes_staff_management(client, django_user_model):
    user = django_user_model.objects.create_user(username="admin", email="admin@example.com", password="x")
    perms = []
    for code in ["dashboard.view", "accounts.manage_users", "companies.manage", "branches.manage"]:
        module = code.split(".")[0]
        perms.append(PermissionCode.objects.create(module=module, code=code, name=code))
    role = Role.objects.create(code="admin_general", name="Administrador general")
    role.permissions.add(*perms)
    UserRole.objects.create(user=user, role=role)
    client.force_login(user)
    assert dashboard_profile_for_user(user).code == "admin"
    response = client.get("/dashboard/")
    assert response.status_code == 200
    assert b"Administraci" in response.content
    assert b"Usuarios y roles" in response.content
    response = client.get("/dashboard/admin/")
    assert response.status_code == 200
    assert b"Dashboard administrador" in response.content


@pytest.mark.django_db
def test_common_user_profile_does_not_expose_staff_navigation(client, django_user_model):
    user = django_user_model.objects.create_user(username="cliente", email="cliente2@example.com", password="x")
    client.force_login(user)
    response = client.get("/accounts/profile/")
    assert response.status_code == 200
    assert b"Usuarios y roles" not in response.content
    assert b"Empresas" not in response.content
    assert b"Panel interno" not in response.content


@pytest.mark.django_db
def test_authorized_profile_uses_personal_workspace_language(client, django_user_model):
    user = django_user_model.objects.create_user(username="perfil-staff", password="x")
    assign_role(user, code="perfil_staff", permission_codes=("dashboard.view",))
    client.force_login(user)

    body = client.get("/accounts/profile/").content.decode().lower()

    assert "mi espacio de trabajo" in body
    assert "panel interno" not in body
    assert "operación interna" not in body


@pytest.mark.django_db
def test_staff_profile_stays_inside_workspace_for_user_with_multiple_roles(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="perfil-multirrol",
        email="perfil-multirrol@example.com",
        password="x",
    )
    role = Role.objects.create(code="perfil_multirrol", name="Perfil multirrol")
    role.permissions.set(
        [
            PermissionCode.objects.get_or_create(
                code=code,
                defaults={"module": code.split(".")[0], "name": code},
            )[0]
            for code in ("dashboard.view", "portal.access")
        ]
    )
    UserRole.objects.create(user=user, role=role)
    company = Company.objects.create(
        legal_name="Perfil Multirrol S.A.",
        commercial_name="Perfil Multirrol",
        ruc="1799999999088",
    )
    branch = Branch.objects.create(company=company, name="Matriz perfil", code="PROFILE-MULTI")
    Customer.objects.create(
        first_name="Perfil",
        last_name="Multirrol",
        email=user.email,
        account=user,
        assigned_branch=branch,
        status=Customer.Status.ACTIVE,
    )
    client.force_login(user)

    staff_profile = client.get("/accounts/profile/")
    portal_profile = client.get("/mi-cuenta/perfil/")

    assert staff_profile.status_code == 200
    assert 'class="app-shell"' in staff_profile.content.decode()
    assert "Mi espacio de trabajo" in staff_profile.content.decode()
    assert portal_profile.status_code == 200
    assert 'class="portal-app-shell"' in portal_profile.content.decode()


@pytest.mark.django_db
def test_dashboard_kpi_group_has_detail_action_without_duplicating_quick_action(client, django_user_model):
    user = django_user_model.objects.create_user(username="dashboard-actions", password="x")
    assign_role(
        user,
        code="dashboard_actions",
        permission_codes=("dashboard.view", "sales.quote"),
    )
    client.force_login(user)

    response = client.get("/dashboard/")
    body = response.content.decode()

    assert response.status_code == 200
    assert response.context["dashboard_primary_widget"]["url"] == "/dashboard/sales/"
    assert 'href="/dashboard/sales/">Abrir detalle</a>' in body
    assert body.count("Nueva cotización") == 1
    assert ">Recientes<" not in body
    assert " Stable" not in body


@pytest.mark.django_db
def test_custom_role_profile_and_widgets_come_from_real_permissions(django_user_model):
    user = django_user_model.objects.create_user(username="custom-stock", email="stock@example.com", password="x")
    assign_role(
        user,
        code="operacion_personalizada",
        permission_codes=("dashboard.view", "inventory.view"),
    )

    manifest = dashboard_manifest_for_user(user)

    assert manifest.profile.code == "inventory"
    assert [widget.key for widget in manifest.widgets] == ["inventory", "tasks", "activity"]
    assert manifest.actions == ()


@pytest.mark.django_db
def test_billing_profile_excludes_general_sales_and_prioritizes_own_documents(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="billing-safe",
        email="billing-safe@example.com",
        password="x",
    )
    assign_role(
        user,
        code="facturacion",
        permission_codes=(
            "dashboard.view",
            "invoices.view",
            "invoices.issue",
            "sales.sell",
        ),
    )
    client.force_login(user)

    response = client.get("/dashboard/billing/")

    assert response.status_code == 200
    manifest = response.context["dashboard_manifest"]
    assert manifest.profile.code == "billing"
    assert [widget.key for widget in manifest.widgets] == ["invoices", "tasks", "activity"]
    invoice_widget = next(widget for widget in response.context["dashboard_widgets"] if widget["key"] == "invoices")
    assert [item["label"] for item in invoice_widget["items"]] == [
        "Mis documentos emitidos",
        "Operaciones pendientes de facturación",
        "Mis borradores",
        "Documentos que requieren revisión",
    ]
    body = response.content.decode()
    assert "Valor vendido del mes" not in body
    assert ">Reservas<" not in body


@pytest.mark.django_db
def test_dashboard_preferences_cannot_restore_unauthorized_content(django_user_model):
    user = django_user_model.objects.create_user(username="seller-safe", email="seller-safe@example.com", password="x")
    assign_role(
        user,
        code="vendedor",
        permission_codes=("dashboard.view", "sales.quote", "customers.view"),
    )

    manifest = dashboard_manifest_for_user(
        user,
        {
            "widget_order": ["inventory", "activity", "sales"],
            "action_order": ["new_invoice", "new_quote"],
        },
    )

    assert [widget.key for widget in manifest.widgets] == ["activity", "sales", "customers", "tasks"]
    assert [action["key"] for action in manifest.actions] == ["new_quote"]


@pytest.mark.django_db
def test_dashboard_preferences_endpoint_sanitizes_keys(client, django_user_model):
    user = django_user_model.objects.create_user(username="seller-prefs", email="seller-prefs@example.com", password="x")
    assign_role(
        user,
        code="vendedor",
        permission_codes=("dashboard.view", "sales.quote"),
    )
    client.force_login(user)

    response = client.post(
        "/dashboard/preferences/",
        data=json.dumps({
            "widget_order": ["activity", "inventory", "activity", "sales"],
            "action_order": ["new_invoice", "new_quote", "new_quote"],
        }),
        content_type="application/json",
    )

    assert response.status_code == 200
    assert response.json() == {
        "widget_order": ["activity", "sales"],
        "action_order": ["new_quote"],
    }
