from __future__ import annotations

from django.db.models import Count, Q, Sum

from apps.documents.models import DocumentCategory, PrivateDocument, ReusableAsset


def document_categories_queryset():
    return DocumentCategory.objects.filter(is_active=True).order_by("scope", "name")


def reusable_assets_queryset(*, query="", asset_type="", visibility=""):
    qs = ReusableAsset.objects.filter(is_deleted=False).select_related("branch", "uploaded_by")
    if query:
        qs = qs.filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(original_name__icontains=query) | Q(file_hash__icontains=query))
    if asset_type:
        qs = qs.filter(asset_type=asset_type)
    if visibility:
        qs = qs.filter(visibility=visibility)
    return qs.order_by("-created_at")


def private_documents_queryset(*, query="", document_type="", status="", branch=None):
    qs = PrivateDocument.objects.filter(is_deleted=False).select_related("category", "branch", "customer", "vehicle", "sale", "uploaded_by")
    if query:
        qs = qs.filter(
            Q(title__icontains=query)
            | Q(original_name__icontains=query)
            | Q(notes__icontains=query)
            | Q(customer__first_name__icontains=query)
            | Q(customer__last_name__icontains=query)
            | Q(customer__business_name__icontains=query)
            | Q(customer__identification_number__icontains=query)
            | Q(vehicle__internal_code__icontains=query) | Q(vehicle__vin__icontains=query)
            | Q(vehicle__plate__icontains=query)
            | Q(sale__number__icontains=query)
        )
    if document_type:
        qs = qs.filter(document_type=document_type)
    if status:
        qs = qs.filter(status=status)
    if branch:
        qs = qs.filter(branch=branch)
    return qs.order_by("-created_at")


def document_dashboard_metrics():
    private_qs = PrivateDocument.objects.filter(is_deleted=False)
    asset_qs = ReusableAsset.objects.filter(is_deleted=False)
    return {
        "private_documents": private_qs.count(),
        "confidential_documents": private_qs.filter(is_confidential=True).count(),
        "public_assets": asset_qs.filter(visibility=ReusableAsset.Visibility.PUBLIC, is_active=True).count(),
        "storage_bytes": (private_qs.aggregate(total=Sum("size_bytes"))["total"] or 0) + (asset_qs.aggregate(total=Sum("size_bytes"))["total"] or 0),
    }


def recent_documents(limit=8):
    return private_documents_queryset()[:limit]


def recent_assets(limit=8):
    return reusable_assets_queryset()[:limit]
