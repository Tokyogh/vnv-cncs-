"""Docs support for the api domain."""

from django.conf import settings
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.permissions import AllowAny, IsAdminUser


def _permission_classes():
    return [AllowAny] if settings.VINOVA_API_DOCS_PUBLIC else [IsAdminUser]


class VinovaSpectacularAPIView(SpectacularAPIView):
    permission_classes = _permission_classes()


class VinovaSpectacularSwaggerView(SpectacularSwaggerView):
    permission_classes = _permission_classes()
