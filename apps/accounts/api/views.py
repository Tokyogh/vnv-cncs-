from __future__ import annotations

from django.db.models import Prefetch
from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser

from apps.accounts.api.serializers import ACTIVE_API_ROLES_ATTR, RoleSerializer, UserSerializer
from apps.accounts.models import Role, User, UserRole


class UserViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]
    search_fields = ["username", "email", "first_name", "last_name"]
    ordering_fields = ["username", "email", "first_name", "last_name", "is_active", "date_joined"]
    ordering = ["username"]
    queryset = User.objects.select_related("branch").prefetch_related(
        Prefetch(
            "user_roles",
            queryset=UserRole.objects.filter(is_active=True, role__is_active=True).select_related("role", "branch"),
            to_attr=ACTIVE_API_ROLES_ATTR,
        )
    )


class RoleViewSet(viewsets.ModelViewSet):
    serializer_class = RoleSerializer
    permission_classes = [IsAdminUser]
    queryset = Role.objects.all()
    search_fields = ["code", "name"]
    ordering_fields = ["level", "name", "code", "is_active"]
    ordering = ["level", "name"]
