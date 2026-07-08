from rest_framework import viewsets

from apps.accounts.permissions import require_perm_code
from apps.companies.api.serializers import CompanySerializer
from apps.companies.selectors import company_list_queryset


class CompanyViewSet(viewsets.ModelViewSet):
    serializer_class = CompanySerializer
    search_fields = ["commercial_name", "legal_name", "ruc"]
    ordering_fields = ["commercial_name", "created_at"]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        require_perm_code(request.user, "companies.manage")

    def get_queryset(self):
        return company_list_queryset(query="")
