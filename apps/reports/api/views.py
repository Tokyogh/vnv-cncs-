from __future__ import annotations

from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import OpenApiTypes, extend_schema

from apps.branches.models import Branch
from apps.reports.permissions import CanViewReports
from apps.reports.services import get_report_context


def _filters_from_request(request):
    today = timezone.localdate()
    start = request.query_params.get("start_date") or today.replace(day=1).isoformat()
    end = request.query_params.get("end_date") or today.isoformat()
    branch = None
    branch_id = request.query_params.get("branch")
    if branch_id:
        branch = Branch.objects.filter(pk=branch_id, is_active=True).first()
    return {"start_date": timezone.datetime.fromisoformat(start).date(), "end_date": timezone.datetime.fromisoformat(end).date(), "branch": branch, "q": request.query_params.get("q", "")}


class ReportSummaryAPIView(APIView):
    permission_classes = [CanViewReports]

    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        filters = _filters_from_request(request)
        return Response(get_report_context("executive", filters, request.user)["metrics"])


class ReportDetailAPIView(APIView):
    permission_classes = [CanViewReports]

    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request, report_type):
        filters = _filters_from_request(request)
        ctx = get_report_context(report_type, filters, request.user)
        safe = {k: v for k, v in ctx.items() if k != "object_list"}
        return Response(safe)
