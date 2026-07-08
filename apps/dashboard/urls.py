from django.urls import path

from apps.dashboard.views import PublicHomeView, StaffDashboardView

app_name = "dashboard"

urlpatterns = [
    path("", PublicHomeView.as_view(), name="home"),
    path("dashboard/", StaffDashboardView.as_view(), name="staff_home"),
]
