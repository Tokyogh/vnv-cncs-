from __future__ import annotations

from django.db.models import Count, Q, Sum
from django.utils import timezone

from apps.sales.models import SalePayment, SaleRecord


def sale_list_queryset(*, query: str = "", status: str = "", kind: str = "", branch=None):
    qs = (
        SaleRecord.objects.filter(is_deleted=False)
        .select_related("customer", "branch", "advisor", "vehicle", "vehicle__brand", "vehicle__model")
        .annotate(line_count=Count("lines", distinct=True))
    )
    if query:
        qs = qs.filter(
            Q(number__icontains=query)
            | Q(customer__first_name__icontains=query)
            | Q(customer__last_name__icontains=query)
            | Q(customer__business_name__icontains=query)
            | Q(customer__identification_number__icontains=query)
            | Q(vehicle__internal_code__icontains=query) | Q(vehicle__vin__icontains=query)
            | Q(vehicle__plate__icontains=query)
            | Q(vehicle__brand__name__icontains=query)
            | Q(vehicle__model__name__icontains=query)
        )
    if status:
        qs = qs.filter(status=status)
    if kind:
        qs = qs.filter(kind=kind)
    if branch:
        qs = qs.filter(branch=branch)
    return qs.order_by("-created_at")


def sale_detail_queryset():
    return (
        SaleRecord.objects.filter(is_deleted=False)
        .select_related("customer", "branch", "advisor", "created_by", "vehicle", "vehicle__brand", "vehicle__model", "vehicle__branch")
        .prefetch_related("lines__item", "payments", "status_history__changed_by")
    )


def sale_lines_queryset(sale):
    return sale.lines.select_related("item", "item__category").order_by("id")


def sale_payments_queryset(sale):
    return sale.payments.select_related("received_by").order_by("-paid_at", "-created_at")


def sale_status_history_queryset(sale):
    return sale.status_history.select_related("changed_by").order_by("-created_at")


def sales_metrics():
    current_month = timezone.now().date().replace(day=1)
    open_statuses = [SaleRecord.Status.DRAFT, SaleRecord.Status.QUOTED, SaleRecord.Status.RESERVED, SaleRecord.Status.APPROVED]
    return {
        "open": SaleRecord.objects.filter(is_deleted=False, status__in=open_statuses).count(),
        "quoted": SaleRecord.objects.filter(is_deleted=False, status=SaleRecord.Status.QUOTED).count(),
        "reserved": SaleRecord.objects.filter(is_deleted=False, status=SaleRecord.Status.RESERVED).count(),
        "sold_month": SaleRecord.objects.filter(is_deleted=False, status=SaleRecord.Status.SOLD, closed_at__date__gte=current_month).count(),
        "revenue_month": SaleRecord.objects.filter(is_deleted=False, status=SaleRecord.Status.SOLD, closed_at__date__gte=current_month).aggregate(total=Sum("total"))["total"] or 0,
        "pending_balance": SaleRecord.objects.filter(is_deleted=False, status__in=[SaleRecord.Status.RESERVED, SaleRecord.Status.APPROVED, SaleRecord.Status.SOLD]).aggregate(total=Sum("balance_due"))["total"] or 0,
        "payments_month": SalePayment.objects.filter(status=SalePayment.Status.CONFIRMED, paid_at__date__gte=current_month).aggregate(total=Sum("amount"))["total"] or 0,
    }


def sales_needing_attention_queryset():
    now = timezone.now()
    return (
        SaleRecord.objects.filter(is_deleted=False)
        .filter(Q(status=SaleRecord.Status.RESERVED, reserved_until__lt=now) | Q(status=SaleRecord.Status.QUOTED, valid_until__lt=now.date()))
        .select_related("customer", "branch", "vehicle", "vehicle__brand", "vehicle__model")
        .order_by("reserved_until", "valid_until")
    )
