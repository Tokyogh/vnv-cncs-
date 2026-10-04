from __future__ import annotations

from django.core.cache import cache
from django.db.models import F, Sum
from django.utils import timezone

from apps.audit.models import SecurityAlert
from apps.analytics.models import VehicleInteraction
from apps.audit.selectors import scoped_alert_queryset, scoped_audit_queryset
from apps.accounts.models import User
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer, CustomerNote, CustomerVehicleInterest
from apps.documents.models import PrivateDocument, ReusableAsset
from apps.inventory.models import BranchStock, InventoryItem, StockMovement
from apps.invoices.models import InvoiceRecord
from apps.notifications.models import NotificationMessage, NotificationRecipient, NotificationTemplate
from apps.leads.models import Lead
from apps.leads.selectors import scoped_lead_queryset
from apps.sales.models import SalePayment, SaleRecord
from apps.vehicles.models import Vehicle
from apps.vehicles.selectors import public_vehicle_queryset
from apps.enterprise.selectors import get_primary_company, get_public_settings


def dashboard_metrics():
    """Legacy/global metrics kept for compatibility with previous tests."""

    key = "dashboard:metrics:v11"
    data = cache.get(key)
    if data:
        return data
    data = {
        "active_companies": Company.objects.filter(is_active=True).count(),
        "active_branches": Branch.objects.filter(is_active=True).count(),
        "active_users": User.objects.filter(is_active=True).count(),
        "available_vehicles": Vehicle.objects.filter(status=Vehicle.Status.AVAILABLE, is_deleted=False).count(),
        "reserved_vehicles": Vehicle.objects.filter(status=Vehicle.Status.RESERVED, is_deleted=False).count(),
        "sold_vehicles": Vehicle.objects.filter(status=Vehicle.Status.SOLD, is_deleted=False).count(),
        "featured_vehicles": Vehicle.objects.filter(is_featured=True, is_deleted=False).count(),
        "customers_total": Customer.objects.filter(is_deleted=False).count(),
        "customers_prospect": Customer.objects.filter(status=Customer.Status.PROSPECT, is_deleted=False).count(),
        "customers_active": Customer.objects.filter(status__in=[Customer.Status.ACTIVE, Customer.Status.VIP], is_deleted=False).count(),
    }
    cache.set(key, data, 60)
    return data


def public_home_context():
    """Datos seguros para la portada pública."""

    vehicles_qs = public_vehicle_queryset()
    branches_qs = Branch.objects.filter(is_active=True).select_related("company")
    featured = list(vehicles_qs.filter(is_featured=True)[:6])
    latest = list(vehicles_qs[:6])
    company = get_primary_company()
    public_settings = get_public_settings(company) if company else None
    return {
        "company": company,
        "public_settings": public_settings,
        "featured_vehicles": featured,
        "latest_vehicles": latest,
        "display_vehicles": featured or latest,
        "public_vehicle_count": vehicles_qs.count(),
        "public_brand_count": vehicles_qs.values("brand_id").distinct().count(),
        "public_model_count": vehicles_qs.values("model_id").distinct().count(),
        "public_branch_count": branches_qs.count(),
        "public_branches": branches_qs[:4],
    }


def _branch_filter(user):
    branch = getattr(user, "branch", None)
    return branch


def admin_dashboard_context(user):
    metrics = dashboard_metrics()
    metrics.update(
        {
            "sales_total": SaleRecord.objects.filter(is_deleted=False).count(),
            "sales_sold": SaleRecord.objects.filter(status=SaleRecord.Status.SOLD, is_deleted=False).count(),
            "documents_total": PrivateDocument.objects.filter(is_deleted=False).count(),
            "assets_total": ReusableAsset.objects.filter(is_deleted=False).count(),
            "notifications_sent": NotificationMessage.objects.filter(is_deleted=False).count(),
            "templates_total": NotificationTemplate.objects.filter(is_deleted=False).count(),
            "invoices_total": InvoiceRecord.objects.filter(is_deleted=False).count(),
            "leads_total": Lead.objects.filter(is_deleted=False).count(),
            "leads_open": Lead.objects.filter(is_deleted=False).exclude(status__in=[Lead.Status.WON, Lead.Status.LOST]).count(),
            "catalog_interactions": VehicleInteraction.objects.count(),
        }
    )
    return {
        "metrics": metrics,
        "recent_sales": SaleRecord.objects.filter(is_deleted=False).select_related("customer", "branch", "vehicle")[:6],
        "recent_documents": PrivateDocument.objects.filter(is_deleted=False).select_related("customer", "vehicle", "sale")[:6],
        "recent_notifications": NotificationMessage.objects.filter(is_deleted=False).select_related("sender")[:6],
    }


def branch_dashboard_context(user):
    branch = _branch_filter(user)
    branch_filter = {"branch": branch} if branch else {}
    customer_branch_filter = {"assigned_branch": branch} if branch else {}
    return {
        "branch": branch,
        "metrics": {
            "vehicles_available": Vehicle.objects.filter(status=Vehicle.Status.AVAILABLE, is_deleted=False, **branch_filter).count(),
            "vehicles_reserved": Vehicle.objects.filter(status=Vehicle.Status.RESERVED, is_deleted=False, **branch_filter).count(),
            "customers": Customer.objects.filter(is_deleted=False, **customer_branch_filter).count(),
            "sales_open": SaleRecord.objects.filter(is_deleted=False, **branch_filter).exclude(status__in=[SaleRecord.Status.SOLD, SaleRecord.Status.CANCELLED, SaleRecord.Status.VOID, SaleRecord.Status.EXPIRED]).count(),
            "low_stock": BranchStock.objects.filter(**branch_filter, minimum_stock__gt=0, quantity__lte=F("minimum_stock")).count(),
        },
        "recent_sales": SaleRecord.objects.filter(is_deleted=False, **branch_filter).select_related("customer", "vehicle")[:6],
        "recent_customers": Customer.objects.filter(is_deleted=False, **customer_branch_filter).select_related("assigned_branch", "assigned_advisor")[:6],
    }


def commercial_dashboard_context(user):
    qs = SaleRecord.objects.filter(is_deleted=False)
    leads = scoped_lead_queryset(user)
    total_leads = leads.count()
    won_leads = leads.filter(status=Lead.Status.WON).count()
    return {
        "metrics": {
            "quotes": qs.filter(status=SaleRecord.Status.QUOTED).count(),
            "reservations": qs.filter(status=SaleRecord.Status.RESERVED).count(),
            "sold": qs.filter(status=SaleRecord.Status.SOLD).count(),
            "prospects": Customer.objects.filter(status=Customer.Status.PROSPECT, is_deleted=False).count(),
            "leads_open": leads.exclude(status__in=[Lead.Status.WON, Lead.Status.LOST]).count(),
            "leads_won": won_leads,
            "lead_conversion": round(won_leads / total_leads * 100, 1) if total_leads else 0,
            "followups_overdue": leads.exclude(status__in=[Lead.Status.WON, Lead.Status.LOST]).filter(next_follow_up_at__lt=timezone.now()).count(),
            "total_pipeline": qs.exclude(status__in=[SaleRecord.Status.CANCELLED, SaleRecord.Status.VOID, SaleRecord.Status.EXPIRED]).aggregate(total=Sum("total"))["total"] or 0,
        },
        "attention_sales": qs.exclude(status__in=[SaleRecord.Status.SOLD, SaleRecord.Status.CANCELLED, SaleRecord.Status.VOID, SaleRecord.Status.EXPIRED]).select_related("customer", "branch", "vehicle")[:8],
        "latest_interests": CustomerVehicleInterest.objects.select_related("customer", "vehicle")[:6],
        "recent_leads": leads[:8],
    }


def seller_dashboard_context(user):
    qs = SaleRecord.objects.filter(is_deleted=False)
    if not getattr(user, "is_superuser", False):
        qs = qs.filter(advisor=user) | qs.filter(created_by=user)
    qs = qs.distinct().select_related("customer", "branch", "vehicle")
    leads = scoped_lead_queryset(user)
    return {
        "metrics": {
            "quotes": qs.filter(status=SaleRecord.Status.QUOTED).count(),
            "reservations": qs.filter(status=SaleRecord.Status.RESERVED).count(),
            "sold": qs.filter(status=SaleRecord.Status.SOLD).count(),
            "customers": Customer.objects.filter(is_deleted=False, assigned_advisor=user).count(),
            "leads_open": leads.exclude(status__in=[Lead.Status.WON, Lead.Status.LOST]).count(),
            "followups_overdue": leads.exclude(status__in=[Lead.Status.WON, Lead.Status.LOST]).filter(next_follow_up_at__lt=timezone.now()).count(),
        },
        "my_sales": qs[:8],
        "my_leads": leads[:8],
        "recent_customers": Customer.objects.filter(is_deleted=False).select_related("assigned_branch", "assigned_advisor")[:6],
    }


def inventory_dashboard_context(user):
    branch = _branch_filter(user)
    branch_filter = {"branch": branch} if branch else {}
    low_stock_qs = BranchStock.objects.filter(minimum_stock__gt=0, quantity__lte=F("minimum_stock"), **branch_filter).select_related("item", "branch")
    return {
        "branch": branch,
        "metrics": {
            "items": InventoryItem.objects.filter(is_deleted=False).count(),
            "low_stock": low_stock_qs.count(),
            "movements": StockMovement.objects.filter(**branch_filter).count(),
            "public_items": InventoryItem.objects.filter(is_deleted=False, is_public=True).count(),
        },
        "low_stock_records": low_stock_qs[:8],
        "recent_movements": StockMovement.objects.filter(**branch_filter).select_related("item", "branch", "destination_branch")[:8],
    }


def billing_dashboard_context(user):
    payable_statuses = [SaleRecord.Status.SOLD, SaleRecord.Status.APPROVED, SaleRecord.Status.RESERVED]
    sales_qs = SaleRecord.objects.filter(is_deleted=False, status__in=payable_statuses).select_related("customer", "branch", "vehicle")
    invoice_qs = InvoiceRecord.objects.filter(is_deleted=False).select_related("customer", "branch", "sale")
    return {
        "metrics": {
            "ready_sales": sales_qs.exclude(invoices__status__in=[InvoiceRecord.Status.DRAFT, InvoiceRecord.Status.ISSUED, InvoiceRecord.Status.PARTIAL, InvoiceRecord.Status.PAID]).distinct().count(),
            "confirmed_payments": SalePayment.objects.filter(status=SalePayment.Status.CONFIRMED).count(),
            "invoices_draft": invoice_qs.filter(status=InvoiceRecord.Status.DRAFT).count(),
            "invoices_issued": invoice_qs.filter(status__in=[InvoiceRecord.Status.ISSUED, InvoiceRecord.Status.PARTIAL]).count(),
            "private_documents": PrivateDocument.objects.filter(is_deleted=False).count(),
            "pending_documents": PrivateDocument.objects.filter(status=PrivateDocument.Status.PENDING_REVIEW, is_deleted=False).count(),
        },
        "ready_sales": sales_qs.exclude(invoices__status__in=[InvoiceRecord.Status.DRAFT, InvoiceRecord.Status.ISSUED, InvoiceRecord.Status.PARTIAL, InvoiceRecord.Status.PAID]).distinct()[:8],
        "recent_invoices": invoice_qs[:8],
        "recent_documents": PrivateDocument.objects.filter(is_deleted=False).select_related("customer", "sale")[:6],
    }


def support_dashboard_context(user):
    unread_qs = NotificationRecipient.objects.filter(user=user, status=NotificationRecipient.DeliveryStatus.UNREAD)
    return {
        "metrics": {
            "customers": Customer.objects.filter(is_deleted=False).count(),
            "important_notes": CustomerNote.objects.filter(is_important=True).count(),
            "open_interests": CustomerVehicleInterest.objects.filter(status=CustomerVehicleInterest.InterestStatus.OPEN).count(),
            "unread_notifications": unread_qs.count(),
            "new_leads": scoped_lead_queryset(user).filter(status=Lead.Status.NEW).count() if user.can_view_leads else 0,
        },
        "recent_customers": Customer.objects.filter(is_deleted=False).select_related("assigned_branch", "assigned_advisor")[:8],
        "unread_notifications": unread_qs.select_related("notification")[:6],
    }


def marketing_dashboard_context(user):
    vehicle_qs = Vehicle.objects.filter(is_deleted=False)
    return {
        "metrics": {
            "published": vehicle_qs.filter(is_public=True).count() if hasattr(Vehicle, "is_public") else public_vehicle_queryset().count(),
            "featured": vehicle_qs.filter(is_featured=True).count(),
            "available": vehicle_qs.filter(status=Vehicle.Status.AVAILABLE).count(),
            "assets": ReusableAsset.objects.filter(is_deleted=False).count(),
            "web_leads": Lead.objects.filter(is_deleted=False, source__in=[Lead.Source.WEB_CATALOG, Lead.Source.WEBSITE]).count(),
            "interactions": VehicleInteraction.objects.count(),
        },
        "featured_vehicles": vehicle_qs.filter(is_featured=True).select_related("brand", "model", "branch")[:8],
        "recent_assets": ReusableAsset.objects.filter(is_deleted=False).select_related("branch")[:6],
    }


def auditor_dashboard_context(user):
    audit_qs = scoped_audit_queryset(user)
    alert_qs = scoped_alert_queryset(user)
    return {
        "metrics": {
            "vehicles": Vehicle.objects.filter(is_deleted=False).count(),
            "customers": Customer.objects.filter(is_deleted=False).count(),
            "sales": SaleRecord.objects.filter(is_deleted=False).count(),
            "documents": PrivateDocument.objects.filter(is_deleted=False).count(),
            "audit_events": audit_qs.count(),
            "open_alerts": alert_qs.filter(status__in=[SecurityAlert.Status.OPEN, SecurityAlert.Status.IN_REVIEW]).count(),
            "leads": scoped_lead_queryset(user).count() if user.can_view_leads else 0,
            "interactions": VehicleInteraction.objects.count() if user.can_view_analytics else 0,
        },
        "recent_sales": SaleRecord.objects.filter(is_deleted=False).select_related("customer", "branch", "vehicle")[:8],
        "recent_documents": PrivateDocument.objects.filter(is_deleted=False).select_related("customer", "sale")[:8],
        "recent_audit_logs": audit_qs[:8],
        "recent_security_alerts": alert_qs[:6],
    }


def worker_dashboard_context(user):
    return {
        "metrics": dashboard_metrics(),
        "available_modules": [
            {"label": "Vehículos", "url": "vehicles_internal:list", "visible": user.can_view_internal_vehicles},
            {"label": "Clientes", "url": "customers_internal:list", "visible": user.can_view_customers},
            {"label": "Inventario", "url": "inventory_internal:list", "visible": user.can_view_inventory},
            {"label": "Ventas", "url": "sales_internal:list", "visible": user.can_access_sales},
            {"label": "CRM y leads", "url": "leads_internal:list", "visible": user.can_view_leads},
            {"label": "Analítica comercial", "url": "analytics_internal:home", "visible": user.can_view_analytics},
            {"label": "Documentos", "url": "documents_internal:list", "visible": user.can_view_documents},
            {"label": "Notificaciones", "url": "notifications_internal:inbox", "visible": user.can_view_notifications},
        ],
    }
