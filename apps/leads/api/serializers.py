from rest_framework import serializers

from apps.leads.models import Lead, LeadActivity, TestDrive


class LeadSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    priority_display = serializers.CharField(source="get_priority_display", read_only=True)
    request_type_display = serializers.CharField(source="get_request_type_display", read_only=True)
    vehicle_label = serializers.CharField(source="vehicle_interest_label", read_only=True)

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
    class Meta:
        model = LeadActivity
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]


class TestDriveSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestDrive
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]
