from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser
from apps.accounts.api.serializers import RoleSerializer, UserSerializer
from apps.accounts.models import Role, User
class UserViewSet(viewsets.ModelViewSet):
    serializer_class=UserSerializer; permission_classes=[IsAdminUser]; search_fields=['username','email','first_name','last_name']; queryset=User.objects.select_related('branch').prefetch_related('user_roles__role')
class RoleViewSet(viewsets.ModelViewSet):
    serializer_class=RoleSerializer; permission_classes=[IsAdminUser]; queryset=Role.objects.all(); search_fields=['code','name']
