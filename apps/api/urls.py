from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.accounts.api.views import RoleViewSet, UserViewSet
from apps.branches.api.views import BranchViewSet
from apps.companies.api.views import CompanyViewSet
from apps.customers.api.views import CustomerNoteViewSet, CustomerVehicleInterestViewSet, CustomerViewSet
from apps.vehicles.api.views import VehicleViewSet

router = DefaultRouter()
router.register("users", UserViewSet, basename="users")
router.register("roles", RoleViewSet, basename="roles")
router.register("companies", CompanyViewSet, basename="companies")
router.register("branches", BranchViewSet, basename="branches")
router.register("vehicles", VehicleViewSet, basename="vehicles")
router.register("customers", CustomerViewSet, basename="customers")
router.register("customer-notes", CustomerNoteViewSet, basename="customer-notes")
router.register("customer-interests", CustomerVehicleInterestViewSet, basename="customer-interests")

urlpatterns = [path("", include(router.urls))]
