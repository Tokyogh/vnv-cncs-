"""ES: Regresiones de política, revocación, UI y permisos del distintivo RCT-06.

EN: RCT-06 badge policy, revocation, UI, and permission regressions.
"""

from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import ContactVerification, PermissionCode, Role, UserRole
from apps.appointments.models import AppointmentRequest, AppointmentType
from apps.audit.models import AuditLog
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer, CustomerIdentityVerification
from apps.customers.services import (
    review_customer_identity,
    revoke_customer_identity_verification,
)
from apps.customers.verification import customer_verification_status


VALID_CEDULA = "0911453215"


@pytest.fixture
def verification_context(django_user_model):
    company = Company.objects.create(
        legal_name="VINOVA Verificación S.A.",
        commercial_name="VINOVA Verificación",
        ruc="1790000000006",
    )
    branch = Branch.objects.create(company=company, name="Centro", code="verify-centro", city="Quito")
    other_branch = Branch.objects.create(company=company, name="Sur", code="verify-sur", city="Quito")
    permissions = {}
    for code in (
        "customers.view",
        "customers.manage",
        "appointments.view",
        "portal.access",
    ):
        permissions[code], _ = PermissionCode.objects.get_or_create(
            code=code,
            defaults={"module": code.split(".")[0], "name": code},
        )
    manager = django_user_model.objects.create_user(
        username="verification-manager",
        email="manager@example.com",
        password="test-password",
    )
    manager_role = Role.objects.create(code="verification-manager", name="Responsable de verificación")
    manager_role.permissions.add(
        permissions["customers.view"],
        permissions["customers.manage"],
        permissions["appointments.view"],
    )
    UserRole.objects.create(user=manager, role=manager_role, branch=branch)

    user = django_user_model.objects.create_user(
        username="verified-client",
        email="verified@example.com",
        phone="0991111111",
        password="test-password",
    )
    client_role = Role.objects.create(code="verified-portal", name="Cliente verificado")
    client_role.permissions.add(permissions["portal.access"])
    UserRole.objects.create(user=user, role=client_role)
    customer = Customer.objects.create(
        customer_type=Customer.CustomerType.NATURAL,
        identification_type=Customer.IdentificationType.CEDULA,
        identification_number=VALID_CEDULA,
        first_name="Cliente",
        last_name="Verificado",
        email=user.email,
        phone=user.phone,
        status=Customer.Status.ACTIVE,
        assigned_branch=branch,
        account=user,
    )
    ContactVerification.objects.create(
        user=user,
        verified_email=user.email,
        email_verified_at=timezone.now(),
        verified_phone=user.phone,
        phone_verified_at=timezone.now(),
    )
    return {
        "branch": branch,
        "other_branch": other_branch,
        "manager": manager,
        "user": user,
        "customer": customer,
    }


@pytest.mark.django_db
def test_profile_requires_all_evidence_and_keeps_official_status_separate(verification_context):
    customer = verification_context["customer"]
    manager = verification_context["manager"]

    partial = customer_verification_status(customer)
    assert partial.email_confirmed is True
    assert partial.phone_confirmed is True
    assert partial.identity_reviewed is False
    assert partial.profile_verified is False

    evidence = review_customer_identity(
        actor=manager,
        customer=customer,
        method=CustomerIdentityVerification.Method.IN_PERSON_DOCUMENT,
    )
    customer.refresh_from_db()
    status = customer_verification_status(customer)

    assert evidence.status == CustomerIdentityVerification.Status.REVIEWED
    assert status.identity_reviewed is True
    assert status.identity_officially_verified is False
    assert status.profile_verified is True
    assert AuditLog.objects.filter(
        action="customers.identity_reviewed", object_id=str(customer.pk), is_sensitive=True
    ).exists()
    with pytest.raises(ValidationError, match="método"):
        review_customer_identity(
            actor=manager,
            customer=customer,
            method=CustomerIdentityVerification.Method.OFFICIAL_SOURCE,
        )


@pytest.mark.django_db
def test_changed_identity_or_contact_invalidates_badge_without_erasing_evidence(verification_context):
    customer = verification_context["customer"]
    review_customer_identity(
        actor=verification_context["manager"],
        customer=customer,
        method=CustomerIdentityVerification.Method.AUTHORIZED_RECORD,
    )
    assert customer_verification_status(customer).profile_verified is True

    customer.last_name = "Corregido"
    customer.save(update_fields=["last_name", "updated_at"])
    changed_identity = customer_verification_status(customer)
    assert changed_identity.identity_current is False
    assert changed_identity.profile_verified is False
    assert CustomerIdentityVerification.objects.filter(customer=customer).exists()

    review_customer_identity(
        actor=verification_context["manager"],
        customer=customer,
        method=CustomerIdentityVerification.Method.IN_PERSON_DOCUMENT,
    )
    customer.phone = "0992222222"
    customer.save(update_fields=["phone", "updated_at"])
    changed_contact = customer_verification_status(customer)
    assert changed_contact.phone_confirmed is False
    assert changed_contact.profile_verified is False


@pytest.mark.django_db
def test_revocation_is_audited_and_removes_badge(verification_context):
    customer = verification_context["customer"]
    manager = verification_context["manager"]
    review_customer_identity(
        actor=manager,
        customer=customer,
        method=CustomerIdentityVerification.Method.REMOTE_DOCUMENT,
    )

    evidence = revoke_customer_identity_verification(
        actor=manager,
        customer=customer,
        reason="El documento presentado requiere una nueva revisión.",
    )

    assert evidence.status == CustomerIdentityVerification.Status.REVOKED
    assert evidence.revoked_at is not None
    assert customer_verification_status(customer).profile_verified is False
    assert AuditLog.objects.filter(
        action="customers.identity_verification_revoked",
        object_id=str(customer.pk),
        is_sensitive=True,
    ).exists()


@pytest.mark.django_db
def test_badge_is_visible_to_authorized_staff_and_owner_but_grants_no_permission(
    client, verification_context
):
    customer = verification_context["customer"]
    review_customer_identity(
        actor=verification_context["manager"],
        customer=customer,
        method=CustomerIdentityVerification.Method.IN_PERSON_DOCUMENT,
    )

    client.force_login(verification_context["manager"])
    staff_response = client.get(reverse("customers_internal:detail", kwargs={"pk": customer.pk}))
    assert staff_response.status_code == 200
    assert b"Usuario verificado" in staff_response.content

    client.force_login(verification_context["user"])
    portal_response = client.get(reverse("portal:profile"))
    forbidden_response = client.get(reverse("customers_internal:detail", kwargs={"pk": customer.pk}))
    assert portal_response.status_code == 200
    assert b"Usuario verificado" in portal_response.content
    assert forbidden_response.status_code == 403


@pytest.mark.django_db
def test_branch_scope_blocks_identity_review_for_other_customer(client, verification_context):
    outsider = Customer.objects.create(
        customer_type=Customer.CustomerType.NATURAL,
        identification_type=Customer.IdentificationType.OTHER,
        identification_number="PASS-OTHER-BRANCH",
        first_name="Fuera",
        last_name="De alcance",
        status=Customer.Status.ACTIVE,
        assigned_branch=verification_context["other_branch"],
    )
    client.force_login(verification_context["manager"])

    response = client.post(
        reverse("customers_internal:identity_review", kwargs={"pk": outsider.pk}),
        {"method": CustomerIdentityVerification.Method.IN_PERSON_DOCUMENT},
    )

    assert response.status_code == 404
    assert not CustomerIdentityVerification.objects.filter(customer=outsider).exists()


@pytest.mark.django_db
def test_verified_badge_is_shown_during_staff_appointment_attention(client, verification_context):
    customer = verification_context["customer"]
    review_customer_identity(
        actor=verification_context["manager"],
        customer=customer,
        method=CustomerIdentityVerification.Method.IN_PERSON_DOCUMENT,
    )
    appointment_type = AppointmentType.objects.create(code="verified-visit", name="Visita comercial")
    start = timezone.now() + timedelta(days=2)
    appointment = AppointmentRequest.objects.create(
        customer=customer,
        requested_by=verification_context["user"],
        appointment_type=appointment_type,
        branch=verification_context["branch"],
        preferred_start=start,
        preferred_end=start + timedelta(minutes=30),
        created_by=verification_context["user"],
    )
    client.force_login(verification_context["manager"])

    response = client.get(reverse("appointments_internal:detail", kwargs={"pk": appointment.pk}))

    assert response.status_code == 200
    assert b"Usuario verificado" in response.content
