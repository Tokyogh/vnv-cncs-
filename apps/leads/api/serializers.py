from rest_framework import serializers

from apps.accounts.scopes import accessible_branch_ids
from apps.customers.selectors import accessible_customer_queryset
from apps.leads.models import Lead, LeadActivity, TestDrive
from apps.leads.selectors import (
    accessible_lead_advisors_queryset,
    accessible_lead_branches_queryset,
    accessible_lead_vehicles_queryset,
    scoped_lead_queryset,
)
from apps.sales.selectors import accessible_sales_queryset


LEAD_MANAGE_PERMISSION_CODES = ("leads.manage",)


def _request_user(serializer):
    request = serializer.context.get("request")
    return getattr(request, "user", None)


class LeadSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    priority_display = serializers.CharField(source="get_priority_display", read_only=True)
    request_type_display = serializers.CharField(source="get_request_type_display", read_only=True)
    vehicle_label = serializers.CharField(source="vehicle_interest_label", read_only=True)

    def get_fields(self):
        fields = super().get_fields()
        user = _request_user(self)
        fields["customer"].queryset = accessible_customer_queryset(
            user, permission_codes=LEAD_MANAGE_PERMISSION_CODES
        )
        fields["vehicle"].queryset = accessible_lead_vehicles_queryset(
            user, permission_codes=LEAD_MANAGE_PERMISSION_CODES
        )
        fields["branch"].queryset = accessible_lead_branches_queryset(
            user, permission_codes=LEAD_MANAGE_PERMISSION_CODES
        )
        fields["assigned_advisor"].queryset = accessible_lead_advisors_queryset(
            user, permission_codes=LEAD_MANAGE_PERMISSION_CODES
        )
        fields["linked_sale"].queryset = accessible_sales_queryset(user)
        if accessible_branch_ids(user, permission_codes=LEAD_MANAGE_PERMISSION_CODES) is not None:
            fields["branch"].required = True
            fields["branch"].allow_null = False
        return fields

    class Meta:
        model = Lead
        fields = [
            "id", "public_id", "code", "request_type", "request_type_display", "status", "status_display", "priority",
            "priority_display", "source", "full_name", "email", "phone", "whatsapp", "city", "province",
            "preferred_contact_method", "customer", "vehicle", "vehicle_label", "branch", "assigned_advisor", "linked_sale",
            "interested_brand", "interested_model", "budget_min", "budget_max", "expected_purchase_date", "message",
            "internal_notes", "lost_reason", "score", "last_contact_at", "next_follow_up_at", "closed_at", "created_at", "updated_at",
        ]
        read_only_fields = ["public_id", "code", "score", "created_at", "updated_at"]


class LeadActivitySerializer(serializers.ModelSerializer):
    def get_fields(self):
        fields = super().get_fields()
        fields["lead"].queryset = scoped_lead_queryset(
            _request_user(self), permission_codes=LEAD_MANAGE_PERMISSION_CODES
        )
        return fields

    class Meta:
        model = LeadActivity
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]


class TestDriveSerializer(serializers.ModelSerializer):
    def get_fields(self):
        fields = super().get_fields()
        user = _request_user(self)
        fields["lead"].queryset = scoped_lead_queryset(
            user, permission_codes=LEAD_MANAGE_PERMISSION_CODES
        )
        fields["vehicle"].queryset = accessible_lead_vehicles_queryset(
            user, permission_codes=LEAD_MANAGE_PERMISSION_CODES
        )
        fields["branch"].queryset = accessible_lead_branches_queryset(
            user, permission_codes=LEAD_MANAGE_PERMISSION_CODES
        )
        fields["advisor"].queryset = accessible_lead_advisors_queryset(
            user, permission_codes=LEAD_MANAGE_PERMISSION_CODES
        )
        return fields

    class Meta:
        model = TestDrive
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]
