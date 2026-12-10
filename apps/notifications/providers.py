"""ES: Adaptadores acotados para proveedores externos de comunicaciones.

EN: Bounded adapters for external communication providers.

Los adaptadores nunca interpretan una aceptación del proveedor como entrega final.
Providers never interpret provider acceptance as final delivery.
"""

from __future__ import annotations

import hashlib
import ipaddress
import json
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from uuid import uuid4

from django.conf import settings
from django.urls import reverse
from django.utils.html import linebreaks, urlize

from apps.common.emailing import build_public_email_url, send_transactional_email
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
        body = message.body
        if settings.VINOVA_PUBLIC_BASE_URL and delivery.recipient.customer_id:
            detail_url = build_public_email_url(
                reverse("portal:notification_detail", kwargs={"pk": delivery.recipient.pk})
            )
            body = f"{body}\n\nConsulta segura en VINOVA: {detail_url}"
        result = send_transactional_email(
            subject=message.title,
            body=body,
            html_body=str(linebreaks(urlize(body, autoescape=True))),
            recipients=[destination],
            idempotency_key=delivery.idempotency_key,
            max_attempts=1,
        )
        if not result.accepted:
            return ProviderResult(
                accepted=False,
                provider=self.code,
                error_code=result.error_code,
                error_detail="El proveedor de correo no aceptó temporalmente el mensaje.",
                transient=result.transient,
            )
        return ProviderResult(
            accepted=True,
            provider=self.code,
            provider_message_id=(
                "email-"
                + hashlib.sha256(delivery.idempotency_key.encode("utf-8")).hexdigest()[:32]
            ),
        )


def _whatsapp_api_base_allowed(value: str) -> bool:
    """ES: Restringe el transporte a Meta o a loopback QA explícito.

    EN: Restricts transport to Meta or to an explicitly enabled QA loopback.
    """

    parsed = urlparse(value)
    if parsed.scheme == "https" and parsed.hostname == "graph.facebook.com" and not parsed.username:
        return True
    if not settings.VINOVA_WHATSAPP_ALLOW_LOCAL_SIMULATOR or parsed.scheme not in {"http", "https"}:
        return False
    try:
        return ipaddress.ip_address(parsed.hostname or "").is_loopback and not parsed.username
    except ValueError:
        return (parsed.hostname or "").casefold() == "localhost" and not parsed.username


class MetaWhatsAppProvider(BaseProvider):
    """ES: Envía exclusivamente plantillas Meta previamente aprobadas.

    EN: Sends only previously approved Meta templates.
    """

    code = "meta_whatsapp"

    def send(self, *, delivery: NotificationDelivery, destination: str) -> ProviderResult:
        """ES: Valida y transmite una plantilla aprobada sin exponer secretos.

        EN: Validates and sends an approved template without exposing secrets.
        """

        message = delivery.recipient.notification
        template = message.template
        required = {
            "api_version": settings.VINOVA_WHATSAPP_API_VERSION,
            "phone_number_id": settings.VINOVA_WHATSAPP_PHONE_NUMBER_ID,
            "access_token": settings.VINOVA_WHATSAPP_ACCESS_TOKEN,
        }
        if not all(required.values()):
            return ProviderResult(
                accepted=False,
                provider=self.code,
                error_code="provider_not_configured",
                error_detail="WhatsApp Business no tiene la configuración requerida.",
            )
        if not template or not template.whatsapp_template_name:
            return ProviderResult(
                accepted=False,
                provider=self.code,
                error_code="approved_template_required",
                error_detail="La salida requiere una plantilla de WhatsApp aprobada.",
            )
        normalized_destination = destination.removeprefix("+")
        if not normalized_destination.isdigit() or not 8 <= len(normalized_destination) <= 15:
            return ProviderResult(
                accepted=False,
                provider=self.code,
                error_code="invalid_e164_destination",
                error_detail="El destino debe estar en formato internacional E.164.",
            )
        api_base = settings.VINOVA_WHATSAPP_API_BASE.rstrip("/")
        if not _whatsapp_api_base_allowed(api_base):
            return ProviderResult(
                accepted=False,
                provider=self.code,
                error_code="provider_endpoint_forbidden",
                error_detail="El endpoint de WhatsApp no está permitido.",
            )
        endpoint = (
            f"{api_base}/{settings.VINOVA_WHATSAPP_API_VERSION}/"
            f"{settings.VINOVA_WHATSAPP_PHONE_NUMBER_ID}/messages"
        )
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": normalized_destination,
            "type": "template",
            "template": {
                "name": template.whatsapp_template_name,
                "language": {"code": template.whatsapp_language_code or "es"},
            },
        }
        request = Request(
            endpoint,
            data=json.dumps(payload, separators=(",", ":")).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {settings.VINOVA_WHATSAPP_ACCESS_TOKEN}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=settings.VINOVA_WHATSAPP_TIMEOUT) as response:  # noqa: S310
                response_payload = json.load(response)
            provider_message_id = str(response_payload["messages"][0]["id"])[:180]
            if not provider_message_id:
                raise KeyError("message id")
        except HTTPError as exc:
            return ProviderResult(
                accepted=False,
                provider=self.code,
                error_code=f"provider_http_{exc.code}",
                error_detail="WhatsApp Business rechazó la solicitud.",
                transient=exc.code in {408, 429} or exc.code >= 500,
            )
        except (KeyError, TypeError, ValueError, json.JSONDecodeError):
            return ProviderResult(
                accepted=False,
                provider=self.code,
                error_code="invalid_provider_response",
                error_detail="WhatsApp Business devolvió una respuesta inválida.",
                transient=True,
            )
        except (TimeoutError, URLError, OSError):
            return ProviderResult(
                accepted=False,
                provider=self.code,
                error_code="provider_unavailable",
                error_detail="WhatsApp Business no está disponible temporalmente.",
                transient=True,
            )
        return ProviderResult(
            accepted=True,
            provider=self.code,
            provider_message_id=provider_message_id,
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
        if code == "meta":
            return MetaWhatsAppProvider()
        if code == "memory":
            return MemoryProvider()
        return DisabledProvider()
    return DisabledProvider()
