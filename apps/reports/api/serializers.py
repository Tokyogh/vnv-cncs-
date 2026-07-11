from rest_framework import serializers


class ReportFilterSerializer(serializers.Serializer):
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)
    branch = serializers.IntegerField(required=False)
    q = serializers.CharField(required=False, allow_blank=True)
