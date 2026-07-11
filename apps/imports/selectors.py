from __future__ import annotations

from django.db.models import Count, Q, Sum

from apps.imports.models import ImportBatch


def import_batch_queryset(*, user=None):
    return ImportBatch.objects.select_related("uploaded_by", "confirmed_by", "default_branch").all()


def filter_import_batches(form):
    qs = import_batch_queryset()
    if form.is_valid():
        import_type = form.cleaned_data.get("import_type")
        status = form.cleaned_data.get("status")
        q = form.cleaned_data.get("q")
        if import_type:
            qs = qs.filter(import_type=import_type)
        if status:
            qs = qs.filter(status=status)
        if q:
            qs = qs.filter(Q(original_filename__icontains=q) | Q(file_hash__icontains=q) | Q(uploaded_by__username__icontains=q) | Q(uploaded_by__email__icontains=q))
    return qs


def imports_dashboard_context():
    qs = ImportBatch.objects.all()
    return {
        "total_batches": qs.count(),
        "completed_batches": qs.filter(status=ImportBatch.Status.COMPLETED).count(),
        "failed_batches": qs.filter(status=ImportBatch.Status.FAILED).count(),
        "rows_processed": qs.aggregate(total=Sum("total_rows"))["total"] or 0,
        "recent_batches": qs.select_related("uploaded_by", "default_branch")[:8],
        "by_type": qs.values("import_type").annotate(count=Count("id")).order_by("import_type"),
    }
