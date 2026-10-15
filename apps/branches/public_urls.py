"""Public urls support for the branches domain."""

from django.urls import path

from apps.branches.views import PublicInstitutionListView

app_name = "institutions"

urlpatterns = [
    path("", PublicInstitutionListView.as_view(), name="list"),
]
