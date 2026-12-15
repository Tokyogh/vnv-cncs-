"""ES: Este módulo implementa consultas de lectura conscientes de autorización para el dominio de analítica.

EN: This module implements authorization-aware read queries for the analytics domain.

Contexto existente / Existing context:
Read queries and authorization-aware selectors for the analytics domain.
"""

from __future__ import annotations

from datetime import datetime, time, timedelta
from decimal import Decimal

from django.conf import settings
from django.db.models import BigIntegerField, Count, Exists, OuterRef, Q, Sum, Value
from django.db.models.functions import Coalesce, TruncDate, TruncMonth, TruncQuarter, TruncYear
from django.utils import timezone

from apps.accounts.scopes import scope_queryset_to_user_branches
from apps.analytics.models import VehicleInteraction
from apps.customers.models import Customer
from apps.inventory.models import BranchStock, StockMovement
from apps.invoices.models import InvoicePaymentApplication, InvoiceRecord
from apps.leads.models import Lead, LeadActivity
from apps.leads.selectors import scoped_lead_queryset
from apps.sales.models import SalePayment, SaleRecord, SaleStatusHistory
from apps.sri_integration.models import SriElectronicDocument
from apps.vehicles.models import Vehicle


def _apply_range(qs, cleaned, field="created_at"):
    start = cleaned.get("start_date")
    end = cleaned.get("end_date")
    if start:
        qs = qs.filter(**{f"{field}__gte": _day_boundary(start)})
    if end:
        qs = qs.filter(**{f"{field}__lt": _day_boundary(end + timedelta(days=1))})
    return qs


def _day_boundary(value):
    boundary = datetime.combine(value, time.min)
    return timezone.make_aware(boundary, timezone.get_current_timezone()) if settings.USE_TZ else boundary


def filtered_commercial_leads(user, cleaned, *, permission_codes=("analytics.view",)):
    qs = _apply_range(scoped_lead_queryset(user, permission_codes=permission_codes), cleaned)
    if cleaned.get("branch"):
        qs = qs.filter(branch=cleaned["branch"])
    if cleaned.get("advisor"):
        qs = qs.filter(assigned_advisor=cleaned["advisor"])
    if cleaned.get("source"):
        qs = qs.filter(source=cleaned["source"])
    return qs


def filtered_lead_activities(user, cleaned, *, permission_codes=("analytics.view",)):
    """ES: Filtra actividad por su fecha real sin perder el alcance del lead.

    EN: Filters activity by its actual date while preserving the lead scope.
    """

    lead_scope = {**cleaned, "start_date": None, "end_date": None}
    scoped_leads = filtered_commercial_leads(user, lead_scope, permission_codes=permission_codes)
    return _apply_range(LeadActivity.objects.filter(lead__in=scoped_leads), cleaned)


def filtered_interactions(user, cleaned, *, permission_codes=("analytics.view",)):
    qs = VehicleInteraction.objects.select_related("vehicle", "vehicle__brand", "vehicle__model", "branch", "lead")
    qs = _apply_range(
        scope_queryset_to_user_branches(
            qs,
            user=user,
            permission_codes=permission_codes,
        ),
        cleaned,
    )
    if cleaned.get("branch"):
        qs = qs.filter(branch=cleaned["branch"])
    return qs


def filtered_sales(user, cleaned, *, permission_codes=("analytics.view",)):
    qs = scope_queryset_to_user_branches(
        SaleRecord.objects.filter(is_deleted=False).select_related("branch", "advisor"),
        user=user,
        permission_codes=permission_codes,
    )
    qs = _apply_range(qs, cleaned)
    if cleaned.get("branch"):
        qs = qs.filter(branch=cleaned["branch"])
    if cleaned.get("advisor"):
        qs = qs.filter(advisor=cleaned["advisor"])
    return _apply_sale_dimensions(qs, cleaned)


def filtered_payments(user, cleaned, *, permission_codes=("analytics.view",)):
    qs = scope_queryset_to_user_branches(
        SalePayment.objects.filter(status=SalePayment.Status.CONFIRMED).select_related("sale", "sale__branch"),
        user=user,
        permission_codes=permission_codes,
        branch_lookup="sale__branch",
    )
    qs = _apply_range(qs, cleaned, "paid_at")
    if cleaned.get("branch"):
        qs = qs.filter(sale__branch=cleaned["branch"])
    if cleaned.get("advisor"):
        qs = qs.filter(sale__advisor=cleaned["advisor"])
    return _apply_sale_dimensions(qs, cleaned, prefix="sale__")


def filtered_invoices(user, cleaned, *, permission_codes=("analytics.view",), apply_period=True):
    """ES: Filtra documentos internos sin confundirlos con comprobantes SRI.

    EN: Filters internal documents without conflating them with SRI receipts.
    """

    qs = scope_queryset_to_user_branches(
        InvoiceRecord.objects.filter(is_deleted=False).select_related("branch", "sale"),
        user=user,
        permission_codes=permission_codes,
    )
    if apply_period:
        if cleaned.get("start_date"):
            qs = qs.filter(issue_date__gte=cleaned["start_date"])
        if cleaned.get("end_date"):
            qs = qs.filter(issue_date__lte=cleaned["end_date"])
    if cleaned.get("branch"):
        qs = qs.filter(branch=cleaned["branch"])
    if cleaned.get("advisor"):
        qs = qs.filter(sale__advisor=cleaned["advisor"])
    if cleaned.get("invoice_status"):
        qs = qs.filter(status=cleaned["invoice_status"])
    if cleaned.get("invoice_type"):
        qs = qs.filter(invoice_type=cleaned["invoice_type"])
    return _apply_sale_dimensions(qs, cleaned, prefix="sale__")


def _apply_sale_dimensions(qs, cleaned, *, prefix=""):
    if cleaned.get("sale_status"):
        qs = qs.filter(**{f"{prefix}status": cleaned["sale_status"]})
    if cleaned.get("operation_kind"):
        qs = qs.filter(**{f"{prefix}kind": cleaned["operation_kind"]})
    if cleaned.get("vehicle_segment"):
        qs = qs.filter(**{f"{prefix}vehicle__model__segment": cleaned["vehicle_segment"]})
    return qs


def _period_filters(cleaned):
    end = cleaned.get("end_date") or timezone.localdate()
    start = cleaned.get("start_date") or end.replace(day=1)
    return {**cleaned, "start_date": start, "end_date": end}


def _trend_granularity(cleaned):
    requested = cleaned.get("granularity") or "auto"
    if requested in {"day", "month", "quarter", "year"}:
        return requested
    days = (cleaned["end_date"] - cleaned["start_date"]).days + 1
    if days <= 62:
        return "day"
    if days <= 730:
        return "month"
    if days <= 1826:
        return "quarter"
    return "year"


def _period_label(value, granularity):
    period = value.date() if isinstance(value, datetime) else value
    if granularity == "day":
        return period.strftime("%d/%m/%Y")
    if granularity == "month":
        return period.strftime("%m/%Y")
    if granularity == "quarter":
        return f"T{((period.month - 1) // 3) + 1} {period.year}"
    return str(period.year)


def _percentage(part, total):
    return round(part / total * 100, 1) if total else None


def _build_source_chart_rows(sources, *, max_segments=8):
    """ES: Limita la dona sin perder totales, agrupando el excedente en Otros.

    EN: Bounds the donut without losing totals by grouping overflow into Other.
    """

    chart_rows = [dict(row) for row in sources[:max_segments]]
    if len(sources) > max_segments:
        overflow = sources[max_segments - 1 :]
        overflow_leads = sum(row["leads"] for row in overflow)
        overflow_won = sum(row["won"] for row in overflow)
        chart_rows = [dict(row) for row in sources[: max_segments - 1]]
        chart_rows.append(
            {
                "source": "other",
                "label": "Otros",
                "leads": overflow_leads,
                "won": overflow_won,
                "conversion": round(overflow_won / overflow_leads * 100, 1)
                if overflow_leads
                else 0,
            }
        )

    source_peak = max([row["leads"] for row in chart_rows] or [1])
    source_total = sum(row["leads"] for row in chart_rows)
    source_offset = 0.0
    for row in chart_rows:
        row["chart_percent"] = round(row["leads"] / source_peak * 100) if source_peak else 0
        row["share_percent"] = round(row["leads"] / source_total * 100, 2) if source_total else 0
        row["donut_offset"] = round(-source_offset, 2)
        source_offset += row["share_percent"]
    return chart_rows


def _crm_lead_metrics(leads):
    """ES: Consolida hitos y anomalías CRM en una sola consulta.

    EN: Consolidates CRM milestones and anomalies into a single query.
    """

    quoted_event = SaleStatusHistory.objects.filter(
        sale_id=OuterRef("linked_sale_id"),
        new_status=SaleRecord.Status.QUOTED,
    )
    reserved_event = SaleStatusHistory.objects.filter(
        sale_id=OuterRef("linked_sale_id"),
        new_status=SaleRecord.Status.RESERVED,
    )
    traced_leads = leads.annotate(
        has_quoted_event=Exists(quoted_event),
        has_reserved_event=Exists(reserved_event),
    )
    active_filter = ~Q(status__in=(Lead.Status.WON, Lead.Status.LOST))
    linked_sale_filter = Q(linked_sale__is_deleted=False)
    sold_sale_filter = linked_sale_filter & Q(linked_sale__status=SaleRecord.Status.SOLD)
    return traced_leads.aggregate(
        contacts=Count("id", distinct=True),
        won=Count("id", distinct=True, filter=Q(status=Lead.Status.WON)),
        lost=Count("id", distinct=True, filter=Q(status=Lead.Status.LOST)),
        active_prospects=Count("id", distinct=True, filter=active_filter),
        overdue=Count(
            "id",
            distinct=True,
            filter=active_filter & Q(next_follow_up_at__lt=timezone.now()),
        ),
        test_drives=Count("id", distinct=True, filter=Q(test_drives__isnull=False)),
        linked_customers=Count(
            "customer_id",
            distinct=True,
            filter=Q(customer_id__isnull=False),
        ),
        quotations=Count(
            "id",
            distinct=True,
            filter=linked_sale_filter
            & (Q(has_quoted_event=True) | Q(linked_sale__status=SaleRecord.Status.QUOTED)),
        ),
        reservations=Count(
            "id",
            distinct=True,
            filter=linked_sale_filter
            & (Q(has_reserved_event=True) | Q(linked_sale__status=SaleRecord.Status.RESERVED)),
        ),
        derived_sales=Count("id", distinct=True, filter=sold_sale_filter),
        won_without_sold_sale=Count(
            "id",
            distinct=True,
            filter=Q(status=Lead.Status.WON) & ~sold_sale_filter,
        ),
        sold_sale_without_won=Count(
            "id",
            distinct=True,
            filter=sold_sale_filter & ~Q(status=Lead.Status.WON),
        ),
    )


def _crm_analytics_data(leads, customers, activities, *, lead_metrics=None):
    """ES: Define el cohorte CRM y sus hitos sobre evidencia persistida.

    EN: Defines the CRM cohort and its milestones from persisted evidence.
    """

    lead_metrics = lead_metrics or _crm_lead_metrics(leads)
    contacts = lead_metrics["contacts"]
    active_prospects = lead_metrics["active_prospects"]
    linked_customers = lead_metrics["linked_customers"]
    quotations = lead_metrics["quotations"]
    reservations = lead_metrics["reservations"]
    derived_sales = lead_metrics["derived_sales"]
    won_without_sold_sale = lead_metrics["won_without_sold_sale"]
    sold_sale_without_won = lead_metrics["sold_sale_without_won"]
    customer_counts = dict(customers.values_list("status").annotate(count=Count("id")))
    activity_counts = dict(activities.values_list("activity_type").annotate(count=Count("id")))

    stages = [
        {
            "key": "contacts",
            "label": "Contactos captados",
            "value": contacts,
            "rate": None,
            "basis": "Leads creados dentro del periodo y alcance seleccionados; cada expediente cuenta una vez.",
        },
        {
            "key": "active_prospects",
            "label": "Prospectos activos",
            "value": active_prospects,
            "rate": _percentage(active_prospects, contacts),
            "basis": "Contactos cuyo estado actual no es ganado ni perdido.",
        },
        {
            "key": "quotations",
            "label": "Cotizaciones trazables",
            "value": quotations,
            "rate": _percentage(quotations, contacts),
            "basis": "Contactos con una operación enlazada que registra el hito cotizado o permanece cotizada.",
        },
        {
            "key": "reservations",
            "label": "Reservas trazables",
            "value": reservations,
            "rate": _percentage(reservations, contacts),
            "basis": "Contactos con una operación enlazada que registra el hito reservado o permanece reservada.",
        },
        {
            "key": "derived_sales",
            "label": "Ventas derivadas",
            "value": derived_sales,
            "rate": _percentage(derived_sales, contacts),
            "basis": "Contactos cuya operación enlazada, no eliminada, está actualmente en estado vendido.",
        },
        {
            "key": "new_customers",
            "label": "Clientes nuevos",
            "value": sum(customer_counts.values()),
            "rate": None,
            "basis": "Expedientes de cliente creados dentro del periodo y alcance seleccionados.",
        },
    ]
    stage_summary = {row["key"]: row["value"] for row in stages}
    stage_summary["linked_customers"] = linked_customers

    customer_statuses = [
        {"code": code, "label": label, "count": customer_counts.get(code, 0)}
        for code, label in Customer.Status.choices
    ]
    activity_by_type = [
        {"code": code, "label": label, "count": activity_counts.get(code, 0)}
        for code, label in LeadActivity.ActivityType.choices
    ]
    return {
        "crm_stages": stages,
        "crm_stage_summary": stage_summary,
        "customer_statuses": customer_statuses,
        "activity_by_type": activity_by_type,
        "crm_traceability": {
            "won_without_sold_sale": won_without_sold_sale,
            "sold_sale_without_won": sold_sale_without_won,
            "basis": "Diferencias entre el estado actual del lead y el estado vendido de su operación enlazada.",
        },
    }


def billing_analytics_data(user, cleaned, *, permission_codes=("analytics.view",)):
    """ES: Separa documentos internos, asignaciones de pago y evidencia SRI.

    EN: Separates internal documents, payment allocations, and SRI evidence.
    """

    invoices = filtered_invoices(user, cleaned, permission_codes=permission_codes)
    scoped_invoices = filtered_invoices(
        user,
        cleaned,
        permission_codes=permission_codes,
        apply_period=False,
    )
    applications = _apply_range(
        InvoicePaymentApplication.objects.filter(invoice__in=scoped_invoices),
        cleaned,
        "applied_at",
    )
    economic_filter = Q(
        invoice_type__in=(InvoiceRecord.InvoiceType.INVOICE, InvoiceRecord.InvoiceType.RECEIPT),
        status__in=(InvoiceRecord.Status.ISSUED, InvoiceRecord.Status.PARTIAL, InvoiceRecord.Status.PAID),
    )
    tax_eligible_filter = Q(
        invoice_type=InvoiceRecord.InvoiceType.INVOICE,
        status__in=(InvoiceRecord.Status.ISSUED, InvoiceRecord.Status.PARTIAL, InvoiceRecord.Status.PAID),
    )
    tax_eligible = invoices.filter(tax_eligible_filter)
    tax_documents = SriElectronicDocument.objects.filter(invoice__in=tax_eligible)
    invoice_summary = invoices.aggregate(
        documents=Count("id", distinct=True),
        economic_documents=Count("id", distinct=True, filter=economic_filter),
        total=Coalesce(Sum("total", filter=economic_filter), Decimal("0.00")),
        paid=Coalesce(Sum("amount_paid", filter=economic_filter), Decimal("0.00")),
        balance=Coalesce(Sum("balance_due", filter=economic_filter), Decimal("0.00")),
        tax_eligible=Count("id", distinct=True, filter=tax_eligible_filter),
        tax_not_started=Count(
            "id",
            distinct=True,
            filter=tax_eligible_filter & Q(sri_electronic_document__isnull=True),
        ),
        legacy_identifiers_without_dossier=Count(
            "id",
            distinct=True,
            filter=tax_eligible_filter
            & Q(sri_electronic_document__isnull=True)
            & (Q(authorization_number__gt="") | Q(access_key__gt="")),
        ),
    )
    applied_total = applications.aggregate(
        total=Coalesce(Sum("amount"), Decimal("0.00"))
    )["total"]
    invoice_matrix = invoices.values("status", "invoice_type").annotate(count=Count("id"))
    status_counts = {}
    type_counts = {}
    for row in invoice_matrix:
        status_counts[row["status"]] = status_counts.get(row["status"], 0) + row["count"]
        type_counts[row["invoice_type"]] = type_counts.get(row["invoice_type"], 0) + row["count"]
    tax_rows = list(
        tax_documents.values("status").annotate(
            count=Count("id"),
            authorized_complete=Count(
                "id",
                filter=Q(
                    status=SriElectronicDocument.Status.AUTHORIZED,
                    authorized_at__isnull=False,
                )
                & ~Q(authorization_number=""),
            ),
            authorized_incomplete=Count(
                "id",
                filter=Q(status=SriElectronicDocument.Status.AUTHORIZED)
                & (Q(authorized_at__isnull=True) | Q(authorization_number="")),
            ),
        )
    )
    tax_counts = {row["status"]: row["count"] for row in tax_rows}
    return {
        "billing_summary": {
            "sri_module_enabled": bool(getattr(settings, "VINOVA_MODULE_SRI_ENABLED", False)),
            "documents": invoice_summary["documents"],
            "economic_documents": invoice_summary["economic_documents"],
            "internal_document_value": invoice_summary["total"],
            "recorded_paid": invoice_summary["paid"],
            "outstanding_balance": invoice_summary["balance"],
            "payment_allocations": applied_total,
            "tax_eligible": invoice_summary["tax_eligible"],
            "tax_dossiers": sum(row["count"] for row in tax_rows),
            "authorized_tax_documents": sum(row["authorized_complete"] for row in tax_rows),
            "tax_not_started": invoice_summary["tax_not_started"],
        },
        "invoice_statuses": [
            {"code": code, "label": label, "count": status_counts.get(code, 0)}
            for code, label in InvoiceRecord.Status.choices
        ],
        "invoice_types": [
            {"code": code, "label": label, "count": type_counts.get(code, 0)}
            for code, label in InvoiceRecord.InvoiceType.choices
        ],
        "tax_statuses": [
            {"code": code, "label": label, "count": tax_counts.get(code, 0)}
            for code, label in SriElectronicDocument.Status.choices
        ],
        "billing_traceability": {
            "authorized_incomplete": sum(row["authorized_incomplete"] for row in tax_rows),
            "legacy_identifiers_without_dossier": invoice_summary[
                "legacy_identifiers_without_dossier"
            ],
            "basis": "Los importes documentales no se suman a ventas ni cobros; las aplicaciones asignan pagos y no representan efectivo adicional.",
            "tax_basis": "Solo el expediente SRI autorizado con número y fecha se cuenta como autorización tributaria verificable.",
        },
    }


def inventory_intelligence_data(user, cleaned, *, permission_codes=("analytics.view",)):
    """ES: Calcula antigüedad y margen potencial sin inventar coste vehicular.

    EN: Calculates aging and potential margin without inventing vehicle acquisition cost.
    """

    vehicles = scope_queryset_to_user_branches(
        Vehicle.objects.filter(is_deleted=False).select_related("brand", "model", "branch"),
        user=user,
        permission_codes=permission_codes,
    )
    stock = scope_queryset_to_user_branches(
        BranchStock.objects.select_related("item", "branch"),
        user=user,
        permission_codes=permission_codes,
    )
    movements = scope_queryset_to_user_branches(
        StockMovement.objects.filter(status=StockMovement.Status.CONFIRMED),
        user=user,
        permission_codes=permission_codes,
    )
    incoming_transfers = scope_queryset_to_user_branches(
        StockMovement.objects.filter(
            status=StockMovement.Status.CONFIRMED,
            movement_type=StockMovement.MovementType.TRANSFER,
            destination_branch__isnull=False,
        ),
        user=user,
        permission_codes=permission_codes,
        branch_lookup="destination_branch",
    )
    if cleaned.get("branch"):
        vehicles = vehicles.filter(branch=cleaned["branch"])
        stock = stock.filter(branch=cleaned["branch"])
        movements = movements.filter(branch=cleaned["branch"])
        incoming_transfers = incoming_transfers.filter(destination_branch=cleaned["branch"])

    sold_dates = {}
    sold_rows = (
        SaleRecord.objects.filter(
            vehicle__in=vehicles,
            status=SaleRecord.Status.SOLD,
            is_deleted=False,
        )
        .order_by("vehicle_id", "-closed_at", "-updated_at")
        .values("vehicle_id", "closed_at", "updated_at")
    )
    for row in sold_rows:
        sold_dates.setdefault(row["vehicle_id"], row["closed_at"] or row["updated_at"])
    now = timezone.now()
    aging_rows = []
    sold_days = []
    threshold = cleaned.get("low_rotation_days")
    for vehicle in vehicles:
        end_at = sold_dates.get(vehicle.pk, now)
        days = max((end_at - vehicle.created_at).days, 0)
        if vehicle.status == Vehicle.Status.SOLD and vehicle.pk in sold_dates:
            sold_days.append(days)
        if vehicle.status == Vehicle.Status.AVAILABLE:
            # ES: Construye la etiqueta con las relaciones ya cargadas. Usar
            # str(vehicle) invoca VehicleModel.__str__ y consultaría su marca
            # una vez por fila porque model__brand no forma parte del selector.
            # EN: Build the label from the relations already loaded. Calling
            # str(vehicle) invokes VehicleModel.__str__ and would fetch its
            # brand once per row because model__brand is not selected here.
            label = " ".join(
                part
                for part in (
                    str(vehicle.year),
                    vehicle.brand.name,
                    vehicle.model.name,
                    vehicle.version,
                )
                if part
            )
            aging_rows.append(
                {
                    "vehicle_id": vehicle.pk,
                    "label": label,
                    "internal_code": vehicle.internal_code,
                    "branch": vehicle.branch.name if vehicle.branch else "Sin sucursal",
                    "days_in_system": days,
                    "low_rotation": bool(threshold and days >= threshold),
                    "price": vehicle.price,
                }
            )
    aging_rows.sort(key=lambda row: (-row["days_in_system"], row["internal_code"]))

    period_movements = _apply_range(movements, cleaned, "confirmed_at")
    period_incoming_transfers = _apply_range(incoming_transfers, cleaned, "confirmed_at")
    outgoing = period_movements.filter(
        movement_type__in=[StockMovement.MovementType.SALE, StockMovement.MovementType.OUT]
    ).values("item_id").annotate(units=Sum("quantity"))
    outgoing_by_item = {row["item_id"]: row["units"] or 0 for row in outgoing}
    stock_by_item = {}
    items_by_id = {}
    stock_records = 0
    stock_units = 0
    low_stock = 0
    for row in stock:
        stock_records += 1
        stock_units += row.quantity
        if row.item.track_stock and row.minimum_stock > 0 and row.quantity <= row.minimum_stock:
            low_stock += 1
        stock_by_item[row.item_id] = stock_by_item.get(row.item_id, 0) + row.quantity
        if not row.item.is_deleted:
            items_by_id[row.item_id] = row.item
    profitability = []
    missing_cost = 0
    for item in sorted(items_by_id.values(), key=lambda value: value.name):
        quantity = stock_by_item[item.pk]
        if item.cost is None:
            missing_cost += 1
            continue
        unit_margin = item.price - item.cost
        potential_margin = (unit_margin * quantity).quantize(Decimal("0.01"))
        margin_percent = (unit_margin / item.price * Decimal("100")).quantize(Decimal("0.1")) if item.price else None
        outgoing_units = outgoing_by_item.get(item.pk, 0)
        demand_ratio = (
            (Decimal(outgoing_units) / Decimal(quantity)).quantize(Decimal("0.01"))
            if quantity > 0
            else None
        )
        profitability.append(
            {
                "item_id": item.pk,
                "sku": item.sku,
                "name": item.name,
                "quantity": quantity,
                "unit_cost": item.cost,
                "unit_price": item.price,
                "unit_margin": unit_margin,
                "potential_margin": potential_margin,
                "margin_percent": margin_percent,
                "outgoing_units": outgoing_units,
                "demand_ratio": demand_ratio,
            }
        )
    profitability.sort(key=lambda row: (-row["potential_margin"], row["sku"]))
    movement_totals = period_movements.aggregate(
        regular_inbound=Coalesce(
            Sum(
                "quantity",
                filter=Q(
                    movement_type__in=(StockMovement.MovementType.IN, StockMovement.MovementType.RETURN)
                ),
            ),
            Value(0),
            output_field=BigIntegerField(),
        ),
        regular_outbound=Coalesce(
            Sum(
                "quantity",
                filter=Q(
                    movement_type__in=(StockMovement.MovementType.OUT, StockMovement.MovementType.SALE)
                ),
            ),
            Value(0),
            output_field=BigIntegerField(),
        ),
        transfers_out=Coalesce(
            Sum("quantity", filter=Q(movement_type=StockMovement.MovementType.TRANSFER)),
            Value(0),
            output_field=BigIntegerField(),
        ),
        adjustments=Count("id", filter=Q(movement_type=StockMovement.MovementType.ADJUST)),
    )
    transfers_in = period_incoming_transfers.aggregate(
        total=Coalesce(Sum("quantity"), Value(0), output_field=BigIntegerField())
    )["total"]
    inbound = movement_totals["regular_inbound"] + transfers_in
    outbound = movement_totals["regular_outbound"] + movement_totals["transfers_out"]
    return {
        "vehicle_inventory": {
            "available": len(aging_rows),
            "low_rotation": sum(row["low_rotation"] for row in aging_rows) if threshold else None,
            "threshold_days": threshold,
            "average_sold_days": round(sum(sold_days) / len(sold_days), 1) if sold_days else None,
            "rows": aging_rows[:20],
            "cost_available": False,
        },
        "inventory_profitability": {
            "rows": profitability[:20],
            "missing_cost": missing_cost,
            "potential_margin_total": sum((row["potential_margin"] for row in profitability), Decimal("0.00")),
            "stock_records": stock_records,
            "stock_units": stock_units,
            "low_stock": low_stock,
            "basis": "Margen potencial del stock actual usando precio y coste registrados; no es utilidad contable realizada.",
        },
        "stock_flow": {
            "inbound": inbound,
            "outbound": outbound,
            "net_without_adjustments": inbound - outbound,
            "transfers_in": transfers_in,
            "transfers_out": movement_totals["transfers_out"],
            "adjustments": movement_totals["adjustments"],
            "basis": "Movimientos confirmados por fecha efectiva; el neto excluye ajustes porque registran un stock final, no una cantidad incremental.",
        },
    }


def commercial_dashboard_data(user, cleaned, *, permission_codes=("analytics.view",)):
    """Assemble branch-scoped commercial metrics for the requested period."""

    cleaned = _period_filters(cleaned)
    leads = filtered_commercial_leads(user, cleaned, permission_codes=permission_codes)
    interactions = filtered_interactions(user, cleaned, permission_codes=permission_codes)
    sales = filtered_sales(user, cleaned, permission_codes=permission_codes)
    sold_sales = sales.filter(status=SaleRecord.Status.SOLD)
    payments = filtered_payments(user, cleaned, permission_codes=permission_codes)
    customers = scope_queryset_to_user_branches(
        Customer.objects.filter(is_deleted=False),
        user=user,
        permission_codes=permission_codes,
        branch_lookup="assigned_branch",
    )
    customers = _apply_range(customers, cleaned)
    if cleaned.get("branch"):
        customers = customers.filter(assigned_branch=cleaned["branch"])
    if cleaned.get("advisor"):
        customers = customers.filter(assigned_advisor=cleaned["advisor"])
    lead_metrics = _crm_lead_metrics(leads)
    total = lead_metrics["contacts"]
    won = lead_metrics["won"]
    lost = lead_metrics["lost"]
    decided = won + lost
    conversion = round((won / total * 100), 1) if total else 0
    close_rate = round((won / decided * 100), 1) if decided else 0
    overdue = lead_metrics["overdue"]
    test_drive_count = lead_metrics["test_drives"]

    lead_status_source_rows = list(
        leads.values("status", "source").annotate(count=Count("id"))
    )
    funnel_counts = {}
    source_counts = {}
    for row in lead_status_source_rows:
        funnel_counts[row["status"]] = funnel_counts.get(row["status"], 0) + row["count"]
        source = source_counts.setdefault(row["source"], {"leads": 0, "won": 0})
        source["leads"] += row["count"]
        if row["status"] == Lead.Status.WON:
            source["won"] += row["count"]
    funnel = [{"code": code, "label": label, "count": funnel_counts.get(code, 0)} for code, label in Lead.Status.choices]
    max_funnel = max([row["count"] for row in funnel] or [1])
    for row in funnel:
        row["percent"] = round(row["count"] / max_funnel * 100) if max_funnel else 0

    vehicles = list(
        leads.filter(vehicle__isnull=False)
        .values("vehicle_id", "vehicle__internal_code", "vehicle__brand__name", "vehicle__model__name", "vehicle__year")
        .annotate(leads=Count("id"), won=Count("id", filter=Q(status=Lead.Status.WON)))
        .order_by("-leads", "vehicle__brand__name")[:12]
    )
    interaction_rows = list(interactions.values("vehicle_id").annotate(clicks=Count("id")))
    interaction_count = sum(row["clicks"] for row in interaction_rows)
    click_map = {row["vehicle_id"]: row["clicks"] for row in interaction_rows if row["vehicle_id"]}
    for row in vehicles:
        row["clicks"] = click_map.get(row["vehicle_id"], 0)
        row["conversion"] = round(row["won"] / row["leads"] * 100, 1) if row["leads"] else 0

    cities = list(
        leads.exclude(city="").values("city", "province").annotate(leads=Count("id"), won=Count("id", filter=Q(status=Lead.Status.WON))).order_by("-leads", "city")[:15]
    )
    source_labels = dict(Lead.Source.choices)
    sources = [
        {"source": code, **counts}
        for code, counts in sorted(source_counts.items(), key=lambda item: (-item[1]["leads"], item[0]))
    ]
    for row in sources:
        row["label"] = source_labels.get(row["source"], row["source"])
        row["conversion"] = round(row["won"] / row["leads"] * 100, 1) if row["leads"] else 0
    source_chart = _build_source_chart_rows(sources)

    advisors = list(
        leads.filter(assigned_advisor__isnull=False)
        .values("assigned_advisor_id", "assigned_advisor__username", "assigned_advisor__first_name", "assigned_advisor__last_name")
        .annotate(leads=Count("id"), won=Count("id", filter=Q(status=Lead.Status.WON)), quotes=Count("id", filter=Q(linked_sale__isnull=False)))
        .order_by("-won", "-leads")[:15]
    )
    for row in advisors:
        row["display"] = " ".join(filter(None, [row["assigned_advisor__first_name"], row["assigned_advisor__last_name"]])) or row["assigned_advisor__username"]
        row["conversion"] = round(row["won"] / row["leads"] * 100, 1) if row["leads"] else 0

    sales_status_rows = list(
        sales.values("status", "kind").annotate(
            count=Count("id"),
            total=Coalesce(Sum("total"), Decimal("0.00")),
            outstanding=Coalesce(
                Sum("balance_due", filter=Q(balance_due__gt=0)),
                Decimal("0.00"),
            ),
        )
    )
    status_rollup = {}
    kind_counts = {}
    for row in sales_status_rows:
        status = status_rollup.setdefault(
            row["status"],
            {"count": 0, "total": Decimal("0.00"), "outstanding": Decimal("0.00")},
        )
        status["count"] += row["count"]
        status["total"] += row["total"]
        status["outstanding"] += row["outstanding"]
        kind_counts[row["kind"]] = kind_counts.get(row["kind"], 0) + row["count"]
    status_counts = {code: values["count"] for code, values in status_rollup.items()}
    sold_status = status_rollup.get(SaleRecord.Status.SOLD)
    sales_summary = {
        "count": sold_status["count"] if sold_status else 0,
        "total": sold_status["total"] if sold_status else Decimal("0.00"),
    }
    payments_total = payments.aggregate(total=Coalesce(Sum("amount"), Decimal("0.00")))["total"]
    balance_statuses = (SaleRecord.Status.RESERVED, SaleRecord.Status.APPROVED, SaleRecord.Status.SOLD)
    balance_total = sum(
        (values["outstanding"] for code, values in status_rollup.items() if code in balance_statuses),
        Decimal("0.00"),
    )
    activities = filtered_lead_activities(user, cleaned, permission_codes=permission_codes)
    crm_data = _crm_analytics_data(leads, customers, activities, lead_metrics=lead_metrics)
    quote_count = crm_data["crm_stage_summary"]["quotations"]
    granularity = _trend_granularity(cleaned)
    truncation = {
        "day": TruncDate("created_at"),
        "month": TruncMonth("created_at"),
        "quarter": TruncQuarter("created_at"),
        "year": TruncYear("created_at"),
    }[granularity]
    trend_rows = list(
        sold_sales.annotate(period_start=truncation)
        .values("period_start")
        .annotate(count=Count("id"), total=Sum("total"))
        .order_by("period_start")
    )
    sales_trend = [
        {
            **row,
            "period_label": _period_label(row["period_start"], granularity),
        }
        for row in trend_rows
    ]
    trend_peak = max([row["count"] for row in sales_trend] or [1])
    for row in sales_trend:
        row["chart_percent"] = round(row["count"] / trend_peak * 100) if trend_peak else 0
    monthly_sales_trend = [
        {
            **row,
            "period_label": _period_label(row["period_start"], "month"),
        }
        for row in sold_sales.annotate(period_start=TruncMonth("created_at"))
        .values("period_start")
        .annotate(count=Count("id"), total=Sum("total"))
        .order_by("period_start")
    ]
    monthly_peak = max([row["count"] for row in monthly_sales_trend] or [1])
    for row in monthly_sales_trend:
        row["chart_percent"] = (
            round(row["count"] / monthly_peak * 100) if monthly_peak else 0
        )
    branch_advisor_rows = list(
        sold_sales.values(
            "branch_id",
            "branch__name",
            "advisor_id",
            "advisor__username",
            "advisor__first_name",
            "advisor__last_name",
        )
        .annotate(sales=Count("id"), total=Sum("total"))
    )
    branch_rollup = {}
    advisor_rollup = {}
    for row in branch_advisor_rows:
        branch = branch_rollup.setdefault(
            row["branch_id"],
            {
                "branch_id": row["branch_id"],
                "branch__name": row["branch__name"],
                "sales": 0,
                "total": Decimal("0.00"),
            },
        )
        branch["sales"] += row["sales"]
        branch["total"] += row["total"]
        advisor = advisor_rollup.setdefault(
            row["advisor_id"],
            {
                "advisor_id": row["advisor_id"],
                "advisor__username": row["advisor__username"],
                "advisor__first_name": row["advisor__first_name"],
                "advisor__last_name": row["advisor__last_name"],
                "sales": 0,
                "total": Decimal("0.00"),
            },
        )
        advisor["sales"] += row["sales"]
        advisor["total"] += row["total"]
    branch_performance = sorted(
        branch_rollup.values(),
        key=lambda row: (-row["total"], row["branch__name"] or ""),
    )[:12]
    branch_peak = max([row["sales"] for row in branch_performance] or [1])
    for row in branch_performance:
        row["chart_percent"] = round(row["sales"] / branch_peak * 100) if branch_peak else 0
    operations_by_status = [
        {"code": code, "label": label, "count": status_counts.get(code, 0)}
        for code, label in SaleRecord.Status.choices
    ]
    operations_by_kind = [
        {"code": code, "label": label, "count": kind_counts.get(code, 0)}
        for code, label in SaleRecord.Kind.choices
    ]
    sales_by_advisor = sorted(
        advisor_rollup.values(),
        key=lambda row: (-row["total"], row["advisor__username"] or ""),
    )[:15]
    for row in sales_by_advisor:
        row["display"] = (
            " ".join(filter(None, (row["advisor__first_name"], row["advisor__last_name"])))
            or row["advisor__username"]
            or "Sin responsable"
        )
    sold_vehicle_rows = list(
        sold_sales.filter(vehicle__isnull=False)
        .values(
            "vehicle__brand__name",
            "vehicle__model__name",
            "vehicle__model__segment",
        )
        .annotate(units=Count("id"), total=Sum("total"))
        .order_by("-units", "vehicle__brand__name", "vehicle__model__name")
    )
    top_sold_vehicles = sold_vehicle_rows[:15]
    segment_rollup = {}
    for row in sold_vehicle_rows:
        segment = segment_rollup.setdefault(
            row["vehicle__model__segment"],
            {
                "vehicle__model__segment": row["vehicle__model__segment"],
                "units": 0,
                "total": Decimal("0.00"),
            },
        )
        segment["units"] += row["units"]
        segment["total"] += row["total"]
    segment_counts = sorted(
        segment_rollup.values(),
        key=lambda row: (-row["units"], row["vehicle__model__segment"] or ""),
    )
    for row in segment_counts:
        row["segment"] = row["vehicle__model__segment"] or "Sin segmento"

    history_filters = {**cleaned, "start_date": None, "end_date": None}
    history_sales = filtered_sales(user, history_filters, permission_codes=permission_codes)
    reservation_events = _apply_range(
        SaleStatusHistory.objects.filter(
            sale_id__in=history_sales.values("pk"),
            new_status=SaleRecord.Status.RESERVED,
        ),
        cleaned,
    )
    sold_after_reservation = SaleStatusHistory.objects.filter(
        sale_id=OuterRef("sale_id"),
        new_status=SaleRecord.Status.SOLD,
        created_at__gte=OuterRef("created_at"),
        created_at__lt=_day_boundary(cleaned["end_date"] + timedelta(days=1)),
    )
    reservation_rows = reservation_events.annotate(
        converted=Exists(sold_after_reservation)
    ).values_list("sale_id", "converted")
    reserved_sale_ids = set()
    converted_sale_ids = set()
    for sale_id, converted in reservation_rows:
        reserved_sale_ids.add(sale_id)
        if converted:
            converted_sale_ids.add(sale_id)
    reserved_operations = len(reserved_sale_ids)
    converted_reservations = len(converted_sale_ids)
    reservation_conversion = {
        "reservations": reserved_operations,
        "converted": converted_reservations,
        "rate": round(converted_reservations / reserved_operations * 100, 1) if reserved_operations else None,
        "basis": "Operaciones que entraron en reservado durante el periodo y registraron transición a vendido hasta su fecha final.",
    }
    period_days = (cleaned["end_date"] - cleaned["start_date"]).days + 1
    previous = {
        **cleaned,
        "start_date": cleaned["start_date"] - timezone.timedelta(days=period_days),
        "end_date": cleaned["start_date"] - timezone.timedelta(days=1),
    }
    previous_sales = filtered_sales(user, previous, permission_codes=permission_codes).filter(status=SaleRecord.Status.SOLD)
    previous_total = previous_sales.aggregate(total=Coalesce(Sum("total"), Decimal("0.00")))["total"]
    sales_change = round((sales_summary["total"] - previous_total) / previous_total * 100, 1) if previous_total else None
    inventory_data = inventory_intelligence_data(user, cleaned, permission_codes=permission_codes)
    billing_data = billing_analytics_data(user, cleaned, permission_codes=permission_codes)
    inventory_summary = inventory_data["inventory_profitability"]
    customer_count = sum(row["count"] for row in crm_data["customer_statuses"])
    activity_count = sum(row["count"] for row in crm_data["activity_by_type"])
    ticket_average = (
        (sales_summary["total"] / sales_summary["count"]).quantize(Decimal("0.01"))
        if sales_summary["count"]
        else Decimal("0.00")
    )
    executive_summary = {
        "period_start": cleaned["start_date"],
        "period_end": cleaned["end_date"],
        "cards": [
            {
                "key": "sold_sales",
                "label": "Ventas en estado vendido",
                "value": sales_summary["count"],
                "kind": "number",
                "requires": ("sales",),
                "basis": "Operaciones no anuladas registradas en el periodo y actualmente vendidas.",
            },
            {
                "key": "sales_value",
                "label": "Valor de ventas registradas",
                "value": sales_summary["total"],
                "kind": "currency",
                "requires": ("revenue",),
                "basis": "Suma del total de cada venta; no representa cobros ni utilidad.",
            },
            {
                "key": "ticket_average",
                "label": "Ticket promedio",
                "value": ticket_average,
                "kind": "currency",
                "requires": ("sales", "revenue"),
                "basis": "Valor de ventas dividido para ventas en estado vendido; cero cuando no hay ventas.",
            },
            {
                "key": "payments_received",
                "label": "Cobros confirmados",
                "value": payments_total,
                "kind": "currency",
                "requires": ("revenue",),
                "basis": "Pagos confirmados por su fecha de cobro; se muestran separados de las ventas.",
            },
            {
                "key": "outstanding_balance",
                "label": "Saldos pendientes",
                "value": balance_total,
                "kind": "currency",
                "requires": ("revenue",),
                "basis": "Saldo registrado en operaciones reservadas, aprobadas o vendidas del periodo.",
            },
            {
                "key": "active_reservations",
                "label": "Reservas activas",
                "value": status_counts.get(SaleRecord.Status.RESERVED, 0),
                "kind": "number",
                "requires": ("sales",),
                "basis": "Operaciones registradas en el periodo cuyo estado actual es reservado.",
            },
            {
                "key": "available_vehicles",
                "label": "Vehículos disponibles",
                "value": inventory_data["vehicle_inventory"]["available"],
                "kind": "number",
                "requires": ("inventory",),
                "basis": "Unidades disponibles dentro del alcance de sucursales del usuario.",
            },
            {
                "key": "open_prospects",
                "label": "Prospectos abiertos",
                "value": lead_metrics["active_prospects"],
                "kind": "number",
                "requires": ("crm",),
                "basis": "Leads del periodo que no están ganados ni perdidos.",
            },
        ],
        "sales_change": sales_change,
        "comparison_basis": "Periodo anterior inmediato de igual número de días.",
        "profit_note": "No se calcula beneficio bruto vehicular sin un coste de adquisición verificable por unidad.",
    }
    return {
        "metrics": {
            "total": total, "open": lead_metrics["active_prospects"], "won": won, "lost": lost, "conversion": conversion,
            "close_rate": close_rate, "overdue": overdue, "quotes": quote_count, "test_drives": test_drive_count,
            "interactions": interaction_count, "sales_count": sales_summary["count"],
            "sales_total": sales_summary["total"], "payments_total": payments_total,
            "balance_total": balance_total, "customers": customer_count,
            "active_prospects": crm_data["crm_stage_summary"]["active_prospects"],
            "reservations": crm_data["crm_stage_summary"]["reservations"],
            "derived_sales": crm_data["crm_stage_summary"]["derived_sales"],
            "linked_customers": crm_data["crm_stage_summary"]["linked_customers"],
            "stock_records": inventory_summary["stock_records"],
            "stock_units": inventory_summary["stock_units"],
            "low_stock": inventory_summary["low_stock"],
            "activities": activity_count,
            "previous_sales_total": previous_total, "sales_change": sales_change,
        },
        "funnel": funnel, "vehicles": vehicles, "cities": cities, "sources": sources,
        "source_chart": source_chart, "advisors": advisors,
        "sales_trend": sales_trend,
        "monthly_sales_trend": monthly_sales_trend,
        "analytics_period": {
            "start": cleaned["start_date"],
            "end": cleaned["end_date"],
        },
        "trend_granularity": granularity,
        "trend_granularity_label": {
            "day": "diaria",
            "month": "mensual",
            "quarter": "trimestral",
            "year": "anual",
        }[granularity],
        "branch_performance": branch_performance,
        "operations_by_status": operations_by_status,
        "operations_by_kind": operations_by_kind,
        "sales_by_advisor": sales_by_advisor,
        "top_sold_vehicles": top_sold_vehicles,
        "sales_by_segment": segment_counts,
        "reservation_conversion": reservation_conversion,
        "recent_leads": leads[:10], "recent_activity": activities.select_related("lead", "created_by")[:10],
        "executive_summary": executive_summary,
        **crm_data,
        **billing_data,
        **inventory_data,
    }
