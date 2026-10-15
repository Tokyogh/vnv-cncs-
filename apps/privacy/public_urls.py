"""Public urls support for the privacy domain."""

from django.urls import path

from apps.privacy.views import PublicDataSubjectRequestView, PublicDataSubjectThanksView

app_name = "privacy_public"
urlpatterns = [
    path("request/", PublicDataSubjectRequestView.as_view(), name="request"),
    path("request/thanks/", PublicDataSubjectThanksView.as_view(), name="thanks"),
]
