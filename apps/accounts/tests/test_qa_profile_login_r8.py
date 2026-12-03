"""ES: Verifica el acceso temporal por perfiles sintéticos limitado a QA local.

EN: Verifies temporary synthetic-profile access restricted to local QA.
"""

from __future__ import annotations

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.core.cache import cache
from django.core.management import CommandError, call_command
from django.test import Client
from django.urls import reverse

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.accounts.qa_profile_login import qa_profile_choices
from apps.audit.models import AuditLog
from apps.common.rate_limit import _rate_limit_key
from apps.customers.models import Customer


@pytest.fixture
def qa_profile_context(db, settings, django_user_model):
    settings.DEBUG = False
    settings.VINOVA_ENVIRONMENT = "local-qa"
    settings.VINOVA_QA_PROFILE_LOGIN_ENABLED = True
    settings.VINOVA_QA_PROFILE_ACCOUNTS = {"vendedor": "qa-vendedor"}
    permission = PermissionCode.objects.create(
        module="dashboard",
        code="dashboard.view",
        name="Ver dashboard",
    )
    role = Role.objects.create(code="vendedor", name="Vendedor", level=30)
    role.permissions.add(permission)
    user = django_user_model.objects.create_user(
        username="qa-vendedor",
        email="qa-vendedor@example.invalid",
        password="SyntheticPasswordOnlyForTest2026!",
    )
    UserRole.objects.create(user=user, role=role)
    return user, role


@pytest.mark.django_db
def test_selector_is_absent_and_route_is_not_found_by_default(client, settings):
    settings.VINOVA_QA_PROFILE_LOGIN_ENABLED = False

    assert "Solo QA local" not in client.get(reverse("accounts:login")).content.decode()
    assert client.post(reverse("accounts:qa_profile_login"), {"profile": "vendedor"}).status_code == 404


def test_selector_exposes_only_real_role_label_not_account_or_password(client, qa_profile_context):
    user, _role = qa_profile_context

    body = client.get(reverse("accounts:login")).content.decode()

    assert "Solo QA local" in body
    assert '<option value="vendedor">Vendedor</option>' in body
    assert user.username not in body
    assert user.email not in body
    assert "SyntheticPasswordOnlyForTest2026!" not in body


def test_profile_login_preserves_rbac_and_records_audit(client, qa_profile_context):
    user, role = qa_profile_context
    password_hash = user.password
    assignment_ids = list(user.user_roles.values_list("pk", flat=True))

    response = client.post(reverse("accounts:qa_profile_login"), {"profile": role.code})

    assert response.status_code == 302
    assert response.headers["Location"] == reverse("dashboard:staff_home")
    assert client.session["_auth_user_id"] == str(user.pk)
    assert client.session["vinova_2fa_verified"] is False
    user.refresh_from_db()
    assert user.password == password_hash
    assert list(user.user_roles.values_list("pk", flat=True)) == assignment_ids
    assert AuditLog.objects.filter(
        action="qa.profile_login",
        user=user,
        after__role="vendedor",
        after__environment="local-qa",
    ).exists()


def test_profile_quotas_are_isolated_and_render_a_styled_429(
    client,
    qa_profile_context,
    settings,
    django_user_model,
):
    cache.clear()
    user, _role = qa_profile_context
    permission = PermissionCode.objects.get(code="dashboard.view")
    second_role = Role.objects.create(code="marketing", name="Marketing", level=40)
    second_role.permissions.add(permission)
    second_user = django_user_model.objects.create_user(
        username="qa-marketing",
        email="qa-marketing@example.invalid",
        password=None,
    )
    UserRole.objects.create(user=second_user, role=second_role)
    settings.VINOVA_QA_PROFILE_ACCOUNTS = {
        "vendedor": user.username,
        "marketing": second_user.username,
    }
    settings.VINOVA_QA_PROFILE_LOGIN_MAX_ATTEMPTS = 1
    settings.VINOVA_QA_PROFILE_LOGIN_TOTAL_MAX_ATTEMPTS = 10
    settings.VINOVA_QA_PROFILE_LOGIN_WINDOW_SECONDS = 120

    assert client.post(reverse("accounts:qa_profile_login"), {"profile": "vendedor"}).status_code == 302
    client.logout()
    assert client.post(reverse("accounts:qa_profile_login"), {"profile": "marketing"}).status_code == 302
    client.logout()

    limited = client.post(reverse("accounts:qa_profile_login"), {"profile": "vendedor"})

    body = limited.content.decode()
    assert limited.status_code == 429
    assert limited["Retry-After"] == "120"
    assert "Demasiadas solicitudes" in body
    assert "auth-public-card" in body
    assert "Volver al inicio de sesión" in body


def test_qa_global_quota_still_rejects_repeated_invalid_abuse(
    client,
    qa_profile_context,
    settings,
):
    cache.clear()
    settings.VINOVA_QA_PROFILE_LOGIN_TOTAL_MAX_ATTEMPTS = 1
    settings.VINOVA_QA_PROFILE_LOGIN_WINDOW_SECONDS = 120

    first = client.post(reverse("accounts:qa_profile_login"), {"profile": "not-configured"})
    limited = client.post(reverse("accounts:qa_profile_login"), {"profile": "another-invalid"})

    assert first.status_code == 404
    assert limited.status_code == 429


def test_profile_login_rejects_arbitrary_identifier(client, qa_profile_context):
    user, _role = qa_profile_context

    response = client.post(reverse("accounts:qa_profile_login"), {"profile": str(user.pk)})

    assert response.status_code == 404
    assert "_auth_user_id" not in client.session
    assert not AuditLog.objects.filter(action="qa.profile_login").exists()


def test_profile_login_keeps_csrf_protection(qa_profile_context):
    _user, role = qa_profile_context
    csrf_client = Client(enforce_csrf_checks=True)
    login_page = csrf_client.get(reverse("accounts:login"))
    token = login_page.cookies["csrftoken"].value

    assert csrf_client.post(reverse("accounts:qa_profile_login"), {"profile": role.code}).status_code == 403
    accepted = csrf_client.post(
        reverse("accounts:qa_profile_login"),
        {"profile": role.code, "csrfmiddlewaretoken": token},
        HTTP_X_CSRFTOKEN=token,
    )
    assert accepted.status_code == 302


@pytest.mark.parametrize("environment", ("staging", "production", "public"))
def test_profile_login_rejects_non_local_environments(settings, environment):
    settings.DEBUG = False
    settings.VINOVA_ENVIRONMENT = environment
    settings.VINOVA_QA_PROFILE_LOGIN_ENABLED = True
    settings.VINOVA_QA_PROFILE_ACCOUNTS = {"vendedor": "qa-vendedor"}

    with pytest.raises(ImproperlyConfigured, match="entornos locales autorizados"):
        qa_profile_choices()


def test_profile_login_allows_portable_environment_without_debug(client, qa_profile_context, settings):
    settings.VINOVA_ENVIRONMENT = "portable"
    settings.DEBUG = False

    body = client.get(reverse("accounts:login")).content.decode()

    assert '<option value="vendedor">Vendedor</option>' in body
    assert client.post(reverse("accounts:qa_profile_login"), {"profile": "vendedor"}).status_code == 302


def test_profile_login_hides_selector_while_accounts_are_unprovisioned(client, qa_profile_context, settings):
    settings.VINOVA_QA_PROFILE_ACCOUNTS = {"vendedor": "qa-vendedor", "gerente_comercial": "qa-no-aprovisionado"}

    body = client.get(reverse("accounts:login")).content.decode()

    assert '<option value="vendedor">Vendedor</option>' in body
    assert "qa-no-aprovisionado" not in body
    assert '<option value="gerente_comercial">' not in body


@pytest.mark.django_db
def test_profile_mapping_rejects_real_owner_and_unverifiable_role(
    settings,
    django_user_model,
):
    settings.DEBUG = True
    settings.VINOVA_ENVIRONMENT = "local-qa"
    settings.VINOVA_QA_PROFILE_LOGIN_ENABLED = True
    settings.VINOVA_QA_PROFILE_ACCOUNTS = {"superadmin": "owner"}
    role = Role.objects.create(code="superadmin", name="Superadmin")
    permission = PermissionCode.objects.create(
        module="dashboard",
        code="dashboard.view",
        name="Ver dashboard",
    )
    role.permissions.add(permission)
    owner = django_user_model.objects.create_superuser(
        username="owner",
        email="owner@example.com",
        password="OwnerPasswordOnlyForTest2026!",
    )
    UserRole.objects.create(user=owner, role=role)

    with pytest.raises(ImproperlyConfigured, match="Staff o superusuario"):
        qa_profile_choices()


def test_profile_mapping_rejects_role_without_permissions(qa_profile_context):
    _user, role = qa_profile_context
    role.permissions.clear()

    with pytest.raises(ImproperlyConfigured, match="permisos verificables"):
        qa_profile_choices()


def test_reset_qa_profile_rate_limit_only_deletes_target_quotas(
    qa_profile_context,
):
    client_ip = "198.51.100.24"
    target_keys = (
        _rate_limit_key(
            scope="qa-profile-login-profile",
            client_ip=client_ip,
            client_identity="vendedor",
        ),
        _rate_limit_key(scope="qa-profile-login-global", client_ip=client_ip),
        _rate_limit_key(scope="qa-profile-login", client_ip=client_ip),
    )
    unrelated_key = _rate_limit_key(
        scope="qa-profile-login-profile",
        client_ip=client_ip,
        client_identity="cliente",
    )
    for key in (*target_keys, unrelated_key):
        cache.set(key, 7, timeout=300)

    call_command(
        "reset_qa_profile_rate_limit",
        client_ip=client_ip,
        profile="vendedor",
        verbosity=0,
    )

    assert all(cache.get(key) is None for key in target_keys)
    assert cache.get(unrelated_key) == 7


@pytest.mark.django_db
def test_provision_command_is_explicit_idempotent_and_uses_unusable_passwords(
    settings,
    django_user_model,
):
    settings.DEBUG = True
    settings.VINOVA_ENVIRONMENT = "local-qa"
    settings.VINOVA_QA_PROFILE_LOGIN_ENABLED = True
    settings.VINOVA_QA_PROFILE_ACCOUNTS = {
        "superadmin": "qa-superadmin",
        "cliente": "qa-cliente",
    }
    manage, _ = PermissionCode.objects.get_or_create(
        code="customers.manage",
        defaults={"module": "customers", "name": "Gestionar clientes"},
    )
    portal, _ = PermissionCode.objects.get_or_create(
        code="portal.access",
        defaults={"module": "portal", "name": "Acceso al portal"},
    )
    superadmin = Role.objects.create(code="superadmin", name="Superadmin del sistema", level=1)
    superadmin.permissions.add(manage)
    client_role = Role.objects.create(code="cliente", name="Cliente", level=100)
    client_role.permissions.add(portal)

    call_command("provision_qa_profiles", verbosity=0)
    assert not django_user_model.objects.filter(username__startswith="qa-").exists()

    call_command("provision_qa_profiles", apply=True, verbosity=0)
    users = list(django_user_model.objects.filter(username__startswith="qa-").order_by("username"))
    assert [user.username for user in users] == ["qa-cliente", "qa-superadmin"]
    assert all(not user.has_usable_password() for user in users)
    assert Customer.objects.filter(account__username="qa-cliente", source="qa_portal_compatibility").exists()
    assert len(qa_profile_choices()) == 2

    counts = (django_user_model.objects.count(), UserRole.objects.count(), Customer.objects.count())
    call_command("provision_qa_profiles", apply=True, verbosity=0)
    assert (django_user_model.objects.count(), UserRole.objects.count(), Customer.objects.count()) == counts


@pytest.mark.django_db
def test_provision_command_never_repairs_an_existing_account(settings, django_user_model):
    settings.DEBUG = True
    settings.VINOVA_ENVIRONMENT = "local-qa"
    settings.VINOVA_QA_PROFILE_LOGIN_ENABLED = True
    settings.VINOVA_QA_PROFILE_ACCOUNTS = {"marketing": "qa-marketing"}
    permission = PermissionCode.objects.create(
        module="dashboard",
        code="dashboard.view",
        name="Ver dashboard",
    )
    role = Role.objects.create(code="marketing", name="Marketing", level=40)
    role.permissions.add(permission)
    existing = django_user_model.objects.create_user(
        username="qa-marketing",
        email="persona@example.com",
        password="ExistingPassword2026!",
    )
    password_hash = existing.password

    with pytest.raises(CommandError, match="no cumple el aislamiento"):
        call_command("provision_qa_profiles", apply=True, verbosity=0)

    existing.refresh_from_db()
    assert existing.password == password_hash
    assert not existing.user_roles.exists()


@pytest.mark.django_db
def test_provision_command_rejects_existing_account_with_wrong_branch(
    settings,
    django_user_model,
):
    from apps.branches.models import Branch
    from apps.companies.models import Company

    settings.DEBUG = True
    settings.VINOVA_ENVIRONMENT = "local-qa"
    settings.VINOVA_QA_PROFILE_LOGIN_ENABLED = True
    settings.VINOVA_QA_PROFILE_ACCOUNTS = {"vendedor": "qa-vendedor"}
    permission = PermissionCode.objects.create(
        module="dashboard",
        code="dashboard.view",
        name="Ver dashboard",
    )
    role = Role.objects.create(code="vendedor", name="Vendedor", level=30)
    role.permissions.add(permission)
    company = Company.objects.create(
        legal_name="QA perfiles S.A.",
        commercial_name="QA perfiles",
        ruc="1799999999008",
    )
    expected_branch = Branch.objects.create(
        company=company,
        name="QA esperada",
        code="qa-expected",
        city="Quito",
    )
    other_branch = Branch.objects.create(
        company=company,
        name="QA diferente",
        code="qa-other",
        city="Guayaquil",
    )
    existing = django_user_model.objects.create_user(
        username="qa-vendedor",
        email="qa-vendedor@example.invalid",
        password=None,
        branch=other_branch,
    )
    UserRole.objects.create(user=existing, role=role, branch=other_branch)

    with pytest.raises(CommandError, match="no cumple el aislamiento"):
        call_command(
            "provision_qa_profiles",
            branch_id=expected_branch.pk,
            apply=True,
            verbosity=0,
        )

    existing.refresh_from_db()
    assert existing.branch_id == other_branch.pk
    assert existing.active_role_assignments().get().branch_id == other_branch.pk


@pytest.mark.django_db
def test_provision_command_creates_isolated_qa_branch_for_scoped_roles(settings, django_user_model):
    from apps.branches.models import Branch

    settings.DEBUG = False
    settings.VINOVA_ENVIRONMENT = "portable"
    settings.VINOVA_QA_PROFILE_LOGIN_ENABLED = True
    settings.VINOVA_QA_PROFILE_ACCOUNTS = {"vendedor": "qa-vendedor"}
    permission = PermissionCode.objects.create(code="dashboard.view", module="dashboard", name="Ver dashboard")
    role = Role.objects.create(code="vendedor", name="Vendedor", level=30)
    role.permissions.add(permission)

    call_command("provision_qa_profiles", apply=True, verbosity=0)

    user = django_user_model.objects.get(username="qa-vendedor")
    branch = Branch.objects.get(code="qa-local")
    assert branch.is_active is True
    assert user.branch_id == branch.pk
    assert user.active_role_assignments().get().branch_id == branch.pk


@pytest.mark.django_db
def test_provision_command_dry_run_does_not_create_qa_scope(settings, django_user_model):
    from apps.branches.models import Branch
    from apps.companies.models import Company

    settings.DEBUG = False
    settings.VINOVA_ENVIRONMENT = "portable"
    settings.VINOVA_QA_PROFILE_LOGIN_ENABLED = True
    settings.VINOVA_QA_PROFILE_ACCOUNTS = {"vendedor": "qa-vendedor"}
    permission = PermissionCode.objects.create(
        code="dashboard.view",
        module="dashboard",
        name="Ver dashboard",
    )
    role = Role.objects.create(code="vendedor", name="Vendedor", level=30)
    role.permissions.add(permission)

    call_command("provision_qa_profiles", verbosity=0)

    assert not django_user_model.objects.filter(username="qa-vendedor").exists()
    assert not Company.objects.exists()
    assert not Branch.objects.exists()


@pytest.mark.django_db
def test_provision_command_reuses_existing_synthetic_scope(settings, django_user_model):
    from apps.branches.models import Branch
    from apps.companies.models import Company

    settings.DEBUG = False
    settings.VINOVA_ENVIRONMENT = "portable"
    settings.VINOVA_QA_PROFILE_LOGIN_ENABLED = True
    settings.VINOVA_QA_PROFILE_ACCOUNTS = {"vendedor": "qa-vendedor"}
    permission = PermissionCode.objects.create(
        code="dashboard.view",
        module="dashboard",
        name="Ver dashboard",
    )
    role = Role.objects.create(code="vendedor", name="Vendedor", level=30)
    role.permissions.add(permission)
    company = Company.objects.create(
        legal_name="VINOVA QA previa",
        commercial_name="VINOVA QA previa",
        ruc="1799999999007",
    )
    branch = Branch.objects.create(
        company=company,
        name="Alcance QA previo",
        code="qa-role-scope",
        city="Quito",
        is_public=False,
    )
    user = django_user_model.objects.create_user(
        username="qa-vendedor",
        email="qa-vendedor@example.invalid",
        password=None,
        branch=branch,
    )
    UserRole.objects.create(user=user, role=role, branch=branch)

    call_command("provision_qa_profiles", apply=True, verbosity=0)

    assert Branch.objects.filter(code="qa-role-scope").count() == 1
    assert not Branch.objects.filter(code="qa-local").exists()
    user.refresh_from_db()
    assert user.branch_id == branch.pk
    assert user.active_role_assignments().get().branch_id == branch.pk
