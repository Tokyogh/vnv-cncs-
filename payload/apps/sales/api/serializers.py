from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from apps.sales.models import SaleLine, SalePayment, SaleRecord, SaleStatusHistory
from apps.sales.services import create_sale_from_data


class SaleLineSerializer(serializers.ModelSerializer):
    item_label = serializers.CharField(source="item.__str__", read_only=True)

    class Meta:
        model = SaleLine
        fields = [
            "id",
            "sale",
            "item",
            "item_label",
            "description",
            "quantity",
            "unit_price",
            "discount_amount",
            "line_subtotal",
            "line_total",
            "reserved_quantity",
            "fulfilled_quantity",
            "notes",
            "created_at",
        ]
        read_only_fields = ["line_subtotal", "line_total", "reserved_quantity", "fulfilled_quantity", "created_at"]


class SalePaymentSerializer(serializers.ModelSerializer):
    received_by_label = serializers.CharField(source="received_by.get_full_name", read_only=True)

    class Meta:
        model = SalePayment
        fields = ["id", "sale", "method", "status", "amount", "reference", "paid_at", "received_by", "received_by_label", "notes", "created_at"]
        read_only_fields = ["received_by", "received_by_label", "created_at"]


class SaleStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_label = serializers.CharField(source="changed_by.get_full_name", read_only=True)

    class Meta:
        model = SaleStatusHistory
        fields = ["id", "sale", "previous_status", "new_status", "changed_by", "changed_by_label", "note", "metadata", "created_at"]
        read_only_fields = fields


class SaleRecordSerializer(serializers.ModelSerializer):
    customer_label = serializers.CharField(source="customer.display_name", read_only=True)
    branch_label = serializers.CharField(source="branch.name", read_only=True)
    vehicle_label = serializers.CharField(source="vehicle.__str__", read_only=True)
    lines = SaleLineSerializer(many=True, read_only=True)
    payments = SalePaymentSerializer(many=True, read_only=True)

    class Meta:
        model = SaleRecord
        fields = [
            "id",
            "number",
            "kind",
            "status",
            "customer",
            "customer_label",
            "branch",
            "branch_label",
            "advisor",
            "vehicle",
            "vehicle_label",
            "source",
            "vehicle_price",
            "vehicle_discount",
            "line_subtotal",
            "discount_total",
            "subtotal",
            "tax_rate",
            "tax_total",
            "total",
            "amount_paid",
            "balance_due",
            "valid_until",
            "reserved_until",
            "closed_at",
            "notes",
            "internal_notes",
            "lines",
            "payments",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "number",
            "status",
            "line_subtotal",
            "discount_total",
            "subtotal",
            "tax_total",
            "total",
            "amount_paid",
            "balance_due",
            "closed_at",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        request = self.context.get("request")
        actor = request.user if request and request.user.is_authenticated else None
        branch = attrs.get("branch") or getattr(self.instance, "branch", None)
        kind = attrs.get("kind") or getattr(self.instance, "kind", SaleRecord.Kind.QUOTE)
        customer = attrs.get("customer") or getattr(self.instance, "customer", None)
        vehicle = attrs.get("vehicle") or getattr(self.instance, "vehicle", None)
        advisor = attrs.get("advisor") or getattr(self.instance, "advisor", None)

        required_code = {
            SaleRecord.Kind.RESERVATION: "sales.reserve",
            SaleRecord.Kind.SALE: "sales.sell",
        }.get(kind, "sales.quote")
        if not actor or not branch or not actor.has_perm_code(required_code, branch=branch):
            raise serializers.ValidationError({"branch": "No tienes permiso para operar en esta sucursal."})
        if customer and customer.assigned_branch_id and customer.assigned_branch_id != branch.id:
            raise serializers.ValidationError({"customer": "El cliente está asignado a otra sucursal."})
        if vehicle:
            if vehicle.branch_id != branch.id:
                raise serializers.ValidationError({"vehicle": "El vehículo pertenece a otra sucursal."})
            if vehicle.status != vehicle.Status.AVAILABLE:
                raise serializers.ValidationError({"vehicle": "El vehículo no está disponible."})
        if advisor and not any(
            advisor.has_perm_code(code, branch=branch)
            for code in ("sales.quote", "sales.reserve", "sales.sell")
        ):
            raise serializers.ValidationError({"advisor": "El asesor no tiene un rol comercial activo en esta sucursal."})
        return attrs

    def create(self, validated_data):
        request = self.context.get("request")
        actor = request.user if request and request.user.is_authenticated else None
        try:
            return create_sale_from_data(
                actor=actor,
                validated_data=validated_data,
                history_note="Operación creada desde API",
            )
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"detail": exc.messages}) from exc
