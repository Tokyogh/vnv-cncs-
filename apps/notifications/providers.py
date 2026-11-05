"""ES: Adaptadores acotados para proveedores externos de comunicaciones.

EN: Bounded adapters for external communication providers.

Los adaptadores nunca interpretan una aceptación del proveedor como entrega final.
Providers never interpret provider acceptance as final delivery.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from uuid import uuid4

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.utils.html import linebreaks, urlize

from apps.notifications.models import NotificationDelivery


@dataclass(frozen=True)
class ProviderResult:
    """ES: Resultado normalizado y no sensible. EN: Normalized, non-sensitive result."""

    accepted: bool
    provider: str
    provider_message_id: str = ""
    error_code: str = ""
    error_detail: str = ""
    transient: bool = False


class BaseProvider:
    code = "disabled"

    def send(self, *, delivery: NotificationDelivery, destination: str) -> ProviderResult:
        raise NotImplementedError


class DisabledProvider(BaseProvider):
    """ES: Falla de forma cerrada. EN: Fails closed."""

    def send(self, *, delivery: NotificationDelivery, destination: str) -> ProviderResult:
        return ProviderResult(
            accepted=False,
            provider=self.code,
            error_code="provider_disabled",
            error_detail="El proveedor del canal no está habilitado.",
        )


class MemoryProvider(BaseProvider):
    """ES: Adaptador de QA sin red. EN: Network-free QA adapter."""

    code = "memory"

    def send(self, *, delivery: NotificationDelivery, destination: str) -> ProviderResult:
        if not settings.VINOVA_NOTIFICATION_ALLOW_SIMULATED_PROVIDER:
            return DisabledProvider().send(delivery=delivery, destination=destination)
        return ProviderResult(
            accepted=True,
            provider=self.code,
            provider_message_id=f"qa-{uuid4().hex}",
        )


class DjangoEmailProvider(BaseProvider):
    """ES: Envía texto/HTML por SMTP sin confundir aceptación y entrega.

    EN: Sends text/HTML over SMTP without conflating acceptance and delivery.
    """

    code = "django_email"

    def send(self, *, delivery: NotificationDelivery, destination: str) -> ProviderResult:
        message = delivery.recipient.notification
        opaque_id = hashlib.sha256(delivery.idempotency_key.encode("utf-8")).hexdigest()[:32]
        domain = re.sub(r"[^A-Za-z0-9.-]", "", settings.VINOVA_EMAIL_MESSAGE_ID_DOMAIN) or "localhost"
        email = EmailMultiAlternatives(
            subject=message.title,
            body=message.body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[destination],
            headers={
                "Message-ID": f"<vinova-{opaque_id}@{domain}>",
                "X-VINOVA-Delivery": str(delivery.pk),
            },
        )
        # ES: El cuerpo administrable sigue siendo texto; la alternativa HTML se
        # genera escapada y conserva enlaces detectados, sin aceptar HTML libre.
        # EN: Managed content remains plain text; the escaped HTML alternative
        # preserves detected links without accepting arbitrary HTML.
        email.attach_alternative(linebreaks(urlize(message.body, autoescape=True)), "text/html")
        try:
            sent = email.send(fail_silently=False)
        except Exception as exc:  # Provider/network errors are normalized at the boundary.
            return ProviderResult(
                accepted=False,
                provider=self.code,
                error_code=exc.__class__.__name__[:80],
                error_detail="El proveedor de correo rechazó temporalmente la solicitud.",
                transient=True,
            )
        if sent != 1:
            return ProviderResult(
                accepted=False,
                provider=self.code,
                error_code="not_accepted",
                error_detail="El backend de correo no aceptó el mensaje.",
                transient=True,
            )
        return ProviderResult(
            accepted=True,
            provider=self.code,
            provider_message_id=f"email-{opaque_id}",
        )


def get_provider(channel: str) -> BaseProvider:
    """ES: Resuelve solo proveedores explícitamente permitidos. EN: Resolves allow-listed providers only."""

    if channel == NotificationDelivery.Channel.EMAIL:
        code = settings.VINOVA_NOTIFICATION_EMAIL_PROVIDER
        if code == "django":
            return DjangoEmailProvider()
        if code == "memory":
            return MemoryProvider()
        return DisabledProvider()
    if channel == NotificationDelivery.Channel.WHATSAPP:
        code = settings.VINOVA_NOTIFICATION_WHATSAPP_PROVIDER
        if code == "memory":
            return MemoryProvider()
        return DisabledProvider()
    return DisabledProvider()
