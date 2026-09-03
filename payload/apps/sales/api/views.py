from django.core.exceptions import ValidationError
from django.utils.dateparse import parse_datetime
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import BasePermission
from rest_framework.response import Response

from apps.sales.api.serializers import (
    SaleLineSerializer,
    SalePaymentSerializer,
    SaleRecordSerializer,
    SaleStatusHistorySerializer,
)
from apps.sales.models import SaleLine, SalePayment, SaleStatusHistory
from apps.sales.selectors import accessible_sales_queryset
from apps.sales.services import cancel_sale, confirm_sale, reserve_sale


class SalesApiPermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        # Let DRF return the correct 405 contract for authenticated callers;
        # the viewset itself has no update/delete handlers enabled.
        if request.method not in ("GET", "HEAD", "OPTIONS", "POST"):
            return True
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return any(
                user.has_perm_code(code)
                for code in ("sales.quote", "sales.reserve", "sales.sell")
            )
        if view.action == "reserve":
            return user.has_perm_code("sales.reserve")
        if view.action in {"confirm", "payments"}:
            return user.has_perm_code("sales.sell")
        if view.action == "cancel":
            return user.has_perm_code("sales.quote") or user.has_perm_code("sales.reserve")
        if view.action == "create":
            return user.has_perm_code("sales.quote")
        return False


class SaleRecordViewSet(viewsets.ModelViewSet):
    """Commercial API with explicit transitions.

    Direct update/delete methods are intentionally disabled. State changes must
    pass through audited service actions so API clients cannot bypass stock,
    branch, reservation or payment rules.
    """

    serializer_class = SaleRecordSerializer
    permission_classes = [SalesApiPermission]
    http_method_names = ["get", "post", "head", "options"]
    filterset_fields = ["kind", "status", "branch", "customer", "vehicle"]
    search_fields = [
        "number",
        "customer__first_name",
        "customer__last_name",
        "customer__business_name",
        "customer__identification_number",
        "vehicle__vin",
        "vehicle__plate",
    ]
    ordering_fields = ["created_at", "total", "status"]

    def get_queryset(self):
        return (
            accessible_sales_queryset(self.request.user)
            .select_related(
                "customer",
                "branch",
                "advisor",
                "vehicle",
                "vehicle__brand",
                "vehicle__model",
            )
            .prefetch_related("lines", "payments")
        )

    @action(detail=True, methods=["post"])
    def reserve(self, request, pk=None):
        sale = self.get_object()
        raw_expiry = request.data.get("reserved_until")
        reserved_until = parse_datetime(raw_expiry) if raw_expiry else None
        if raw_expiry and reserved_until is None:
            return Response(
                {"detail": "La fecha de vencimiento de reserva no es válida."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            sale = reserve_sale(
                actor=request.user,
                sale=sale,
                reserved_until=reserved_until,
                note=request.data.get("note", ""),
            )
        except ValidationError as exc:
            return Response({"detail": "; ".join(exc.messages)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(self.get_serializer(sale).data)

    @action(detail=True, methods=["post"])
    def confirm(self, request, pk=None):
        sale = self.get_object()
        try:
            sale = confirm_sale(actor=request.user, sale=sale, note=request.data.get("note", ""))
        except ValidationError as exc:
            return Response({"detail": "; ".join(exc.messages)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(self.get_serializer(sale).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        sale = self.get_object()
        try:
            sale = cancel_sale(actor=request.user, sale=sale, note=request.data.get("note", ""))
        except ValidationError as exc:
            return Response({"detail": "; ".join(exc.messages)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(self.get_serializer(sale).data)


class SaleLineViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SaleLineSerializer
    permission_classes = [SalesApiPermission]
    filterset_fields = ["sale", "item"]
    search_fields = ["sale__number", "description", "item__sku", "item__name"]

    def get_queryset(self):
        sale_ids = accessible_sales_queryset(self.request.user).values("pk")
        return SaleLine.objects.filter(sale_id__in=sale_ids).select_related("sale", "item")


class SalePaymentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SalePaymentSerializer
    permission_classes = [SalesApiPermission]
    filterset_fields = ["sale", "method", "status"]
    search_fields = ["sale__number", "reference"]

    def get_queryset(self):
        sale_ids = accessible_sales_queryset(self.request.user).values("pk")
        return SalePayment.objects.filter(sale_id__in=sale_ids).select_related("sale", "received_by")


class SaleStatusHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SaleStatusHistorySerializer
    permission_classes = [SalesApiPermission]
    filterset_fields = ["sale", "new_status"]

    def get_queryset(self):
        sale_ids = accessible_sales_queryset(self.request.user).values("pk")
        return SaleStatusHistory.objects.filter(sale_id__in=sale_ids).select_related("sale", "changed_by")
