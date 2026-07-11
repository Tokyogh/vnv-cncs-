from django.utils.dateparse import parse_date
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ReadOnlyModelViewSet
from drf_spectacular.utils import OpenApiTypes, extend_schema

from apps.analytics.api.serializers import VehicleInteractionSerializer
from apps.analytics.models import VehicleInteraction
from apps.analytics.selectors import commercial_dashboard_data, filtered_commercial_leads, filtered_interactions


class VehicleInteractionViewSet(ReadOnlyModelViewSet):
    queryset = VehicleInteraction.objects.none()
    serializer_class = VehicleInteractionSerializer
    filterset_fields = ["event_type", "vehicle", "lead", "branch", "city", "utm_source"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not getattr(self.request.user, "is_authenticated", False):
            return self.queryset
        if not self.request.user.has_perm_code("analytics.view"):
            return filtered_interactions(self.request.user, {}).none()
        return filtered_interactions(self.request.user, {})


class CommercialAnalyticsSummaryAPIView(APIView):
    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        if not request.user.has_perm_code("analytics.view"):
            return Response({"detail": "No autorizado."}, status=403)
        cleaned = {
            "start_date": parse_date(request.GET.get("start_date", "")),
            "end_date": parse_date(request.GET.get("end_date", "")),
            "source": request.GET.get("source", ""),
            "branch": None,
            "advisor": None,
        }
        data = commercial_dashboard_data(request.user, cleaned)
        return Response({key: value for key, value in data.items() if key != "recent_leads"})


class CommercialLeadDatasetAPIView(APIView):
    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        if not request.user.has_perm_code("analytics.export"):
            return Response({"detail": "No autorizado."}, status=403)
        cleaned = {
            "start_date": parse_date(request.GET.get("start_date", "")),
            "end_date": parse_date(request.GET.get("end_date", "")),
            "source": request.GET.get("source", ""),
            "branch": None,
            "advisor": None,
        }
        rows = filtered_commercial_leads(request.user, cleaned)[:10000]
        return Response([
            {
                "lead_code": lead.code, "created_at": lead.created_at, "status": lead.status, "priority": lead.priority,
                "source": lead.source, "request_type": lead.request_type, "city": lead.city, "province": lead.province,
                "branch_id": lead.branch_id, "advisor_id": lead.assigned_advisor_id, "vehicle_id": lead.vehicle_id,
                "vehicle_code": lead.vehicle.internal_code if lead.vehicle else "", "score": lead.score,
                "customer_id": lead.customer_id, "sale_id": lead.linked_sale_id, "won": lead.status == "won",
            }
            for lead in rows
        ])
