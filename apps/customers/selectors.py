from __future__ import annotations

from django.db.models import Count, Q

from apps.customers.models import Customer, CustomerNote, CustomerVehicleInterest


def customer_list_queryset(*, query: str = "", status: str = "", customer_type: str = "", branch=None):
    qs = (
        Customer.objects.select_related("assigned_branch", "assigned_branch__company", "assigned_advisor", "created_by")
        .filter(is_deleted=False)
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


def customer_detail_queryset():
    return (
        Customer.objects.select_related("assigned_branch", "assigned_branch__company", "assigned_advisor", "created_by")
        .prefetch_related("notes__created_by", "vehicle_interests__vehicle", "vehicle_interests__vehicle__brand", "vehicle_interests__vehicle__model")
        .filter(is_deleted=False)
    )


def customer_metrics():
    base = Customer.objects.filter(is_deleted=False)
    return {
        "total": base.count(),
        "prospect": base.filter(status=Customer.Status.PROSPECT).count(),
        "active": base.filter(status__in=[Customer.Status.ACTIVE, Customer.Status.VIP]).count(),
        "archived": base.filter(status=Customer.Status.ARCHIVED).count(),
        "with_branch": base.filter(assigned_branch__isnull=False).count(),
    }


def customer_status_distribution():
    return base_distribution(Customer.objects.filter(is_deleted=False), "status")


def base_distribution(queryset, field_name):
    return queryset.values(field_name).annotate(total=Count("id")).order_by(field_name)


def customer_notes_queryset(customer: Customer):
    return CustomerNote.objects.select_related("created_by").filter(customer=customer).order_by("-created_at")


def customer_interests_queryset(customer: Customer):
    return CustomerVehicleInterest.objects.select_related("vehicle", "vehicle__brand", "vehicle__model", "created_by").filter(customer=customer).order_by("-created_at")
