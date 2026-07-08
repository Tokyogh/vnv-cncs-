from django.urls import path

from apps.vehicles.views import (
    InternalVehicleCreateView,
    InternalVehicleDetailView,
    InternalVehicleListView,
    InternalVehicleMediaUploadView,
    InternalVehicleStatusView,
    InternalVehicleUpdateView,
    VehicleBrandCreateView,
    VehicleCatalogDataView,
    VehicleModelCreateView,
)

app_name = "vehicles_internal"

urlpatterns = [
    path("", InternalVehicleListView.as_view(), name="list"),
    path("new/", InternalVehicleCreateView.as_view(), name="create"),
    path("catalog-data/", VehicleCatalogDataView.as_view(), name="catalog_data"),
    path("catalog-data/brands/new/", VehicleBrandCreateView.as_view(), name="brand_create"),
    path("catalog-data/models/new/", VehicleModelCreateView.as_view(), name="model_create"),
    path("<int:pk>/", InternalVehicleDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", InternalVehicleUpdateView.as_view(), name="update"),
    path("<int:pk>/media/upload/", InternalVehicleMediaUploadView.as_view(), name="media_upload"),
    path("<int:pk>/<str:action>/", InternalVehicleStatusView.as_view(), name="status_action"),
]
