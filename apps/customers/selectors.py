from __future__ import annotations

from django.db.models import Count, Q
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.scopes import accessible_branch_ids, accessible_branches_queryset, scope_queryset_to_user_branches
from apps.customers.models import Customer, CustomerNote, CustomerVehicleInterest
from apps.vehicles.models import Vehicle


CUSTOMER_PERMISSION_CODES = ("customers.view", "customers.manage")


def accessible_customer_queryset(user, *, permission_codes=CUSTOMER_PERMISSION_CODES):
    return scope_queryset_to_user_branches(
        Customer.objects.filter(is_deleted=False),
        user=user,
        permission_codes=permission_codes,
        branch_lookup="assigned_branch",
    )


def accessible_customer_branches_queryset(user, *, permission_codes=CUSTOMER_PERMISSION_CODES):
    return accessible_branches_queryset(user, permission_codes=permission_codes)


def accessible_customer_advisors_queryset(user, *, permission_codes=CUSTOMER_PERMISSION_CODES):
    queryset = User.objects.filter(is_active=True)
    branch_ids = accessible_branch_ids(user, permission_codes=permission_codes)
    if branch_ids is not None:
        if not branch_ids:
            return queryset.none()
        now = timezone.now()
        queryset = queryset.filter(
            Q(user_roles__starts_at__isnull=True) | Q(user_roles__starts_at__lte=now),
            Q(user_roles__expires_at__isnull=True) | Q(user_roles__expires_at__gt=now),
            user_roles__branch_id__in=branch_ids,
            user_roles__is_active=True,
            user_roles__role__is_active=True,
        )
    return queryset.distinct().order_by("first_name", "last_name", "username")


def accessible_customer_vehicles_queryset(user, *, permission_codes=CUSTOMER_PERMISSION_CODES):
    return (
        scope_queryset_to_user_branches(
            Vehicle.objects.filter(is_deleted=False),
            user=user,
            permission_codes=permission_codes,
        )
        .select_related("brand", "model")
        .order_by("brand__name", "model__name", "-year")
    )


def customer_list_queryset(*, user, query: str = "", status: str = "", customer_type: str = "", branch=None):
    qs = (
        accessible_customer_queryset(user)
        .select_related("assigned_branch", "assigned_branch__company", "assigned_advisor", "created_by")
        .order_by("-created_at")
    )
    if query:
        qs = qs.filter(
            Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(business_name__icontains=query)
            | Q(identification_number__icontains=query)
            | Q(email__icontains=query)
            | Q(phone__icontains=query)
            | Q(whatsapp__icontains=query)
            | Q(city__icontains=query)
            | Q(province__icontains=query)
            | Q(assigned_branch__name__icontains=query)
        )
    if status:
        qs = qs.filter(status=status)
    if customer_type:
        qs = qs.filter(customer_type=customer_type)
    if branch:
        qs = qs.filter(assigned_branch=branch)
    return qs


def customer_detail_queryset(*, user, permission_codes=CUSTOMER_PERMISSION_CODES):
    return (
        accessible_customer_queryset(user, permission_codes=permission_codes)
        .select_related("assigned_branch", "assigned_branch__company", "assigned_advisor", "created_by")
        .prefetch_related("notes__created_by", "vehicle_interests__vehicle", "vehicle_interests__vehicle__brand", "vehicle_interests__vehicle__model")
    )


def customer_metrics(*, user):
    base = accessible_customer_queryset(user)
    return {
        "total": base.count(),
        "prospect": base.filter(status=Customer.Status.PROSPECT).count(),
        "active": base.filter(status__in=[Customer.Status.ACTIVE, Customer.Status.VIP]).count(),
        "archived": base.filter(status=Customer.Status.ARCHIVED).count(),
        "with_branch": base.filter(assigned_branch__isnull=False).count(),
    }


def customer_status_distribution(*, user):
    return base_distribution(accessible_customer_queryset(user), "status")


def base_distribution(queryset, field_name):
    return queryset.values(field_name).annotate(total=Count("id")).order_by(field_name)


def customer_notes_queryset(customer: Customer):
    return CustomerNote.objects.select_related("created_by").filter(customer=customer).order_by("-created_at")


def customer_interests_queryset(customer: Customer):
    return CustomerVehicleInterest.objects.select_related("vehicle", "vehicle__brand", "vehicle__model", "created_by").filter(customer=customer).order_by("-created_at")
