from django.urls import include, path
from rest_framework.routers import DefaultRouter
from apps.accounts.api.views import RoleViewSet, UserViewSet
from apps.vehicles.api.views import VehicleViewSet
router=DefaultRouter(); router.register('users',UserViewSet,basename='users'); router.register('roles',RoleViewSet,basename='roles'); router.register('vehicles',VehicleViewSet,basename='vehicles')
urlpatterns=[path('', include(router.urls))]
