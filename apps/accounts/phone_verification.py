"""ES: Proveedores configurables para entregar OTP sin registrar códigos ni secretos.

EN: Configurable OTP delivery providers that never log codes or credentials.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from django.conf import settings


class PhoneProviderUnavailable(Exception):
    """ES: El proveedor no puede realizar una entrega real.

    EN: The provider cannot perform a real delivery.
    """


@dataclass(frozen=True)
class PhoneDeliveryResult:
    delivered: bool
    provider_reference: str = ""
    simulated: bool = False


QA_OUTBOX: list[dict[str, str]] = []


class DisabledPhoneProvider:
    """ES: Falla cerrado cuando no existe proveedor autorizado.

    EN: Fails closed when no authorized provider exists.
    """

    def send(self, *, phone: str, code: str) -> PhoneDeliveryResult:
        raise PhoneProviderUnavailable("La verificación telefónica no está disponible en este entorno.")


class MemoryPhoneProvider:
    """ES: Bandeja aislada exclusiva para pruebas automatizadas.

    EN: Isolated outbox exclusively for automated tests.
    """

    def send(self, *, phone: str, code: str) -> PhoneDeliveryResult:
        if not getattr(settings, "VINOVA_ALLOW_SIMULATED_PHONE_PROVIDER", False):
            raise PhoneProviderUnavailable("El proveedor simulado no está autorizado.")
        QA_OUTBOX.append({"phone": phone, "code": code})
        return PhoneDeliveryResult(
            delivered=True,
            provider_reference=f"qa-{len(QA_OUTBOX)}",
            simulated=True,
        )


class WebhookPhoneProvider:
    """ES: Adaptador HTTPS genérico para un proveedor autorizado por despliegue.

    EN: Generic HTTPS adapter for a deployment-authorized provider.
    """

    def send(self, *, phone: str, code: str) -> PhoneDeliveryResult:
        endpoint = getattr(settings, "VINOVA_PHONE_OTP_WEBHOOK_URL", "").strip()
        token = getattr(settings, "VINOVA_PHONE_OTP_WEBHOOK_TOKEN", "").strip()
        parsed = urlparse(endpoint)
        if parsed.scheme != "https" or not parsed.hostname or not token:
            raise PhoneProviderUnavailable("El proveedor telefónico no está configurado de forma segura.")
        payload = json.dumps({"to": phone, "code": code, "purpose": "vinova_phone_verification"}).encode("utf-8")
        request = Request(
            endpoint,
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "VINOVA-PRO/phone-verification",
            },
            method="POST",
        )
        timeout = max(2, min(20, int(getattr(settings, "VINOVA_PHONE_OTP_TIMEOUT_SECONDS", 8))))
        try:
            with urlopen(request, timeout=timeout) as response:  # noqa: S310 - deployment-owned HTTPS endpoint
                if response.status < 200 or response.status >= 300:
                    raise PhoneProviderUnavailable("El proveedor rechazó la entrega.")
                provider_reference = response.headers.get("X-Provider-Reference", "")[:160]
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            raise PhoneProviderUnavailable("No fue posible contactar al proveedor telefónico.") from exc
        return PhoneDeliveryResult(delivered=True, provider_reference=provider_reference, simulated=False)


def get_phone_provider():
    """ES: Resuelve un backend explícito; nunca elige una simulación por accidente.

    EN: Resolves an explicit backend and never selects simulation accidentally.
    """

    backend = getattr(settings, "VINOVA_PHONE_OTP_PROVIDER", "disabled").strip().lower()
    if backend == "memory":
        return MemoryPhoneProvider()
    if backend == "webhook":
        return WebhookPhoneProvider()
    return DisabledPhoneProvider()
