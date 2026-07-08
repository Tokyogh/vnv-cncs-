from __future__ import annotations

from django.db.models import Count, F, Q, Sum

from apps.inventory.models import BranchStock, InventoryCategory, InventoryItem, StockMovement


def inventory_item_queryset(*, query: str = "", status: str = "", item_type: str = "", category=None):
    qs = (
        InventoryItem.objects.filter(is_deleted=False)
        .select_related("category", "created_by")
        .annotate(total_stock_amount=Sum("stock_records__quantity"), branch_count=Count("stock_records", distinct=True))
    )
    if query:
        qs = qs.filter(Q(name__icontains=query) | Q(sku__icontains=query) | Q(description__icontains=query) | Q(category__name__icontains=query))
    if status:
        qs = qs.filter(status=status)
    if item_type:
        qs = qs.filter(item_type=item_type)
    if category:
        qs = qs.filter(category=category)
    return qs.order_by("name")


def active_categories_queryset():
    return InventoryCategory.objects.filter(is_active=True).select_related("parent").order_by("name")


def inventory_item_detail_queryset():
    return InventoryItem.objects.filter(is_deleted=False).select_related("category", "created_by").prefetch_related("stock_records__branch")


def stock_by_branch_queryset(item=None, branch=None):
    qs = BranchStock.objects.select_related("item", "branch", "item__category").filter(item__is_deleted=False)
    if item is not None:
        qs = qs.filter(item=item)
    if branch is not None:
        qs = qs.filter(branch=branch)
    return qs.order_by("branch__company__commercial_name", "branch__name", "item__name")


def low_stock_queryset():
    return (
        BranchStock.objects.select_related("item", "item__category", "branch", "branch__company")
        .filter(item__is_deleted=False, item__status=InventoryItem.Status.ACTIVE, item__track_stock=True, minimum_stock__gt=0, quantity__lte=F("minimum_stock"))
        .order_by("quantity", "item__name")
    )



def stock_movements_queryset(*, item=None, branch=None, movement_type: str = "", query: str = ""):
    qs = StockMovement.objects.select_related("item", "branch", "destination_branch", "created_by", "item__category")
    if item is not None:
        qs = qs.filter(item=item)
    if branch is not None:
        qs = qs.filter(Q(branch=branch) | Q(destination_branch=branch))
    if movement_type:
        qs = qs.filter(movement_type=movement_type)
    if query:
        qs = qs.filter(Q(item__sku__icontains=query) | Q(item__name__icontains=query) | Q(reference__icontains=query) | Q(reason__icontains=query))
    return qs.order_by("-confirmed_at", "-created_at")


def inventory_metrics():
    stock_qs = BranchStock.objects.filter(item__is_deleted=False, item__track_stock=True)
    low_qs = stock_qs.filter(minimum_stock__gt=0, quantity__lte=F("minimum_stock"))
    return {
        "active_items": InventoryItem.objects.filter(is_deleted=False, status=InventoryItem.Status.ACTIVE).count(),
        "archived_items": InventoryItem.objects.filter(is_deleted=False, status=InventoryItem.Status.ARCHIVED).count(),
        "total_stock": stock_qs.aggregate(total=Sum("quantity"))["total"] or 0,
        "low_stock": low_qs.count(),
        "branches_with_stock": stock_qs.values("branch").distinct().count(),
        "recent_movements": StockMovement.objects.filter(status=StockMovement.Status.CONFIRMED).count(),
    }
