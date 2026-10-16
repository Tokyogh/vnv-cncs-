"""Public urls support for the privacy domain."""

from django.urls import path

from apps.privacy.views import CookiePreferencesUpdateView, CookiePreferencesView, PublicDataSubjectRequestView, PublicDataSubjectThanksView

app_name = "privacy_public"
urlpatterns = [
    path("cookies/", CookiePreferencesView.as_view(), name="cookie_settings"),
    path("cookies/update/", CookiePreferencesUpdateView.as_view(), name="cookie_update"),
    path("request/", PublicDataSubjectRequestView.as_view(), name="request"),
    path("request/thanks/", PublicDataSubjectThanksView.as_view(), name="thanks"),
]
