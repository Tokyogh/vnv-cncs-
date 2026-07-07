from django.urls import path
from apps.accounts.views import VinovaLoginView, VinovaLogoutView
app_name = 'accounts'
urlpatterns = [path('login/', VinovaLoginView.as_view(), name='login'), path('logout/', VinovaLogoutView.as_view(), name='logout')]
