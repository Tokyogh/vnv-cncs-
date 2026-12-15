"""ES: Selectores de citas con ownership y alcance de sucursal.

EN: Appointment selectors enforcing ownership and branch scope.
"""

from __future__ import annotations

from django.db.models import Count, Q

from apps.accounts.scopes import scope_queryset_to_user_branches
from apps.appointments.models import AppointmentAvailability, AppointmentRequest, AppointmentType


APPOINTMENT_VIEW_PERMISSIONS = (
    "appointments.view",
    "appointments.manage",
    "appointments.approve",
)
ATTENTION_STATUS = "attention"
ATTENTION_STATUSES = (
    AppointmentRequest.Status.PENDING,
    AppointmentRequest.Status.CONTACTING,
    AppointmentRequest.Status.AWAITING_CUSTOMER,
    AppointmentRequest.Status.RESCHEDULE_PROPOSED,
)


def customer_appointments_queryset(customer):
    return (
        AppointmentRequest.objects.filter(customer=customer)
        .select_related(
            "appointment_type",
            "branch",
            "vehicle",
            "vehicle__brand",
            "vehicle__model",
            "assigned_staff",
        )
        .prefetch_related("history__actor", "contacts__contacted_by")
        .order_by("-created_at", "-pk")
    )


def staff_appointments_queryset(user, *, status="", branch_id=None, query=""):
    queryset = AppointmentRequest.objects.select_related(
        "appointment_type",
        "branch",
        "customer",
        "customer__account",
        "customer__account__contact_verification",
        "customer__identity_verification",
        "vehicle",
        "vehicle__brand",
        "vehicle__model",
        "assigned_staff",
        "confirmed_by",
    )
    queryset = scope_queryset_to_user_branches(
        queryset,
        user=user,
        permission_codes=APPOINTMENT_VIEW_PERMISSIONS,
    )
    if status == ATTENTION_STATUS:
        queryset = queryset.filter(status__in=ATTENTION_STATUSES)
    elif status:
        queryset = queryset.filter(status=status)
    if branch_id:
        queryset = queryset.filter(branch_id=branch_id)
    if query:
        queryset = queryset.filter(
            Q(customer__first_name__icontains=query)
            | Q(customer__last_name__icontains=query)
            | Q(customer__business_name__icontains=query)
            | Q(customer__email__icontains=query)
            | Q(city__icontains=query)
            | Q(province__icontains=query)
            | Q(public_id__icontains=query)
        )
    return queryset.order_by("preferred_start", "pk")


def staff_appointment_detail_queryset(user):
    return staff_appointments_queryset(user).prefetch_related("history__actor", "contacts__contacted_by")


def appointment_metrics(user):
    queryset = staff_appointments_queryset(user)
    return queryset.aggregate(
        total=Count("id"),
        pending=Count(
            "id",
            filter=Q(
                status__in=ATTENTION_STATUSES
            ),
        ),
        confirmed=Count("id", filter=Q(status=AppointmentRequest.Status.CONFIRMED)),
        completed=Count("id", filter=Q(status=AppointmentRequest.Status.COMPLETED)),
    )


def public_appointment_types_queryset():
    # ES: Un servicio activo sigue seleccionable aunque sus horarios aún no
    # estén publicados; la disponibilidad se comunica como un estado aparte.
    # EN: An active service remains selectable while schedules are unpublished;
    # availability is exposed as a separate state.
    return AppointmentType.objects.filter(is_active=True).order_by("name")


def public_appointment_branches_queryset():
    from apps.branches.models import Branch

    return (
        Branch.objects.filter(
            is_active=True,
            is_public=True,
            branch_type__in=(
                Branch.BranchType.DEALERSHIP,
                Branch.BranchType.SERVICE_CENTER,
                Branch.BranchType.OFFICE,
            ),
        )
        .order_by("city", "name")
    )


def availability_rules_queryset(*, branch=None, appointment_type=None):
    queryset = AppointmentAvailability.objects.filter(
        is_active=True,
        branch__is_active=True,
        appointment_type__is_active=True,
    ).select_related("branch", "appointment_type")
    if branch is not None:
        queryset = queryset.filter(branch=branch)
    if appointment_type is not None:
        queryset = queryset.filter(appointment_type=appointment_type)
    return queryset.order_by("weekday", "starts_at")
