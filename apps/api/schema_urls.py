"""Schema urls support for the api domain."""

from django.urls import include, path

urlpatterns = [
    path("api/v1/", include("apps.api.v1_urls")),
]
