"""URL routing for the analytics domain."""

from django.urls import path

from apps.analytics.views import CommercialAnalyticsExportView, CommercialAnalyticsView

app_name = "analytics_internal"
urlpatterns = [
    path("", CommercialAnalyticsView.as_view(), name="home"),
    path("export/", CommercialAnalyticsExportView.as_view(), name="export"),
]
