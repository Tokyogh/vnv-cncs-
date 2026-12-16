"""ES: Regresiones de estados, ownership, sucursal, capacidad y continuidad de citas.

EN: Regressions for appointment states, ownership, branch scope, capacity, and continuity.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import time, timedelta
from threading import Barrier

import pytest
from django.core import mail
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import close_old_connections, connection
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import ContactVerification, PermissionCode, Role, UserRole
from apps.appointments.models import AppointmentAvailability, AppointmentHistory, AppointmentRequest, AppointmentType
from apps.appointments.services import (
    assign_appointment_branch,
    cancel_customer_appointment,
    confirm_appointment,
    create_customer_appointment,
    propose_reschedule,
    register_contact_attempt,
    transition_appointment,
)
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.enterprise.models import CompanyPublicSettings
from apps.notifications.models import CustomerNotificationPreference, NotificationDelivery, NotificationMessage
from apps.notifications.services import process_external_delivery
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel


pytestmark = pytest.mark.django_db


def _permission(code):
    return PermissionCode.objects.get_or_create(
        code=code,
        defaults={"module": code.split(".")[0], "name": code},
    )[0]


def _user_with_permissions(django_user_model, username, permissions, *, branch=None):
    user = django_user_model.objects.create_user(
        username=username,
        email=f"{username}@example.invalid",
        phone="0991000000",
        password="prueba segura de citas",
    )
    role = Role.objects.create(code=f"role-{username}", name=username, level=20)
    role.permissions.set([_permission(code) for code in permissions])
    UserRole.objects.create(user=user, role=role, branch=branch)
    return user


def _future_slot(days=2, hour=10):
    local = timezone.localtime(timezone.now()) + timedelta(days=days)
    return local.replace(hour=hour, minute=0, second=0, microsecond=0)


@pytest.fixture(name="appointment_context")
def appointment_context_fixture(django_user_model):
    company = Company.objects.create(
        legal_name="VINOVA Agenda Pruebas S.A.",
        commercial_name="VINOVA Agenda",
        ruc="0999000001001",
    )
    branch_a = Branch.objects.create(company=company, name="Norte", code="agenda-norte", city="Quito")
    branch_b = Branch.objects.create(company=company, name="Sur", code="agenda-sur", city="Quito")
    client_user = _user_with_permissions(django_user_model, "appointment-client", ("portal.access",))
    customer = Customer.objects.create(
        first_name="Cliente",
        last_name="Agenda",
        email=client_user.email,
        phone=client_user.phone,
        province="Pichincha",
        city="Quito",
        status=Customer.Status.ACTIVE,
        assigned_branch=branch_a,
        account=client_user,
    )
    ContactVerification.objects.create(
        user=client_user,
        verified_email=client_user.email,
        email_verified_at=timezone.now(),
        verified_phone=client_user.phone,
        phone_verified_at=timezone.now(),
    )
    staff = _user_with_permissions(
        django_user_model,
        "appointment-staff",
        ("appointments.view", "appointments.manage", "appointments.contact", "appointments.approve"),
        branch=branch_a,
    )
    other_staff = _user_with_permissions(
        django_user_model,
        "appointment-other-staff",
        ("appointments.view", "appointments.manage", "appointments.contact", "appointments.approve"),
        branch=branch_b,
    )
    appointment_type = AppointmentType.objects.create(
        code="commercial-visit",
        name="Visita comercial",
        duration_minutes=30,
        default_capacity=1,
    )
    for weekday in range(7):
        AppointmentAvailability.objects.create(
            branch=branch_a,
            appointment_type=appointment_type,
            weekday=weekday,
            starts_at=time(8, 0),
            ends_at=time(18, 0),
            slot_minutes=30,
            capacity=1,
        )
    brand = VehicleBrand.objects.create(name="Agenda Motors")
    model = VehicleModel.objects.create(brand=brand, name="Modelo Seguro")
    vehicle = Vehicle.objects.create(
        brand=brand,
        model=model,
        branch=branch_a,
        year=2026,
        status=Vehicle.Status.AVAILABLE,
        public_slug="modelo-seguro-agenda",
        published_at=timezone.now(),
    )
    return {
        "company": company,
        "branch": branch_a,
        "other_branch": branch_b,
        "client": client_user,
        "customer": customer,
        "staff": staff,
        "other_staff": other_staff,
        "type": appointment_type,
        "vehicle": vehicle,
    }


def _request(context, *, start=None, customer=None):
    start = start or _future_slot()
    return create_customer_appointment(
        actor=context["client"],
        customer=customer or context["customer"],
        cleaned_data={
            "appointment_type": context["type"],
            "branch": context["branch"],
            "province": "Pichincha",
            "city": "Quito",
            "vehicle": None,
            "preferred_start": start,
            "customer_notes": "Deseo conocer opciones disponibles.",
        },
    )


def test_customer_request_is_pending_and_does_not_claim_confirmation(appointment_context):
    appointment = _request(appointment_context)

    assert appointment.status == AppointmentRequest.Status.PENDING
    assert appointment.confirmed_start is None
    assert AppointmentHistory.objects.filter(appointment=appointment, action="requested").exists()


def test_unverified_customer_cannot_request_appointment(appointment_context):
    verification = appointment_context["client"].contact_verification
    verification.phone_verified_at = None
    verification.save(update_fields=["phone_verified_at", "updated_at"])

    with pytest.raises(ValidationError, match="teléfono"):
        _request(appointment_context)


def test_staff_confirmation_rechecks_capacity_and_prevents_double_booking(appointment_context):
    start = _future_slot()
    first = _request(appointment_context, start=start)
    second = AppointmentRequest.objects.create(
        customer=appointment_context["customer"],
        requested_by=appointment_context["client"],
        appointment_type=appointment_context["type"],
        branch=appointment_context["branch"],
        preferred_start=start,
        preferred_end=start + timedelta(minutes=30),
        created_by=appointment_context["client"],
    )

    confirm_appointment(appointment_id=first.pk, actor=appointment_context["staff"])
    with pytest.raises(ValidationError, match="capacidad"):
        confirm_appointment(appointment_id=second.pk, actor=appointment_context["staff"])

    first.refresh_from_db()
    second.refresh_from_db()
    assert first.status == AppointmentRequest.Status.CONFIRMED
    assert second.status == AppointmentRequest.Status.PENDING


@pytest.mark.django_db(transaction=True)
def test_concurrent_confirmations_claim_last_capacity_once(appointment_context, django_user_model):
    """ES: PostgreSQL concede el último cupo a una sola confirmación concurrente.

    EN: PostgreSQL grants the final slot to only one concurrent confirmation.
    """

    if connection.vendor != "postgresql":
        pytest.skip("La carrera de capacidad de citas requiere PostgreSQL.")
    start = _future_slot()
    first = _request(appointment_context, start=start)
    second = AppointmentRequest.objects.create(
        customer=appointment_context["customer"],
        requested_by=appointment_context["client"],
        appointment_type=appointment_context["type"],
        branch=appointment_context["branch"],
        preferred_start=start,
        preferred_end=start + timedelta(minutes=30),
        created_by=appointment_context["client"],
    )
    staff_id = appointment_context["staff"].pk
    barrier = Barrier(2)

    def confirm(appointment_id):
        close_old_connections()
        try:
            actor = django_user_model.objects.get(pk=staff_id)
            barrier.wait(timeout=10)
            confirm_appointment(appointment_id=appointment_id, actor=actor)
            return "confirmed"
        except ValidationError:
            return "capacity"
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(confirm, [first.pk, second.pk]))

    first.refresh_from_db()
    second.refresh_from_db()
    assert sorted(outcomes) == ["capacity", "confirmed"]
    assert [first.status, second.status].count(AppointmentRequest.Status.CONFIRMED) == 1
    assert [first.status, second.status].count(AppointmentRequest.Status.PENDING) == 1


def test_branch_scoped_staff_cannot_view_or_manage_other_branch(client, appointment_context):
    appointment = _request(appointment_context)
    client.force_login(appointment_context["other_staff"])

    assert client.get(reverse("appointments_internal:detail", args=[appointment.pk])).status_code == 404
    with pytest.raises(PermissionDenied):
        confirm_appointment(appointment_id=appointment.pk, actor=appointment_context["other_staff"])


def test_staff_list_exposes_actionable_metrics_and_visible_create_action(client, appointment_context):
    pending = _request(appointment_context)
    confirmed_start = _future_slot(days=3)
    confirmed = AppointmentRequest.objects.create(
        customer=appointment_context["customer"],
        appointment_type=appointment_context["type"],
        branch=appointment_context["branch"],
        preferred_start=confirmed_start,
        preferred_end=confirmed_start + timedelta(minutes=30),
        status=AppointmentRequest.Status.CONFIRMED,
    )
    client.force_login(appointment_context["staff"])

    response = client.get(reverse("appointments_internal:list"), {"status": "attention"})

    assert response.status_code == 200
    assert list(response.context["appointments"]) == [pending]
    assert "Nueva solicitud" in response.content.decode()
    assert "status=attention" in response.context["metric_urls"]["pending"]
    assert "status=confirmed" in response.context["metric_urls"]["confirmed"]
    assert confirmed not in response.context["appointments"]


def test_staff_create_preselects_only_an_authorized_branch(client, appointment_context):
    staff = appointment_context["staff"]
    staff.branch = appointment_context["branch"]
    staff.save(update_fields=["branch"])
    client.force_login(staff)

    response = client.get(reverse("appointments_internal:create"))

    assert response.status_code == 200
    assert response.context["form"].initial["branch"] == appointment_context["branch"]
    assert list(response.context["form"].fields["branch"].queryset) == [appointment_context["branch"]]


def test_global_staff_can_choose_multiple_branches_without_untrusted_default(
    client,
    django_user_model,
    appointment_context,
):
    global_staff = _user_with_permissions(
        django_user_model,
        "appointment-global-create",
        ("appointments.manage",),
    )
    global_staff.branch = appointment_context["other_branch"]
    global_staff.save(update_fields=["branch"])
    client.force_login(global_staff)

    response = client.get(reverse("appointments_internal:create"))

    assert response.status_code == 200
    branch_ids = set(response.context["form"].fields["branch"].queryset.values_list("pk", flat=True))
    assert branch_ids == {appointment_context["branch"].pk, appointment_context["other_branch"].pk}
    assert response.context["form"].initial["branch"] == appointment_context["other_branch"]


def test_branchless_request_requires_global_assignment_before_confirmation(
    client,
    django_user_model,
    appointment_context,
):
    global_staff = _user_with_permissions(
        django_user_model,
        "appointment-global-staff",
        ("appointments.view", "appointments.manage", "appointments.approve"),
    )
    start = _future_slot()
    appointment = create_customer_appointment(
        actor=appointment_context["client"],
        customer=appointment_context["customer"],
        cleaned_data={
            "appointment_type": appointment_context["type"],
            "branch": None,
            "province": "Pichincha",
            "city": "Quito",
            "vehicle": None,
            "preferred_start": start,
            "customer_notes": "Aún no conozco la sede adecuada.",
        },
    )

    assert appointment.branch is None
    assert appointment.province == "Pichincha"
    assert appointment.city == "Quito"
    client.force_login(appointment_context["staff"])
    assert client.get(reverse("appointments_internal:detail", args=[appointment.pk])).status_code == 404
    with pytest.raises(PermissionDenied):
        assign_appointment_branch(
            appointment_id=appointment.pk,
            actor=appointment_context["staff"],
            branch=appointment_context["branch"],
        )
    with pytest.raises(ValidationError, match="sucursal acordada"):
        confirm_appointment(appointment_id=appointment.pk, actor=global_staff)

    assign_appointment_branch(
        appointment_id=appointment.pk,
        actor=global_staff,
        branch=appointment_context["branch"],
        note="Sede acordada con el cliente.",
    )
    appointment.refresh_from_db()
    assert appointment.branch == appointment_context["branch"]
    assert AppointmentHistory.objects.filter(appointment=appointment, action="branch_assigned").exists()

    client.force_login(appointment_context["staff"])
    response = client.get(reverse("appointments_internal:detail", args=[appointment.pk]))
    assert response.status_code == 200
    confirm_appointment(appointment_id=appointment.pk, actor=appointment_context["staff"])
    appointment.refresh_from_db()
    assert appointment.status == AppointmentRequest.Status.CONFIRMED


def test_customer_ownership_blocks_horizontal_actions(django_user_model, appointment_context):
    appointment = _request(appointment_context)
    stranger = _user_with_permissions(django_user_model, "appointment-stranger", ("portal.access",))

    with pytest.raises(PermissionDenied):
        cancel_customer_appointment(appointment_id=appointment.pk, actor=stranger, reason="No corresponde")


def test_contact_and_explicit_state_machine_reject_arbitrary_transition(appointment_context):
    appointment = _request(appointment_context)
    register_contact_attempt(
        appointment_id=appointment.pk,
        actor=appointment_context["staff"],
        channel="phone",
        outcome="reached",
        note="Cliente contactado.",
    )
    appointment.refresh_from_db()
    assert appointment.status == AppointmentRequest.Status.CONTACTING

    with pytest.raises(ValidationError, match="no está permitida"):
        transition_appointment(
            appointment_id=appointment.pk,
            actor=appointment_context["staff"],
            new_status=AppointmentRequest.Status.NO_SHOW,
        )


def test_reschedule_requires_customer_acceptance_and_revalidates_slot(appointment_context):
    appointment = _request(appointment_context)
    proposed = _future_slot(days=3, hour=11)
    propose_reschedule(
        appointment_id=appointment.pk,
        actor=appointment_context["staff"],
        starts_at=proposed,
        note="Horario alternativo.",
    )
    appointment.refresh_from_db()
    assert appointment.status == AppointmentRequest.Status.RESCHEDULE_PROPOSED
    assert appointment.confirmed_start is None

    confirm_appointment(
        appointment_id=appointment.pk,
        actor=appointment_context["client"],
        customer_acceptance=True,
    )
    appointment.refresh_from_db()
    assert appointment.status == AppointmentRequest.Status.CONFIRMED
    assert appointment.confirmed_start == proposed
    assert appointment.confirmed_by == appointment_context["staff"]


def test_request_notifications_are_idempotent(appointment_context, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        appointment = _request(appointment_context)

    assert NotificationMessage.objects.filter(dedup_key__startswith=f"appointment:{appointment.pk}:").count() == 1
    assert NotificationMessage.objects.filter(dedup_key__startswith=f"appointment-staff:{appointment.pk}:").count() == 1


@pytest.mark.django_db
def test_appointment_cycle_uses_controlled_qa_email_without_claiming_delivery(
    appointment_context,
    django_capture_on_commit_callbacks,
    settings,
):
    """ES: Recorre eventos reales con correo locmem; no simula contacto humano.

    EN: Traverses real events with locmem email; it does not simulate human contact.
    """

    settings.VINOVA_NOTIFICATION_EMAIL_PROVIDER = "django"
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    preference, _ = CustomerNotificationPreference.objects.get_or_create(customer=appointment_context["customer"])
    preference.email_enabled = True
    preference.save(update_fields=["email_enabled", "updated_at"])

    def flush_queued():
        for delivery_id in NotificationDelivery.objects.filter(
            status=NotificationDelivery.Status.QUEUED
        ).values_list("pk", flat=True):
            process_external_delivery(delivery_id=delivery_id)

    with django_capture_on_commit_callbacks(execute=True):
        appointment = _request(appointment_context)
    flush_queued()
    with django_capture_on_commit_callbacks(execute=True):
        confirm_appointment(appointment_id=appointment.pk, actor=appointment_context["staff"])
    flush_queued()
    proposed = _future_slot(days=3, hour=11)
    with django_capture_on_commit_callbacks(execute=True):
        propose_reschedule(
            appointment_id=appointment.pk,
            actor=appointment_context["staff"],
            starts_at=proposed,
            note="Horario alternativo QA.",
        )
    flush_queued()
    with django_capture_on_commit_callbacks(execute=True):
        confirm_appointment(
            appointment_id=appointment.pk,
            actor=appointment_context["client"],
            customer_acceptance=True,
        )
    flush_queued()

    deliveries = NotificationDelivery.objects.filter(
        recipient__notification__dedup_key__startswith=f"appointment:{appointment.pk}:"
    ).order_by("created_at")
    assert deliveries.count() == 4
    assert set(deliveries.values_list("status", flat=True)) == {NotificationDelivery.Status.ACCEPTED}
    assert all(delivery.delivered_at is None for delivery in deliveries)
    assert len(mail.outbox) == 4
    assert [message.subject for message in mail.outbox] == [
        "Solicitud de cita recibida",
        "Cita confirmada",
        "Propuesta de reprogramación",
        "Cita confirmada",
    ]
    assert all(message.to == [appointment_context["customer"].email] for message in mail.outbox)
    assert not AppointmentHistory.objects.filter(appointment=appointment, action="contact_recorded").exists()


def test_public_discovery_preserves_only_allowlisted_context(client, appointment_context):
    response = client.get(
        reverse("appointments_public:discover"),
        {
            "type": appointment_context["type"].code,
            "branch": appointment_context["branch"].pk,
            "vehicle": appointment_context["vehicle"].public_slug,
            "email": "ignored@example.invalid",
            "next": "https://evil.example/",
        },
    )

    assert response.status_code == 200
    assert "ignored@example.invalid" not in response.content.decode()
    assert "evil.example" not in response.context["login_url"]
    assert "ignored@example.invalid" not in response.context["login_url"]
    assert "vehicle%3Dmodelo-seguro-agenda" in response.context["login_url"]


def test_active_service_remains_selectable_without_published_schedule(client, appointment_context):
    unscheduled = AppointmentType.objects.create(
        code="unscheduled-service",
        name="Servicio por coordinar",
        duration_minutes=30,
    )
    AppointmentAvailability.objects.filter(appointment_type=appointment_context["type"]).update(is_active=False)
    client.force_login(appointment_context["client"])

    response = client.get(reverse("appointments_portal:create"))

    assert response.status_code == 200
    assert unscheduled in response.context["form"].fields["appointment_type"].queryset
    assert response.context["has_published_availability"] is False
    assert "No hay horarios publicados" in response.content.decode()


def test_no_active_services_exposes_explicit_empty_state(client, appointment_context):
    AppointmentType.objects.update(is_active=False)
    client.force_login(appointment_context["client"])

    response = client.get(reverse("appointments_portal:create"))

    assert response.status_code == 200
    assert response.context["has_appointment_types"] is False
    assert "No hay servicios de citas activos" in response.content.decode()
    assert "disabled" in response.content.decode()


def test_staff_is_redirected_away_from_public_appointment_discovery(client, appointment_context):
    client.force_login(appointment_context["staff"])

    response = client.get(reverse("appointments_public:discover"))

    assert response.status_code == 302
    assert response.url == reverse("appointments_internal:list")


def test_public_discovery_never_offers_disabled_registration(client, appointment_context):
    public_settings, _ = CompanyPublicSettings.objects.get_or_create(
        company=appointment_context["branch"].company,
    )
    public_settings.allow_client_registration = False
    public_settings.save(update_fields=["allow_client_registration", "updated_at"])
    response = client.get(reverse("appointments_public:discover"))
    assert response.context["registration_enabled"] is False
    assert "Crear cuenta" not in response.content.decode()

    public_settings.allow_client_registration = True
    public_settings.save(update_fields=["allow_client_registration", "updated_at"])
    response = client.get(reverse("appointments_public:discover"))
    assert response.context["registration_enabled"] is True
    assert "Crear cuenta" in response.content.decode()


def test_login_continuation_accepts_local_and_rejects_external(client, appointment_context):
    local = reverse("appointments_portal:create")
    response = client.post(
        reverse("accounts:login") + f"?next={local}",
        {"username": appointment_context["client"].email, "password": "prueba segura de citas", "next": local},
    )
    assert response.status_code == 302
    assert response.url == local

    client.logout()
    response = client.post(
        reverse("accounts:login") + "?next=https://evil.example/",
        {
            "username": appointment_context["client"].email,
            "password": "prueba segura de citas",
            "next": "https://evil.example/",
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("portal:dashboard")


# ES: Horario de atención por defecto (sede sin ventanas publicadas) y filtro de vehículos por sede.
# EN: Default business hours (branch without published windows) and per-branch vehicle filtering.
def _next_weekday_at(hour, minute=0, *, weekday=None, min_days=2):
    local = timezone.localtime(timezone.now()) + timedelta(days=min_days)
    while (weekday is None and local.weekday() > 4) or (weekday is not None and local.weekday() != weekday):
        local += timedelta(days=1)
    return local.replace(hour=hour, minute=minute, second=0, microsecond=0)


def _portal_payload(context, start, *, branch=None, vehicle=None):
    return {
        "appointment_type": context["type"].pk,
        "province": "Pichincha",
        "city": "Quito",
        "branch": (branch or context["other_branch"]).pk,
        "vehicle": vehicle.pk if vehicle else "",
        "preferred_start": start.strftime("%Y-%m-%dT%H:%M"),
        "customer_notes": "Quiero conocer el vehículo.",
    }


def test_customer_request_outside_default_hours_is_rejected(client, appointment_context):
    client.force_login(appointment_context["client"])
    response = client.post(
        reverse("appointments_portal:create"),
        _portal_payload(appointment_context, _next_weekday_at(0, 0)),
    )

    assert response.status_code == 200
    assert "Esta sede atiende lunes a viernes de 7:00 a 18:00" in " ".join(response.context["form"].errors["preferred_start"])
    assert not AppointmentRequest.objects.filter(customer=appointment_context["customer"]).exists()


def test_customer_request_inside_default_hours_is_accepted(client, appointment_context):
    client.force_login(appointment_context["client"])
    response = client.post(
        reverse("appointments_portal:create"),
        _portal_payload(appointment_context, _next_weekday_at(10, 0)),
    )

    assert response.status_code == 302
    appointment = AppointmentRequest.objects.get(customer=appointment_context["customer"])
    assert appointment.branch == appointment_context["other_branch"]


def test_customer_request_on_weekend_without_windows_is_rejected(client, appointment_context):
    client.force_login(appointment_context["client"])
    response = client.post(
        reverse("appointments_portal:create"),
        _portal_payload(appointment_context, _next_weekday_at(10, 0, weekday=5)),
    )

    assert response.status_code == 200
    assert "preferred_start" in response.context["form"].errors


def test_vehicle_options_carry_branch_and_other_branch_vehicle_is_rejected(client, appointment_context):
    client.force_login(appointment_context["client"])
    page = client.get(reverse("appointments_portal:create")).content.decode()
    assert f'data-branch="{appointment_context["branch"].pk}"' in page
    assert "data-vehicle-branch-filter" in page
    assert "data-branch-hours" in page

    response = client.post(
        reverse("appointments_portal:create"),
        _portal_payload(appointment_context, _next_weekday_at(10, 0), vehicle=appointment_context["vehicle"]),
    )
    assert response.status_code == 200
    assert "El vehículo pertenece a otra sucursal." in response.context["form"].errors["vehicle"]


def _other_branch_request(context):
    return create_customer_appointment(
        actor=context["client"],
        customer=context["customer"],
        cleaned_data={
            "appointment_type": context["type"],
            "branch": context["other_branch"],
            "province": "Pichincha",
            "city": "Quito",
            "vehicle": None,
            "preferred_start": _next_weekday_at(9, 0),
            "customer_notes": "",
        },
    )


def test_staff_proposal_inside_default_hours_is_saved(client, appointment_context):
    appointment = _other_branch_request(appointment_context)
    client.force_login(appointment_context["other_staff"])
    proposed = _next_weekday_at(11, 43, min_days=3)

    response = client.post(
        reverse("appointments_internal:reschedule", args=[appointment.pk]),
        {"starts_at": proposed.strftime("%Y-%m-%dT%H:%M"), "note": "Propuesta"},
    )

    assert response.status_code == 302
    appointment.refresh_from_db()
    assert appointment.status == AppointmentRequest.Status.RESCHEDULE_PROPOSED
    assert timezone.localtime(appointment.proposed_start).strftime("%H:%M") == "11:43"


def test_staff_proposal_outside_default_hours_explains_branch_hours(appointment_context):
    appointment = _other_branch_request(appointment_context)

    with pytest.raises(ValidationError, match="Esta sede atiende lunes a viernes de 7:00 a 18:00"):
        propose_reschedule(
            appointment_id=appointment.pk,
            actor=appointment_context["other_staff"],
            starts_at=_next_weekday_at(19, 0, min_days=3),
        )
    appointment.refresh_from_db()
    assert appointment.status == AppointmentRequest.Status.PENDING


def test_confirmation_uses_default_hours_when_branch_has_no_windows(appointment_context):
    appointment = _other_branch_request(appointment_context)

    confirmed = confirm_appointment(appointment_id=appointment.pk, actor=appointment_context["other_staff"])

    assert confirmed.status == AppointmentRequest.Status.CONFIRMED

