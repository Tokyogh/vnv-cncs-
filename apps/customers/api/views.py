from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied

from apps.accounts.permissions import require_perm_code
from apps.audit.services import audit_log
from apps.customers.api.serializers import CustomerNoteSerializer, CustomerSerializer, CustomerVehicleInterestSerializer
from apps.customers.models import CustomerNote, CustomerVehicleInterest
from apps.customers.selectors import accessible_customer_queryset, customer_list_queryset


CUSTOMER_MANAGE_PERMISSION_CODES = ("customers.manage",)


class CustomerViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerSerializer
    search_fields = ["first_name", "last_name", "business_name", "identification_number", "email", "phone", "whatsapp", "city"]
    filterset_fields = ["customer_type", "status", "assigned_branch", "assigned_advisor"]
    ordering_fields = ["created_at", "last_name", "business_name", "status"]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        action = getattr(self, "action", None)
        if action in ["list", "retrieve"]:
            if not (request.user.has_perm_code("customers.view") or request.user.has_perm_code("customers.manage")):
                raise PermissionDenied("No tienes permisos para consultar clientes.")
        else:
            require_perm_code(request.user, "customers.manage")

    def get_queryset(self):
        return customer_list_queryset(user=self.request.user, query="")

    def perform_create(self, serializer):
        customer = serializer.save(created_by=self.request.user)
        audit_log(user=self.request.user, action="customers.api_create", target=customer, after={"display_name": customer.display_name, "status": customer.status})

    def perform_update(self, serializer):
        before = {"display_name": serializer.instance.display_name, "status": serializer.instance.status}
        customer = serializer.save()
        audit_log(user=self.request.user, action="customers.api_update", target=customer, before=before, after={"display_name": customer.display_name, "status": customer.status})


class CustomerNoteViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerNoteSerializer
    search_fields = ["title", "body", "customer__first_name", "customer__last_name", "customer__business_name"]
    filterset_fields = ["customer", "note_type", "is_important"]
    ordering_fields = ["created_at"]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        require_perm_code(request.user, "customers.manage")

    def get_queryset(self):
        customers = accessible_customer_queryset(
            self.request.user, permission_codes=CUSTOMER_MANAGE_PERMISSION_CODES
        )
        return CustomerNote.objects.select_related("customer", "created_by").filter(customer__in=customers)

    def perform_create(self, serializer):
        note = serializer.save(created_by=self.request.user)
        audit_log(user=self.request.user, action="customers.api_note_create", target=note.customer, after={"note": note.title or note.note_type})


class CustomerVehicleInterestViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerVehicleInterestSerializer
    search_fields = ["brand", "model_name", "customer__first_name", "customer__last_name", "customer__business_name"]
    filterset_fields = ["customer", "status", "vehicle"]
    ordering_fields = ["created_at"]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        require_perm_code(request.user, "customers.manage")

    def get_queryset(self):
        customers = accessible_customer_queryset(
            self.request.user, permission_codes=CUSTOMER_MANAGE_PERMISSION_CODES
        )
        return CustomerVehicleInterest.objects.select_related("customer", "vehicle", "created_by").filter(
            customer__in=customers
        )

    def perform_create(self, serializer):
        interest = serializer.save(created_by=self.request.user)
        audit_log(user=self.request.user, action="customers.api_interest_create", target=interest.customer, after={"vehicle": interest.vehicle_id, "brand": interest.brand, "model": interest.model_name})
