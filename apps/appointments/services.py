"""ES: Servicios transaccionales de citas, disponibilidad, transiciones y avisos.

EN: Transactional services for appointments, availability, transitions, and notices.
"""

from __future__ import annotations

from datetime import timedelta

from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils import timezone

from apps.accounts.contact_verification import contact_status
from apps.accounts.scopes import has_global_permission
from apps.appointments.models import (
    AppointmentAvailability,
    AppointmentContact,
    AppointmentHistory,
    AppointmentRequest,
)
from apps.audit.services import audit_log
from apps.common.db_locks import acquire_transaction_advisory_lock
from apps.customers.models import Customer
from apps.notifications.models import NotificationDelivery, NotificationMessage, NotificationRecipient
from apps.notifications.services import schedule_customer_event_notification


ACTIVE_REQUEST_STATUSES = (
    AppointmentRequest.Status.PENDING,
    AppointmentRequest.Status.CONTACTING,
    AppointmentRequest.Status.AWAITING_CUSTOMER,
    AppointmentRequest.Status.CONFIRMED,
    AppointmentRequest.Status.RESCHEDULE_PROPOSED,
)
CAPACITY_HOLDING_STATUSES = (
    AppointmentRequest.Status.CONFIRMED,
    AppointmentRequest.Status.RESCHEDULE_PROPOSED,
)

STAFF_TRANSITIONS = {
    AppointmentRequest.Status.PENDING: {
        AppointmentRequest.Status.CONTACTING,
        AppointmentRequest.Status.CONFIRMED,
        AppointmentRequest.Status.REJECTED,
        AppointmentRequest.Status.CANCELLED,
        AppointmentRequest.Status.RESCHEDULE_PROPOSED,
    },
    AppointmentRequest.Status.CONTACTING: {
        AppointmentRequest.Status.AWAITING_CUSTOMER,
        AppointmentRequest.Status.CONFIRMED,
        AppointmentRequest.Status.REJECTED,
        AppointmentRequest.Status.CANCELLED,
        AppointmentRequest.Status.RESCHEDULE_PROPOSED,
    },
    AppointmentRequest.Status.AWAITING_CUSTOMER: {
        AppointmentRequest.Status.CONTACTING,
        AppointmentRequest.Status.CONFIRMED,
        AppointmentRequest.Status.REJECTED,
        AppointmentRequest.Status.CANCELLED,
        AppointmentRequest.Status.RESCHEDULE_PROPOSED,
    },
    AppointmentRequest.Status.RESCHEDULE_PROPOSED: {
        AppointmentRequest.Status.CONFIRMED,
        AppointmentRequest.Status.AWAITING_CUSTOMER,
        AppointmentRequest.Status.CANCELLED,
    },
    AppointmentRequest.Status.CONFIRMED: {
        AppointmentRequest.Status.CANCELLED,
        AppointmentRequest.Status.RESCHEDULE_PROPOSED,
        AppointmentRequest.Status.COMPLETED,
        AppointmentRequest.Status.NO_SHOW,
    },
}


def _snapshot(appointment: AppointmentRequest) -> dict:
    return {
        "status": appointment.status,
        "branch_id": appointment.branch_id,
        "province": appointment.province,
        "city": appointment.city,
        "appointment_type_id": appointment.appointment_type_id,
        "vehicle_id": appointment.vehicle_id,
        "assigned_staff_id": appointment.assigned_staff_id,
        "preferred_start": appointment.preferred_start.isoformat() if appointment.preferred_start else None,
        "proposed_start": appointment.proposed_start.isoformat() if appointment.proposed_start else None,
        "confirmed_start": appointment.confirmed_start.isoformat() if appointment.confirmed_start else None,
        "version": appointment.version,
    }


def _history(*, appointment, action, actor, previous_status="", note=""):
    return AppointmentHistory.objects.create(
        appointment=appointment,
        action=action,
        previous_status=previous_status,
        new_status=appointment.status,
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        note=(note or "")[:500],
        snapshot=_snapshot(appointment),
    )


def _require_staff(*, actor, permission_code: str, branch) -> None:
    allowed = bool(
        actor
        and actor.is_active
        and (
            has_global_permission(actor, permission_code)
            if branch is None
            else actor.has_perm_code(permission_code, branch)
        )
    )
    if not allowed:
        raise PermissionDenied("No tienes permiso para gestionar citas de esta sucursal.")


def _require_customer_owner(*, actor, appointment: AppointmentRequest) -> None:
    if not actor or not actor.is_active or appointment.customer.account_id != actor.pk:
        raise PermissionDenied("La cita no pertenece a tu cuenta.")


def validate_customer_eligibility(*, user, customer: Customer) -> None:
    """ES: Aplica requisitos mínimos sin afirmar identidad legal oficial.

    EN: Applies minimum requirements without claiming official legal identity.
    """

    if not user.is_active or customer.account_id != user.pk or customer.is_deleted:
        raise PermissionDenied("La cuenta de cliente no está activa o vinculada correctamente.")
    if customer.status not in (Customer.Status.ACTIVE, Customer.Status.VIP):
        raise PermissionDenied("El expediente de cliente no está habilitado para solicitar citas.")
    status = contact_status(user)
    if not status["email_verified"]:
        raise ValidationError("Confirma tu correo antes de solicitar una cita.")
    require_phone = bool(getattr(settings, "VINOVA_APPOINTMENTS_REQUIRE_PHONE_VERIFICATION", True))
    if require_phone and not status["phone_verified"]:
        raise ValidationError("Confirma tu teléfono antes de solicitar una cita.")
    if not (customer.email or customer.phone or customer.whatsapp):
        raise ValidationError("Completa al menos un medio de contacto.")


def _enforce_request_limits(*, customer, appointment_type, branch, preferred_start):
    active_limit = max(1, min(20, int(getattr(settings, "VINOVA_APPOINTMENTS_MAX_ACTIVE_PER_CUSTOMER", 3))))
    if AppointmentRequest.objects.filter(customer=customer, status__in=ACTIVE_REQUEST_STATUSES).count() >= active_limit:
        raise ValidationError("Ya alcanzaste el límite de solicitudes activas.")
    hours = max(1, min(168, int(getattr(settings, "VINOVA_APPOINTMENTS_DUPLICATE_WINDOW_HOURS", 24))))
    window = timedelta(hours=hours)
    duplicate = AppointmentRequest.objects.filter(
        customer=customer,
        appointment_type=appointment_type,
        branch=branch,
        status__in=ACTIVE_REQUEST_STATUSES,
        preferred_start__gte=preferred_start - window,
        preferred_start__lte=preferred_start + window,
    ).exists()
    if duplicate:
        raise ValidationError("Ya existe una solicitud activa similar en ese horario.")


def _appointment_end(*, appointment_type, starts_at):
    return starts_at + timedelta(minutes=appointment_type.duration_minutes)


def _notify_customer(*, appointment, event: str, title: str, body: str, actor=None):
    schedule_customer_event_notification(
        customer=appointment.customer,
        title=title,
        body=body,
        message_type=NotificationMessage.MessageType.SYSTEM,
        dedup_key=f"appointment:{appointment.pk}:v{appointment.version}:{event}",
        actor=actor,
        branch=appointment.branch,
        related_vehicle=appointment.vehicle,
        external_channels=(NotificationDelivery.Channel.EMAIL,),
    )


def _eligible_staff(*, appointment, permission_code="appointments.view"):
    from django.contrib.auth import get_user_model

    User = get_user_model()
    return User.objects.filter(
        is_active=True,
    ).filter(
        Q(is_superuser=True)
        | Q(
            user_roles__is_active=True,
            user_roles__role__is_active=True,
            user_roles__role__permissions__code=permission_code,
        )
        & (Q(user_roles__branch__isnull=True) | Q(user_roles__branch=appointment.branch))
    ).distinct()


def _notify_staff(*, appointment, event: str, title: str, body: str):
    """ES: Crea avisos internos idempotentes para personal con alcance vigente.

    EN: Creates idempotent internal notices for currently scoped staff.
    """

    key = f"appointment-staff:{appointment.pk}:v{appointment.version}:{event}"
    try:
        message, created = NotificationMessage.objects.get_or_create(
            dedup_key=key,
            defaults={
                "title": title[:180],
                "body": body,
                "message_type": NotificationMessage.MessageType.SYSTEM,
                "priority": NotificationMessage.Priority.NORMAL,
                "status": NotificationMessage.Status.SENT,
                "branch": appointment.branch,
                "related_customer": appointment.customer,
                "related_vehicle": appointment.vehicle,
            },
        )
    except IntegrityError:
        return
    if not created:
        return
    recipients = [
        NotificationRecipient(
            notification=message,
            recipient_type=NotificationRecipient.RecipientType.USER,
            user=user,
            display_name_snapshot=user.get_full_name() or user.username,
            email_snapshot=user.email or "",
        )
        for user in _eligible_staff(appointment=appointment)
    ]
    NotificationRecipient.objects.bulk_create(recipients, ignore_conflicts=True)


@transaction.atomic
def create_customer_appointment(*, actor, customer, cleaned_data: dict) -> AppointmentRequest:
    customer = Customer.objects.select_for_update().get(pk=customer.pk, account=actor, is_deleted=False)
    validate_customer_eligibility(user=actor, customer=customer)
    appointment_type = cleaned_data["appointment_type"]
    branch = cleaned_data["branch"]
    preferred_start = cleaned_data["preferred_start"]
    _enforce_request_limits(
        customer=customer,
        appointment_type=appointment_type,
        branch=branch,
        preferred_start=preferred_start,
    )
    appointment = AppointmentRequest(
        customer=customer,
        requested_by=actor,
        appointment_type=appointment_type,
        branch=branch,
        province=cleaned_data.get("province", "").strip() or customer.province,
        city=cleaned_data.get("city", "").strip() or customer.city,
        vehicle=cleaned_data.get("vehicle"),
        preferred_start=preferred_start,
        preferred_end=_appointment_end(appointment_type=appointment_type, starts_at=preferred_start),
        customer_notes=cleaned_data.get("customer_notes", ""),
        source=AppointmentRequest.Source.PORTAL,
        created_by=actor,
    )
    appointment.full_clean()
    appointment.save()
    _history(appointment=appointment, action="requested", actor=actor)
    audit_log(
        user=actor,
        action="appointments.request.create",
        target=appointment,
        customer=customer,
        branch=branch,
        after=_snapshot(appointment),
    )
    transaction.on_commit(
        lambda: _notify_staff(
            appointment=appointment,
            event="requested",
            title="Nueva solicitud de cita",
            body="Existe una solicitud pendiente de revisión y confirmación humana.",
        ),
        robust=True,
    )
    _notify_customer(
        appointment=appointment,
        event="requested",
        title="Solicitud de cita recibida",
        body="Recibimos tu solicitud. Aún está pendiente de confirmación por el equipo.",
        actor=actor,
    )
    return appointment


@transaction.atomic
def create_staff_appointment(*, actor, cleaned_data: dict) -> AppointmentRequest:
    branch = cleaned_data["branch"]
    _require_staff(actor=actor, permission_code="appointments.manage", branch=branch)
    customer = Customer.objects.select_for_update().get(pk=cleaned_data["customer"].pk, is_deleted=False)
    appointment_type = cleaned_data["appointment_type"]
    preferred_start = cleaned_data["preferred_start"]
    _enforce_request_limits(
        customer=customer,
        appointment_type=appointment_type,
        branch=branch,
        preferred_start=preferred_start,
    )
    appointment = AppointmentRequest(
        customer=customer,
        requested_by=customer.account,
        appointment_type=appointment_type,
        branch=branch,
        province=cleaned_data.get("province", "").strip() or customer.province,
        city=cleaned_data.get("city", "").strip() or customer.city,
        vehicle=cleaned_data.get("vehicle"),
        assigned_staff=cleaned_data.get("assigned_staff") or actor,
        preferred_start=preferred_start,
        preferred_end=_appointment_end(appointment_type=appointment_type, starts_at=preferred_start),
        customer_notes=cleaned_data.get("customer_notes", ""),
        source=cleaned_data.get("source") or AppointmentRequest.Source.INTERNAL,
        created_by=actor,
    )
    appointment.full_clean()
    appointment.save()
    _history(appointment=appointment, action="created_by_staff", actor=actor)
    audit_log(
        user=actor,
        action="appointments.staff_create",
        target=appointment,
        customer=customer,
        branch=branch,
        after=_snapshot(appointment),
    )
    _notify_customer(
        appointment=appointment,
        event="staff-created",
        title="Solicitud de cita registrada",
        body="El equipo registró una solicitud. Aún está pendiente de confirmación.",
        actor=actor,
    )
    return appointment


def _local_interval(starts_at, ends_at):
    local_start = timezone.localtime(starts_at)
    local_end = timezone.localtime(ends_at)
    if local_start.date() != local_end.date():
        raise ValidationError("La cita debe iniciar y finalizar el mismo día.")
    return local_start, local_end


def _matching_availability(*, appointment, starts_at, ends_at):
    if appointment.branch_id is None:
        raise ValidationError("Define la sucursal acordada antes de validar disponibilidad.")
    local_start, local_end = _local_interval(starts_at, ends_at)
    rules = AppointmentAvailability.objects.select_for_update().filter(
        branch=appointment.branch,
        appointment_type=appointment.appointment_type,
        weekday=local_start.weekday(),
        starts_at__lte=local_start.time().replace(tzinfo=None),
        ends_at__gte=local_end.time().replace(tzinfo=None),
        is_active=True,
    )
    for rule in rules.order_by("starts_at", "pk"):
        window_start = timezone.datetime.combine(local_start.date(), rule.starts_at)
        elapsed = int((local_start.replace(tzinfo=None) - window_start).total_seconds() // 60)
        if elapsed >= 0 and elapsed % rule.slot_minutes == 0:
            return rule
    raise ValidationError("El horario no pertenece a una ventana de disponibilidad activa.")


def _lock_slot(*, appointment, starts_at, ends_at):
    local_day = timezone.localtime(starts_at).date().isoformat()
    key = f"{appointment.branch_id}:{appointment.appointment_type_id}:{local_day}"
    acquire_transaction_advisory_lock(namespace="appointment-capacity", value=key)
    rule = _matching_availability(appointment=appointment, starts_at=starts_at, ends_at=ends_at)
    occupied = (
        AppointmentRequest.objects.select_for_update()
        .filter(
            branch=appointment.branch,
            appointment_type=appointment.appointment_type,
            status__in=CAPACITY_HOLDING_STATUSES,
            confirmed_start__lt=ends_at,
            confirmed_end__gt=starts_at,
        )
        .exclude(pk=appointment.pk)
        .count()
    )
    if occupied >= rule.capacity:
        raise ValidationError("El horario ya no tiene capacidad disponible.")
    return rule


@transaction.atomic
def confirm_appointment(*, appointment_id: int, actor, use_proposal=False, customer_acceptance=False):
    appointment = AppointmentRequest.objects.select_for_update(of=("self",)).select_related(
        "appointment_type", "branch", "customer", "vehicle", "assigned_staff"
    ).get(pk=appointment_id)
    if appointment.branch_id is None:
        raise ValidationError("Define la sucursal acordada antes de confirmar la cita.")
    if customer_acceptance:
        _require_customer_owner(actor=actor, appointment=appointment)
        if appointment.status != AppointmentRequest.Status.RESCHEDULE_PROPOSED:
            raise ValidationError("No existe una propuesta pendiente de aceptación.")
        use_proposal = True
    else:
        _require_staff(actor=actor, permission_code="appointments.approve", branch=appointment.branch)
        if AppointmentRequest.Status.CONFIRMED not in STAFF_TRANSITIONS.get(appointment.status, set()):
            raise ValidationError("La solicitud no puede confirmarse desde su estado actual.")
    starts_at = appointment.proposed_start if use_proposal else appointment.preferred_start
    ends_at = appointment.proposed_end if use_proposal else appointment.preferred_end
    if not starts_at or not ends_at:
        raise ValidationError("La cita no tiene un horario válido para confirmar.")
    _lock_slot(appointment=appointment, starts_at=starts_at, ends_at=ends_at)
    previous = appointment.status
    appointment.status = AppointmentRequest.Status.CONFIRMED
    appointment.confirmed_start = starts_at
    appointment.confirmed_end = ends_at
    appointment.confirmed_at = timezone.now()
    appointment.confirmed_by = appointment.assigned_staff if customer_acceptance else actor
    if appointment.assigned_staff_id is None:
        appointment.assigned_staff = actor if not customer_acceptance else None
    appointment.proposed_start = None
    appointment.proposed_end = None
    appointment.version += 1
    appointment.full_clean()
    appointment.save()
    _history(
        appointment=appointment,
        action="proposal_accepted" if customer_acceptance else "confirmed_by_staff",
        actor=actor,
        previous_status=previous,
    )
    audit_log(
        user=actor,
        action="appointments.confirmed",
        target=appointment,
        customer=appointment.customer,
        branch=appointment.branch,
        before={"status": previous},
        after=_snapshot(appointment),
    )
    _notify_customer(
        appointment=appointment,
        event="confirmed",
        title="Cita confirmada",
        body="Tu cita fue confirmada. Consulta el horario y la sucursal en Mis citas.",
        actor=actor,
    )
    return appointment


@transaction.atomic
def propose_reschedule(*, appointment_id: int, actor, starts_at, note=""):
    appointment = AppointmentRequest.objects.select_for_update(of=("self",)).select_related(
        "appointment_type", "branch", "customer", "vehicle"
    ).get(pk=appointment_id)
    if appointment.branch_id is None:
        raise ValidationError("Define la sucursal acordada antes de proponer un horario.")
    _require_staff(actor=actor, permission_code="appointments.manage", branch=appointment.branch)
    if AppointmentRequest.Status.RESCHEDULE_PROPOSED not in STAFF_TRANSITIONS.get(appointment.status, set()):
        raise ValidationError("No se puede proponer una reprogramación desde el estado actual.")
    ends_at = _appointment_end(appointment_type=appointment.appointment_type, starts_at=starts_at)
    _matching_availability(appointment=appointment, starts_at=starts_at, ends_at=ends_at)
    previous = appointment.status
    appointment.status = AppointmentRequest.Status.RESCHEDULE_PROPOSED
    appointment.proposed_start = starts_at
    appointment.proposed_end = ends_at
    appointment.staff_response = (note or "")[:2000]
    appointment.assigned_staff = appointment.assigned_staff or actor
    appointment.version += 1
    appointment.full_clean()
    appointment.save()
    _history(
        appointment=appointment,
        action="reschedule_proposed",
        actor=actor,
        previous_status=previous,
        note=note,
    )
    audit_log(
        user=actor,
        action="appointments.reschedule.proposed",
        target=appointment,
        customer=appointment.customer,
        branch=appointment.branch,
        before={"status": previous},
        after=_snapshot(appointment),
    )
    _notify_customer(
        appointment=appointment,
        event="reschedule-proposed",
        title="Propuesta de reprogramación",
        body="El equipo propuso un horario alternativo. Puedes aceptarlo o rechazarlo desde Mis citas.",
        actor=actor,
    )
    return appointment


@transaction.atomic
def assign_appointment_branch(*, appointment_id: int, actor, branch, note=""):
    """ES: Acuerda la sede sin inferirla desde la residencia del cliente.

    EN: Assigns the agreed venue without inferring it from customer residence.
    """

    appointment = AppointmentRequest.objects.select_for_update(of=("self",)).select_related(
        "branch", "customer", "vehicle"
    ).get(pk=appointment_id)
    _require_staff(
        actor=actor,
        permission_code="appointments.manage",
        branch=appointment.branch,
    )
    _require_staff(actor=actor, permission_code="appointments.manage", branch=branch)
    if appointment.is_terminal:
        raise ValidationError("No puedes reasignar una solicitud cerrada.")
    if appointment.status == AppointmentRequest.Status.CONFIRMED:
        raise ValidationError("Una cita confirmada requiere reprogramación controlada para cambiar de sede.")
    if appointment.vehicle_id and appointment.vehicle.branch_id not in (None, branch.pk):
        raise ValidationError("El vehículo seleccionado pertenece a otra sucursal.")
    previous_branch_id = appointment.branch_id
    appointment.branch = branch
    appointment.assigned_staff = appointment.assigned_staff or actor
    appointment.version += 1
    appointment.full_clean()
    appointment.save(update_fields=["branch", "assigned_staff", "version", "updated_at"])
    _history(
        appointment=appointment,
        action="branch_assigned",
        actor=actor,
        previous_status=appointment.status,
        note=note,
    )
    audit_log(
        user=actor,
        action="appointments.branch.assigned",
        target=appointment,
        customer=appointment.customer,
        branch=branch,
        before={"branch_id": previous_branch_id},
        after={"branch_id": branch.pk, "version": appointment.version},
    )
    _notify_customer(
        appointment=appointment,
        event="branch-assigned",
        title="Sucursal definida para tu solicitud",
        body="El equipo registró la sucursal acordada. La cita aún requiere confirmación.",
        actor=actor,
    )
    return appointment


@transaction.atomic
def reject_reschedule(*, appointment_id: int, actor, note=""):
    appointment = AppointmentRequest.objects.select_for_update(of=("self",)).select_related("customer", "branch").get(pk=appointment_id)
    _require_customer_owner(actor=actor, appointment=appointment)
    if appointment.status != AppointmentRequest.Status.RESCHEDULE_PROPOSED:
        raise ValidationError("No existe una propuesta pendiente de respuesta.")
    previous = appointment.status
    appointment.status = (
        AppointmentRequest.Status.CONFIRMED
        if appointment.confirmed_start and appointment.confirmed_end
        else AppointmentRequest.Status.AWAITING_CUSTOMER
    )
    appointment.proposed_start = None
    appointment.proposed_end = None
    appointment.customer_notes = "\n".join(filter(None, [appointment.customer_notes, note]))[:4000]
    appointment.version += 1
    appointment.save()
    _history(
        appointment=appointment,
        action="reschedule_rejected",
        actor=actor,
        previous_status=previous,
        note=note,
    )
    audit_log(
        user=actor,
        action="appointments.reschedule.rejected",
        target=appointment,
        customer=appointment.customer,
        branch=appointment.branch,
        before={"status": previous},
        after=_snapshot(appointment),
    )
    transaction.on_commit(
        lambda: _notify_staff(
            appointment=appointment,
            event="reschedule-rejected",
            title="Propuesta de cita rechazada",
            body="El cliente rechazó el horario alternativo y requiere seguimiento.",
        ),
        robust=True,
    )
    return appointment


@transaction.atomic
def transition_appointment(*, appointment_id: int, actor, new_status: str, note=""):
    appointment = AppointmentRequest.objects.select_for_update(of=("self",)).select_related(
        "branch", "customer", "vehicle"
    ).get(
        pk=appointment_id
    )
    _require_staff(actor=actor, permission_code="appointments.manage", branch=appointment.branch)
    if new_status == AppointmentRequest.Status.CONFIRMED:
        raise ValidationError("Usa la acción de confirmación para validar disponibilidad.")
    if new_status == AppointmentRequest.Status.RESCHEDULE_PROPOSED:
        raise ValidationError("Usa la acción de reprogramación con un horario explícito.")
    allowed = STAFF_TRANSITIONS.get(appointment.status, set())
    if new_status not in allowed:
        raise ValidationError("La transición de estado no está permitida.")
    if new_status in (AppointmentRequest.Status.REJECTED, AppointmentRequest.Status.CANCELLED) and not note.strip():
        raise ValidationError("Registra un motivo para cerrar la solicitud.")
    previous = appointment.status
    appointment.status = new_status
    appointment.resolution_reason = note.strip()[:300] if new_status in (
        AppointmentRequest.Status.REJECTED,
        AppointmentRequest.Status.CANCELLED,
    ) else appointment.resolution_reason
    if new_status in (
        AppointmentRequest.Status.REJECTED,
        AppointmentRequest.Status.CANCELLED,
        AppointmentRequest.Status.COMPLETED,
        AppointmentRequest.Status.NO_SHOW,
    ):
        appointment.closed_at = timezone.now()
    appointment.version += 1
    appointment.save()
    _history(
        appointment=appointment,
        action=f"status_{new_status}",
        actor=actor,
        previous_status=previous,
        note=note,
    )
    audit_log(
        user=actor,
        action=f"appointments.status.{new_status}",
        target=appointment,
        customer=appointment.customer,
        branch=appointment.branch,
        before={"status": previous},
        after=_snapshot(appointment),
    )
    _notify_customer(
        appointment=appointment,
        event=f"status-{new_status}",
        title=f"Cita: {appointment.get_status_display()}",
        body="El estado de tu solicitud cambió. Consulta el detalle en Mis citas.",
        actor=actor,
    )
    return appointment


@transaction.atomic
def cancel_customer_appointment(*, appointment_id: int, actor, reason: str):
    appointment = AppointmentRequest.objects.select_for_update(of=("self",)).select_related(
        "customer", "branch", "vehicle"
    ).get(
        pk=appointment_id
    )
    _require_customer_owner(actor=actor, appointment=appointment)
    if appointment.status not in ACTIVE_REQUEST_STATUSES:
        raise ValidationError("La solicitud ya no se puede cancelar.")
    if not reason.strip():
        raise ValidationError("Indica el motivo de cancelación.")
    previous = appointment.status
    appointment.status = AppointmentRequest.Status.CANCELLED
    appointment.resolution_reason = reason.strip()[:300]
    appointment.closed_at = timezone.now()
    appointment.version += 1
    appointment.save()
    _history(
        appointment=appointment,
        action="cancelled_by_customer",
        actor=actor,
        previous_status=previous,
        note=reason,
    )
    audit_log(
        user=actor,
        action="appointments.customer_cancelled",
        target=appointment,
        customer=appointment.customer,
        branch=appointment.branch,
        before={"status": previous},
        after=_snapshot(appointment),
    )
    transaction.on_commit(
        lambda: _notify_staff(
            appointment=appointment,
            event="customer-cancelled",
            title="Cita cancelada por el cliente",
            body="La solicitud fue cancelada desde el portal del cliente.",
        ),
        robust=True,
    )
    return appointment


@transaction.atomic
def register_contact_attempt(*, appointment_id: int, actor, channel: str, outcome: str, note=""):
    appointment = (
        AppointmentRequest.objects.select_for_update(of=("self",))
        .select_related("branch", "customer")
        .get(pk=appointment_id)
    )
    _require_staff(actor=actor, permission_code="appointments.contact", branch=appointment.branch)
    contact = AppointmentContact(
        appointment=appointment,
        channel=channel,
        outcome=outcome,
        note=(note or "")[:500],
        contacted_by=actor,
    )
    contact.full_clean()
    contact.save()
    previous = appointment.status
    appointment.status = (
        AppointmentRequest.Status.CONTACTING
        if outcome == AppointmentContact.Outcome.REACHED
        else AppointmentRequest.Status.AWAITING_CUSTOMER
    )
    appointment.contacted_at = timezone.now()
    appointment.assigned_staff = appointment.assigned_staff or actor
    appointment.version += 1
    appointment.save()
    _history(
        appointment=appointment,
        action="contact_recorded",
        actor=actor,
        previous_status=previous,
        note=note,
    )
    audit_log(
        user=actor,
        action="appointments.contact.recorded",
        target=appointment,
        customer=appointment.customer,
        branch=appointment.branch,
        after={"outcome": outcome, "channel": channel, "status": appointment.status},
    )
    _notify_customer(
        appointment=appointment,
        event="contact-recorded",
        title="Seguimiento de tu solicitud",
        body="El equipo registró una gestión de contacto sobre tu solicitud.",
        actor=actor,
    )
    return contact
