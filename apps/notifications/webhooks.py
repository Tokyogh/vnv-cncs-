"""ES: Entrada autenticada para estados de proveedores de mensajería.

EN: Authenticated ingress for messaging provider status updates.
"""

from __future__ import annotations

import hashlib
import hmac
import json

from django.conf import settings
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from apps.notifications.services import apply_delivery_webhook


@csrf_exempt
@require_POST
def delivery_status_webhook(request):
    """ES: Verifica HMAC antes de interpretar el callback. EN: Verifies HMAC before parsing the callback."""

    secret = settings.VINOVA_NOTIFICATION_WEBHOOK_SECRET
    if not secret:
        return JsonResponse({"detail": "Webhook no configurado."}, status=503)
    supplied = request.headers.get("X-Vinova-Signature", "")
    expected = "sha256=" + hmac.new(secret.encode("utf-8"), request.body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(supplied, expected):
        return JsonResponse({"detail": "Firma inválida."}, status=403)
    try:
        payload = json.loads(request.body.decode("utf-8"))
        provider = str(payload["provider"])[:40]
        event_id = str(payload["event_id"])[:180]
        provider_message_id = str(payload["provider_message_id"])[:180]
        status = str(payload["status"])[:30]
        if not all((provider, event_id, provider_message_id, status)):
            raise ValueError
    except (KeyError, TypeError, ValueError, UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"detail": "Payload inválido."}, status=400)
    try:
        delivery, created = apply_delivery_webhook(
            provider=provider,
            event_id=event_id,
            provider_message_id=provider_message_id,
            status=status,
            payload_digest=hashlib.sha256(request.body).hexdigest(),
        )
    except ValidationError:
        return JsonResponse({"detail": "Evento no aplicable."}, status=400)
    return JsonResponse({"accepted": True, "duplicate": not created, "status": delivery.status})
