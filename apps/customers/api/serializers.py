from rest_framework import serializers

from apps.accounts.scopes import accessible_branch_ids
from apps.customers.models import Customer, CustomerNote, CustomerVehicleInterest
from apps.customers.selectors import (
    accessible_customer_advisors_queryset,
    accessible_customer_branches_queryset,
    accessible_customer_queryset,
    accessible_customer_vehicles_queryset,
)


CUSTOMER_MANAGE_PERMISSION_CODES = ("customers.manage",)


def _request_user(serializer):
    request = serializer.context.get("request")
    return getattr(request, "user", None)


class CustomerSerializer(serializers.ModelSerializer):
    display_name = serializers.CharField(read_only=True)
    primary_contact = serializers.CharField(read_only=True)

    def get_fields(self):
        fields = super().get_fields()
        user = _request_user(self)
        fields["assigned_branch"].queryset = accessible_customer_branches_queryset(
            user, permission_codes=CUSTOMER_MANAGE_PERMISSION_CODES
        )
        fields["assigned_advisor"].queryset = accessible_customer_advisors_queryset(
            user, permission_codes=CUSTOMER_MANAGE_PERMISSION_CODES
        )
        if accessible_branch_ids(user, permission_codes=CUSTOMER_MANAGE_PERMISSION_CODES) is not None:
            fields["assigned_branch"].required = True
            fields["assigned_branch"].allow_null = False
        return fields

    class Meta:
        model = Customer
        fields = [
            "id",
            "customer_type",
            "identification_type",
            "identification_number",
            "first_name",
            "last_name",
            "business_name",
            "display_name",
            "email",
            "phone",
            "whatsapp",
            "primary_contact",
            "city",
            "province",
            "preferred_contact_method",
            "source",
            "status",
            "assigned_branch",
            "assigned_advisor",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]


class CustomerNoteSerializer(serializers.ModelSerializer):
    def get_fields(self):
        fields = super().get_fields()
        fields["customer"].queryset = accessible_customer_queryset(
            _request_user(self), permission_codes=CUSTOMER_MANAGE_PERMISSION_CODES
        )
        return fields

    class Meta:
        model = CustomerNote
        fields = ["id", "customer", "note_type", "title", "body", "is_important", "created_by", "created_at"]
        read_only_fields = ["created_by", "created_at"]


class CustomerVehicleInterestSerializer(serializers.ModelSerializer):
    def get_fields(self):
        fields = super().get_fields()
        user = _request_user(self)
        fields["customer"].queryset = accessible_customer_queryset(
            user, permission_codes=CUSTOMER_MANAGE_PERMISSION_CODES
        )
        fields["vehicle"].queryset = accessible_customer_vehicles_queryset(
            user, permission_codes=CUSTOMER_MANAGE_PERMISSION_CODES
        )
        return fields

    class Meta:
        model = CustomerVehicleInterest
        fields = ["id", "customer", "vehicle", "brand", "model_name", "year_from", "year_to", "budget_min", "budget_max", "status", "notes", "created_by", "created_at"]
        read_only_fields = ["created_by", "created_at"]
