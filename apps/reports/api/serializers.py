from rest_framework import serializers

from apps.accounts.scopes import accessible_branches_queryset
from apps.branches.models import Branch


class ReportFilterSerializer(serializers.Serializer):
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)
    branch = serializers.PrimaryKeyRelatedField(queryset=Branch.objects.none(), required=False)
    q = serializers.CharField(required=False, allow_blank=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        self.fields["branch"].queryset = accessible_branches_queryset(
            getattr(request, "user", None),
            permission_codes=("reports.view",),
        )

    def validate(self, attrs):
        attrs = super().validate(attrs)
        if attrs.get("start_date") and attrs.get("end_date") and attrs["start_date"] > attrs["end_date"]:
            raise serializers.ValidationError("La fecha desde no puede ser posterior a la fecha hasta.")
        return attrs
