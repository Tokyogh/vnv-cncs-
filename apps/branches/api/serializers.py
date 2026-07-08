from rest_framework import serializers
from apps.branches.models import Branch


class BranchSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.commercial_name", read_only=True)
    user_count = serializers.IntegerField(read_only=True)
    vehicle_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Branch
        fields = [
            "id",
            "company",
            "company_name",
            "name",
            "code",
            "branch_type",
            "city",
            "address",
            "phone",
            "email",
            "is_public",
            "is_active",
            "user_count",
            "vehicle_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
