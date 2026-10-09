from __future__ import annotations

from django.db.models import Prefetch, Q
from django.http import Http404
from django.shortcuts import get_object_or_404

from apps.common.search import clean_search_query
from apps.common.modules import is_module_enabled
from apps.customers.models import Customer
from apps.documents.models import PrivateDocument, ReusableAsset
from apps.invoices.models import InvoiceRecord
from apps.notifications.models import NotificationMessage, NotificationRecipient
from apps.post_sales.models import ServiceOrder
from apps.vehicles.models import CustomerVehicle, VehicleMedia, VehiclePartSpecification


def portal_customer_for_user(user) -> Customer:
    """Raíz única de ownership para todas las consultas privadas del portal."""
    customer = (
        Customer.objects.filter(account=user, is_deleted=False)
        .select_related("account", "assigned_branch", "assigned_branch__company")
        .first()
    )
    if customer is None:
        raise Http404("La cuenta no tiene un expediente de cliente activo vinculado.")
    return customer


def portal_dashboard_data(customer: Customer) -> dict:
    active_links = (
        CustomerVehicle.objects.filter(customer=customer, is_active=True)
        .select_related("vehicle", "vehicle__brand", "vehicle__model", "vehicle__branch")
        .order_by("-created_at", "-id")
    )
    data = {
        "vehicle_count": active_links.count(),
        "recent_vehicles": list(active_links[:3]),
        "document_count": portal_private_documents_queryset(customer).count(),
        "manual_count": portal_manuals_queryset(customer).count(),
        "invoice_count": portal_invoices_queryset(customer).count(),
        "unread_notification_count": portal_notifications_queryset(customer).filter(
            status=NotificationRecipient.DeliveryStatus.UNREAD
        ).count(),
    }
    if is_module_enabled("post_sales"):
        service_orders = portal_service_orders_queryset(customer)
        data["open_service_count"] = service_orders.filter(
            status__in=(ServiceOrder.Status.SCHEDULED, ServiceOrder.Status.IN_PROGRESS)
        ).count()
        data["next_service_order"] = service_orders.filter(
            status=ServiceOrder.Status.SCHEDULED, scheduled_at__isnull=False
        ).order_by("scheduled_at").first()
    return data


def portal_vehicle_links_queryset(customer: Customer, *, query: str = ""):
    public_media = VehicleMedia.objects.filter(is_public=True).select_related("resource").order_by("order", "id")
    queryset = (
        CustomerVehicle.objects.filter(customer=customer, is_active=True, vehicle__is_deleted=False)
        .select_related(
            "vehicle",
            "vehicle__brand",
            "vehicle__model",
            "vehicle__branch",
            "vehicle__branch__company",
        )
        .prefetch_related(Prefetch("vehicle__media", queryset=public_media))
        .order_by("-created_at", "-id")
    )
    text = clean_search_query(query)
    if text:
        queryset = queryset.filter(
            Q(vehicle__brand__name__icontains=text)
            | Q(vehicle__model__name__icontains=text)
            | Q(vehicle__version__icontains=text)
            | Q(vehicle__plate__istartswith=text)
        )
    return queryset


def portal_vehicle_link_detail(*, customer: Customer, link_pk: int) -> CustomerVehicle:
    public_media = VehicleMedia.objects.filter(is_public=True).select_related("resource").order_by("order", "id")
    specifications = VehiclePartSpecification.objects.select_related("image").order_by("order", "id")
    return get_object_or_404(
        CustomerVehicle.objects.filter(customer=customer, is_active=True, vehicle__is_deleted=False)
        .select_related(
            "vehicle",
            "vehicle__brand",
            "vehicle__model",
            "vehicle__branch",
            "vehicle__branch__company",
        )
        .prefetch_related(
            Prefetch("vehicle__media", queryset=public_media),
            Prefetch("vehicle__part_specs", queryset=specifications),
        ),
        pk=link_pk,
    )


def portal_service_orders_queryset(customer: Customer):
    return (
        ServiceOrder.objects.filter(
            customer=customer,
            vehicle__customer_links__customer=customer,
            vehicle__customer_links__is_active=True,
            vehicle__is_deleted=False,
        )
        .exclude(status=ServiceOrder.Status.DRAFT)
        .select_related("branch", "vehicle", "vehicle__brand", "vehicle__model", "responsible")
        .prefetch_related("lines")
        .distinct()
    )


def portal_service_order_detail(*, customer: Customer, order_pk: int) -> ServiceOrder:
    return get_object_or_404(
        portal_service_orders_queryset(customer).prefetch_related("history"),
        pk=order_pk,
    )


def portal_private_documents_queryset(customer: Customer):
    """Documents explicitly assigned to the customer or generic to a currently owned vehicle.

    A document assigned to a previous customer never follows the vehicle to its new
    owner. Customer-specific documents remain in that customer's personal record.
    """
    return (
        PrivateDocument.objects.filter(is_deleted=False, status=PrivateDocument.Status.ACTIVE)
        .filter(
            Q(customer=customer)
            | Q(
                customer__isnull=True,
                vehicle__customer_links__customer=customer,
                vehicle__customer_links__is_active=True,
                vehicle__is_deleted=False,
            )
        )
        .select_related("category", "branch", "vehicle", "vehicle__brand", "vehicle__model", "sale")
        .distinct()
        .order_by("-created_at", "-id")
    )


def portal_private_document_detail(*, customer: Customer, document_pk: int) -> PrivateDocument:
    return get_object_or_404(portal_private_documents_queryset(customer), pk=document_pk)


def portal_manuals_queryset(customer: Customer):
    active_links = CustomerVehicle.objects.filter(
        customer=customer,
        is_active=True,
        vehicle__is_deleted=False,
    ).select_related("vehicle")
    model_scope = Q(pk__in=[])
    for link in active_links:
        vehicle = link.vehicle
        match = Q(vehicle_model_id=vehicle.model_id) & (
            Q(vehicle_year__isnull=True) | Q(vehicle_year=vehicle.year)
        )
        if vehicle.branch_id:
            match &= Q(branch__isnull=True) | Q(branch_id=vehicle.branch_id)
        else:
            match &= Q(branch__isnull=True)
        model_scope |= match
    return (
        ReusableAsset.objects.filter(
            model_scope,
            is_deleted=False,
            is_active=True,
            asset_type=ReusableAsset.AssetType.MANUAL,
            visibility=ReusableAsset.Visibility.PUBLIC,
        )
        .select_related("vehicle_model", "vehicle_model__brand", "branch")
        .order_by("vehicle_model__brand__name", "vehicle_model__name", "vehicle_year", "title")
    )


def portal_manual_detail(*, customer: Customer, asset_pk: int) -> ReusableAsset:
    return get_object_or_404(portal_manuals_queryset(customer), pk=asset_pk)


def portal_invoices_queryset(customer: Customer):
    return (
        InvoiceRecord.objects.filter(customer=customer, is_deleted=False)
        .exclude(status=InvoiceRecord.Status.DRAFT)
        .select_related(
            "company", "branch", "customer", "sale", "sale__vehicle", "linked_document"
        )
        .prefetch_related("lines", "payment_applications")
        .order_by("-issue_date", "-created_at")
    )


def portal_invoice_detail(*, customer: Customer, invoice_pk: int) -> InvoiceRecord:
    return get_object_or_404(portal_invoices_queryset(customer), pk=invoice_pk)


def portal_notifications_queryset(customer: Customer, *, include_archived=False):
    owned = Q(
        recipient_type=NotificationRecipient.RecipientType.CUSTOMER,
        customer=customer,
    )
    if customer.account_id:
        owned |= Q(
            recipient_type=NotificationRecipient.RecipientType.USER,
            user_id=customer.account_id,
        )
    queryset = NotificationRecipient.objects.filter(
        owned,
        notification__is_deleted=False,
        notification__status=NotificationMessage.Status.SENT,
    ).select_related(
        "notification",
        "notification__sender",
        "notification__related_vehicle",
        "notification__related_sale",
        "notification__related_document",
    )
    if not include_archived:
        queryset = queryset.exclude(status=NotificationRecipient.DeliveryStatus.ARCHIVED)
    return queryset.order_by("-notification__sent_at", "-created_at")


def portal_notification_recipient_detail(*, customer: Customer, recipient_pk: int) -> NotificationRecipient:
    return get_object_or_404(portal_notifications_queryset(customer, include_archived=True), pk=recipient_pk)
