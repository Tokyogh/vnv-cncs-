from __future__ import annotations

from decimal import Decimal

from django.db.models import Count, Q, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone

from apps.accounts.scopes import scope_queryset_to_user_branches
from apps.analytics.models import VehicleInteraction
from apps.leads.models import Lead
from apps.leads.selectors import scoped_lead_queryset
from apps.sales.models import SaleRecord


ANALYTICS_SCOPE_PERMISSIONS = ("analytics.view", "analytics.export")


def _apply_range(qs, cleaned, field="created_at"):
    start = cleaned.get("start_date")
    end = cleaned.get("end_date")
    if start:
        qs = qs.filter(**{f"{field}__date__gte": start})
    if end:
        qs = qs.filter(**{f"{field}__date__lte": end})
    return qs


def filtered_commercial_leads(user, cleaned):
    qs = _apply_range(scoped_lead_queryset(user, permission_codes=ANALYTICS_SCOPE_PERMISSIONS), cleaned)
    if cleaned.get("branch"):
        qs = qs.filter(branch=cleaned["branch"])
    if cleaned.get("advisor"):
        qs = qs.filter(assigned_advisor=cleaned["advisor"])
    if cleaned.get("source"):
        qs = qs.filter(source=cleaned["source"])
    return qs


def filtered_interactions(user, cleaned):
    qs = VehicleInteraction.objects.select_related("vehicle", "vehicle__brand", "vehicle__model", "branch", "lead")
    qs = _apply_range(
        scope_queryset_to_user_branches(
            qs,
            user=user,
            permission_codes=ANALYTICS_SCOPE_PERMISSIONS,
        ),
        cleaned,
    )
    if cleaned.get("branch"):
        qs = qs.filter(branch=cleaned["branch"])
    return qs


def commercial_dashboard_data(user, cleaned):
    leads = filtered_commercial_leads(user, cleaned)
    interactions = filtered_interactions(user, cleaned)
    total = leads.count()
    won = leads.filter(status=Lead.Status.WON).count()
    lost = leads.filter(status=Lead.Status.LOST).count()
    decided = won + lost
    conversion = round((won / total * 100), 1) if total else 0
    close_rate = round((won / decided * 100), 1) if decided else 0
    open_leads = leads.exclude(status__in=[Lead.Status.WON, Lead.Status.LOST])
    overdue = open_leads.filter(next_follow_up_at__lt=timezone.now()).count()
    quote_count = leads.filter(Q(status=Lead.Status.QUOTED) | Q(linked_sale__isnull=False)).distinct().count()
    test_drive_count = leads.filter(test_drives__isnull=False).distinct().count()

    funnel = [{"code": code, "label": label, "count": leads.filter(status=code).count()} for code, label in Lead.Status.choices]
    max_funnel = max([row["count"] for row in funnel] or [1])
    for row in funnel:
        row["percent"] = round(row["count"] / max_funnel * 100, 1) if max_funnel else 0

    vehicles = list(
        leads.filter(vehicle__isnull=False)
        .values("vehicle_id", "vehicle__internal_code", "vehicle__brand__name", "vehicle__model__name", "vehicle__year")
        .annotate(leads=Count("id"), won=Count("id", filter=Q(status=Lead.Status.WON)))
        .order_by("-leads", "vehicle__brand__name")[:12]
    )
    click_map = {
        row["vehicle_id"]: row["clicks"]
        for row in interactions.filter(vehicle__isnull=False).values("vehicle_id").annotate(clicks=Count("id"))
    }
    for row in vehicles:
        row["clicks"] = click_map.get(row["vehicle_id"], 0)
        row["conversion"] = round(row["won"] / row["leads"] * 100, 1) if row["leads"] else 0

    cities = list(
        leads.exclude(city="").values("city", "province").annotate(leads=Count("id"), won=Count("id", filter=Q(status=Lead.Status.WON))).order_by("-leads", "city")[:15]
    )
    sources = list(
        leads.values("source").annotate(leads=Count("id"), won=Count("id", filter=Q(status=Lead.Status.WON))).order_by("-leads")
    )
    source_labels = dict(Lead.Source.choices)
    for row in sources:
        row["label"] = source_labels.get(row["source"], row["source"])
        row["conversion"] = round(row["won"] / row["leads"] * 100, 1) if row["leads"] else 0

    advisors = list(
        leads.filter(assigned_advisor__isnull=False)
        .values("assigned_advisor_id", "assigned_advisor__username", "assigned_advisor__first_name", "assigned_advisor__last_name")
        .annotate(leads=Count("id"), won=Count("id", filter=Q(status=Lead.Status.WON)), quotes=Count("id", filter=Q(linked_sale__isnull=False)))
        .order_by("-won", "-leads")[:15]
    )
    for row in advisors:
        row["display"] = " ".join(filter(None, [row["assigned_advisor__first_name"], row["assigned_advisor__last_name"]])) or row["assigned_advisor__username"]
        row["conversion"] = round(row["won"] / row["leads"] * 100, 1) if row["leads"] else 0

    sale_ids = leads.exclude(linked_sale__isnull=True).values_list("linked_sale_id", flat=True)
    sales_total = SaleRecord.objects.filter(pk__in=sale_ids, status=SaleRecord.Status.SOLD).aggregate(total=Coalesce(Sum("total"), Decimal("0.00")))["total"]
    return {
        "metrics": {
            "total": total, "open": open_leads.count(), "won": won, "lost": lost, "conversion": conversion,
            "close_rate": close_rate, "overdue": overdue, "quotes": quote_count, "test_drives": test_drive_count,
            "interactions": interactions.count(), "sales_total": sales_total,
        },
        "funnel": funnel, "vehicles": vehicles, "cities": cities, "sources": sources, "advisors": advisors,
        "recent_leads": leads[:10],
    }
