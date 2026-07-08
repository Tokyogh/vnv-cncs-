from rest_framework import serializers

from apps.customers.models import Customer, CustomerNote, CustomerVehicleInterest


class CustomerSerializer(serializers.ModelSerializer):
    display_name = serializers.CharField(read_only=True)
    primary_contact = serializers.CharField(read_only=True)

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
    class Meta:
        model = CustomerNote
        fields = ["id", "customer", "note_type", "title", "body", "is_important", "created_by", "created_at"]
        read_only_fields = ["created_by", "created_at"]


class CustomerVehicleInterestSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerVehicleInterest
        fields = ["id", "customer", "vehicle", "brand", "model_name", "year_from", "year_to", "budget_min", "budget_max", "status", "notes", "created_by", "created_at"]
        read_only_fields = ["created_by", "created_at"]
