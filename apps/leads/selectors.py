from __future__ import annotations

from django.db.models import Q
from django.utils import timezone

from apps.leads.models import Lead


GLOBAL_ROLE_CODES = {"superadmin", "admin_general", "gerente_comercial", "auditor"}


def scoped_lead_queryset(user):
    qs = Lead.objects.filter(is_deleted=False).select_related(
        "vehicle", "vehicle__brand", "vehicle__model", "branch", "assigned_advisor", "customer", "linked_sale"
    ).prefetch_related("activities", "test_drives")
    if user.is_superuser or any(user.has_role(code) for code in GLOBAL_ROLE_CODES):
        return qs
    if user.has_role("vendedor"):
        scope = Q(assigned_advisor=user)
        if user.branch_id:
            scope |= Q(assigned_advisor__isnull=True, branch_id=user.branch_id)
        return qs.filter(scope)
    if user.branch_id:
        return qs.filter(Q(branch_id=user.branch_id) | Q(assigned_advisor=user))
    return qs.filter(assigned_advisor=user)


def filtered_lead_queryset(user, cleaned: dict):
    qs = scoped_lead_queryset(user)
    q = (cleaned.get("q") or "").strip()
    if q:
        qs = qs.filter(
            Q(code__icontains=q) | Q(full_name__icontains=q) | Q(email__icontains=q) | Q(phone__icontains=q)
            | Q(whatsapp__icontains=q) | Q(city__icontains=q) | Q(vehicle__internal_code__icontains=q)
            | Q(vehicle__brand__name__icontains=q) | Q(vehicle__model__name__icontains=q)
        )
    for key in ["status", "priority", "source", "request_type"]:
        if cleaned.get(key):
            qs = qs.filter(**{key: cleaned[key]})
    if cleaned.get("branch"):
        qs = qs.filter(branch=cleaned["branch"])
    if cleaned.get("advisor"):
        qs = qs.filter(assigned_advisor=cleaned["advisor"])
    if cleaned.get("overdue"):
        qs = qs.filter(next_follow_up_at__lt=timezone.now()).exclude(status__in=[Lead.Status.WON, Lead.Status.LOST])
    return qs.order_by("-priority", "next_follow_up_at", "-created_at")


def lead_detail_queryset(user):
    return scoped_lead_queryset(user).prefetch_related("activities__created_by", "test_drives__vehicle", "test_drives__advisor")


def pipeline_columns(user):
    qs = scoped_lead_queryset(user).exclude(status=Lead.Status.LOST).order_by("-score", "next_follow_up_at", "-created_at")
    return [{"code": code, "label": label, "leads": qs.filter(status=code)[:80], "count": qs.filter(status=code).count()} for code, label in Lead.Status.choices if code != Lead.Status.LOST]


def lead_metrics(user):
    qs = scoped_lead_queryset(user)
    open_qs = qs.exclude(status__in=[Lead.Status.WON, Lead.Status.LOST])
    return {
        "total": qs.count(),
        "new": qs.filter(status=Lead.Status.NEW).count(),
        "open": open_qs.count(),
        "won": qs.filter(status=Lead.Status.WON).count(),
        "lost": qs.filter(status=Lead.Status.LOST).count(),
        "overdue": open_qs.filter(next_follow_up_at__lt=timezone.now()).count(),
        "unassigned": open_qs.filter(assigned_advisor__isnull=True).count(),
    }
