from django.urls import path

from apps.vehicles.views import VehicleCatalogView, VehicleDetailModalView, VehiclePublicDetailView

app_name = "vehicles"

urlpatterns = [
    path("", VehicleCatalogView.as_view(), name="catalog"),
    path("<slug:slug>/", VehiclePublicDetailView.as_view(), name="detail"),
    path("<int:pk>/modal/", VehicleDetailModalView.as_view(), name="detail_modal"),
]
