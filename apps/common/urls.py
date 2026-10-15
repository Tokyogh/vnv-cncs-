"""URL routing for the common domain."""

from django.urls import path

from apps.common.lookups import InternalLookupView

app_name = "common"

urlpatterns = [
    path("lookups/<slug:resource>/", InternalLookupView.as_view(), name="lookup"),
]
