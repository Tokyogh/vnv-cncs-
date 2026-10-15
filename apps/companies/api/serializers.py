"""REST serializers and API validation for the companies domain."""

from rest_framework import serializers
from apps.companies.models import Company


class CompanySerializer(serializers.ModelSerializer):
    branch_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Company
        fields = [
            "id",
            "legal_name",
            "commercial_name",
            "ruc",
            "email",
            "phone",
            "address",
            "primary_color",
            "secondary_color",
            "is_active",
            "branch_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
