from __future__ import annotations

from django.db.models import Q, Sum
from django.utils import timezone

from apps.invoices.models import InvoicePaymentApplication, InvoiceRecord
from apps.sales.models import SaleRecord


def invoice_list_queryset(*, query="", status="", invoice_type="", branch=None):
    qs = InvoiceRecord.objects.filter(is_deleted=False).select_related("company", "branch", "customer", "sale", "created_by", "issued_by")
    if query:
        qs = qs.filter(
            Q(number__icontains=query)
            | Q(customer_name__icontains=query)
            | Q(customer_document__icontains=query)
            | Q(customer_email__icontains=query)
            | Q(authorization_number__icontains=query)
            | Q(access_key__icontains=query)
            | Q(sale__number__icontains=query)
        )
    if status:
        qs = qs.filter(status=status)
    if invoice_type:
        qs = qs.filter(invoice_type=invoice_type)
    if branch:
        qs = qs.filter(branch=branch)
    return qs


def invoice_detail_queryset():
    return InvoiceRecord.objects.filter(is_deleted=False).select_related("company", "branch", "customer", "sale", "linked_document", "created_by", "issued_by", "voided_by").prefetch_related("lines", "payment_applications", "status_history")


def invoice_metrics():
    month_start = timezone.localdate().replace(day=1)
    active = InvoiceRecord.objects.filter(is_deleted=False)
    return {
        "draft": active.filter(status=InvoiceRecord.Status.DRAFT).count(),
        "issued": active.filter(status=InvoiceRecord.Status.ISSUED).count(),
        "partial": active.filter(status=InvoiceRecord.Status.PARTIAL).count(),
        "paid": active.filter(status=InvoiceRecord.Status.PAID).count(),
        "month_total": active.filter(issue_date__gte=month_start).aggregate(total=Sum("total"))["total"] or 0,
    }


def ready_sales_for_invoicing_queryset():
    return (
        SaleRecord.objects.filter(is_deleted=False, status__in=[SaleRecord.Status.SOLD, SaleRecord.Status.APPROVED, SaleRecord.Status.RESERVED])
        .select_related("customer", "branch", "vehicle", "advisor")
        .exclude(invoices__status__in=[InvoiceRecord.Status.DRAFT, InvoiceRecord.Status.ISSUED, InvoiceRecord.Status.PARTIAL, InvoiceRecord.Status.PAID])
        .distinct()
        .order_by("-updated_at")
    )


def invoice_payments_queryset(invoice: InvoiceRecord):
    return invoice.payment_applications.select_related("sale_payment", "applied_by")
