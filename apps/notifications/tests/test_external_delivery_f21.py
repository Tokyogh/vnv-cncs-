"""ES: Contratos F21 para correo SMTP local y contenido seguro.

EN: F21 contracts for local SMTP email and safe content rendering.
"""

from __future__ import annotations

import json
import os
from io import BytesIO
import hashlib
import hmac
from urllib.request import urlopen

import pytest
from django.core import mail
from django.test import override_settings

from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.notifications.models import (
    NotificationDelivery,
    NotificationMessage,
    NotificationRecipient,
    NotificationTemplate,
    NotificationWebhookEvent,
)
from apps.notifications.providers import DjangoEmailProvider, MetaWhatsAppProvider


@pytest.fixture
def f21_email_delivery(django_user_model):
    """ES: Crea una entrega sintética aislada. EN: Builds an isolated synthetic delivery."""

    company = Company.objects.create(legal_name="F21 QA SA", commercial_name="F21 QA", ruc="1791234567001")
    branch = Branch.objects.create(
        company=company,
        name="F21 Centro",
        code="F21-C",
        branch_type=Branch.BranchType.DEALERSHIP,
        city="Quito",
    )
    actor = django_user_model.objects.create_superuser(
        username="f21-notifier",
        email="f21-notifier@example.invalid",
        password="local-test-only",
    )
    customer = Customer.objects.create(
        first_name="Cliente",
        last_name="F21",
        email="customer-f21@example.invalid",
        phone="0991112233",
        assigned_branch=branch,
    )
    message = NotificationMessage.objects.create(
        title="Confirmación F21 — UTF-8",
        body="Consulta el detalle en https://example.invalid/cita\nContenido <seguro>.",
        branch=branch,
        sender=actor,
    )
    recipient = NotificationRecipient.objects.create(
        notification=message,
        recipient_type=NotificationRecipient.RecipientType.CUSTOMER,
        customer=customer,
        display_name_snapshot=customer.display_name,
        email_snapshot=customer.email,
    )
    return NotificationDelivery.objects.create(
        recipient=recipient,
        channel=NotificationDelivery.Channel.EMAIL,
        idempotency_key="f21-email-contract",
        destination_hint="c***@example.invalid",
    )


@pytest.mark.django_db
@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    VINOVA_EMAIL_MESSAGE_ID_DOMAIN="qa.local",
)
def test_email_provider_builds_safe_text_and_html(f21_email_delivery):
    result = DjangoEmailProvider().send(
        delivery=f21_email_delivery,
        destination="customer-f21@example.invalid",
    )

    assert result.accepted is True
    assert result.provider_message_id.startswith("email-")
    assert len(mail.outbox) == 1
    email = mail.outbox[0]
    assert email.subject == "Confirmación F21 — UTF-8"
    assert email.body.startswith("Consulta el detalle")
    assert email.alternatives[0].mimetype == "text/html"
    assert "&lt;seguro&gt;" in email.alternatives[0].content
    assert '<a href="https://example.invalid/cita"' in email.alternatives[0].content
    assert email.extra_headers["Message-ID"].endswith("@qa.local>")
    assert "f21-email-contract" not in email.extra_headers["Message-ID"]


@pytest.mark.django_db
@pytest.mark.skipif(
    os.getenv("VINOVA_F21_MAILPIT_INTEGRATION") != "1",
    reason="requiere Mailpit QA local autorizado",
)
@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
    EMAIL_HOST="127.0.0.1",
    EMAIL_PORT=1025,
    EMAIL_USE_TLS=False,
    EMAIL_USE_SSL=False,
    EMAIL_TIMEOUT=10,
    VINOVA_EMAIL_MESSAGE_ID_DOMAIN="qa.local",
)
def test_email_provider_is_accepted_by_live_mailpit(f21_email_delivery):
    result = DjangoEmailProvider().send(
        delivery=f21_email_delivery,
        destination="customer-f21@example.invalid",
    )

    assert result.accepted is True
    with urlopen("http://127.0.0.1:8025/api/v1/messages", timeout=10) as response:  # noqa: S310
        payload = json.load(response)
    matches = [item for item in payload["messages"] if item["Subject"] == "Confirmación F21 — UTF-8"]
    assert matches
    assert matches[0]["To"][0]["Address"] == "customer-f21@example.invalid"


class _JsonResponse(BytesIO):
    """ES: Respuesta HTTP mínima para el contrato. EN: Minimal HTTP contract response."""

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        self.close()


@pytest.mark.django_db
@override_settings(
    VINOVA_WHATSAPP_API_VERSION="v99.0",
    VINOVA_WHATSAPP_PHONE_NUMBER_ID="123456",
    VINOVA_WHATSAPP_ACCESS_TOKEN="qa-access-token",
)
def test_meta_provider_requires_approved_template(f21_email_delivery):
    result = MetaWhatsAppProvider().send(
        delivery=f21_email_delivery,
        destination="+593991112233",
    )

    assert result.accepted is False
    assert result.error_code == "approved_template_required"


@pytest.mark.django_db
@override_settings(
    VINOVA_WHATSAPP_API_VERSION="v99.0",
    VINOVA_WHATSAPP_PHONE_NUMBER_ID="123456",
    VINOVA_WHATSAPP_ACCESS_TOKEN="qa-access-token",
)
def test_meta_provider_sends_only_approved_template(monkeypatch, f21_email_delivery):
    template = NotificationTemplate.objects.create(
        name="Cita F21",
        subject="Cita",
        body="Contenido administrable",
        whatsapp_template_name="appointment_confirmation_qa",
        whatsapp_language_code="es",
    )
    message = f21_email_delivery.recipient.notification
    message.template = template
    message.save(update_fields=["template", "updated_at"])
    captured = {}

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["headers"] = dict(request.header_items())
        captured["payload"] = json.loads(request.data)
        captured["timeout"] = timeout
        return _JsonResponse(b'{"messages":[{"id":"wamid.qa-contract"}]}')

    monkeypatch.setattr("apps.notifications.providers.urlopen", fake_urlopen)
    result = MetaWhatsAppProvider().send(
        delivery=f21_email_delivery,
        destination="+593991112233",
    )

    assert result.accepted is True
    assert result.provider_message_id == "wamid.qa-contract"
    assert captured["url"] == "https://graph.facebook.com/v99.0/123456/messages"
    assert captured["payload"] == {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": "593991112233",
        "type": "template",
        "template": {"name": "appointment_confirmation_qa", "language": {"code": "es"}},
    }
    assert captured["headers"]["Authorization"] == "Bearer qa-access-token"
    assert "Contenido administrable" not in json.dumps(captured["payload"])


@pytest.mark.django_db
@override_settings(
    VINOVA_WHATSAPP_VERIFY_TOKEN="qa-verify-token",
    VINOVA_WHATSAPP_APP_SECRET="qa-app-secret",
)
def test_meta_webhook_verifies_subscription_signature_and_delivery(client, f21_email_delivery):
    f21_email_delivery.provider = "meta_whatsapp"
    f21_email_delivery.provider_message_id = "wamid.qa-contract"
    f21_email_delivery.status = NotificationDelivery.Status.ACCEPTED
    f21_email_delivery.save(update_fields=["provider", "provider_message_id", "status", "updated_at"])
    url = "/webhooks/notifications/whatsapp/"

    rejected = client.get(
        url,
        {"hub.mode": "subscribe", "hub.verify_token": "wrong", "hub.challenge": "challenge"},
    )
    verified = client.get(
        url,
        {"hub.mode": "subscribe", "hub.verify_token": "qa-verify-token", "hub.challenge": "challenge"},
    )
    assert rejected.status_code == 403
    assert verified.status_code == 200
    assert verified.content == b"challenge"

    payload = json.dumps(
        {
            "entry": [
                {
                    "changes": [
                        {
                            "value": {
                                "statuses": [
                                    {"id": "wamid.qa-contract", "status": "delivered", "timestamp": "1"}
                                ]
                            }
                        }
                    ]
                }
            ]
        },
        separators=(",", ":"),
    ).encode()
    signature = "sha256=" + hmac.new(b"qa-app-secret", payload, hashlib.sha256).hexdigest()
    first = client.post(url, data=payload, content_type="application/json", HTTP_X_HUB_SIGNATURE_256=signature)
    second = client.post(url, data=payload, content_type="application/json", HTTP_X_HUB_SIGNATURE_256=signature)

    assert first.status_code == 200
    assert first.json()["processed"] == 1
    assert second.json()["processed"] == 0
    f21_email_delivery.refresh_from_db()
    assert f21_email_delivery.status == NotificationDelivery.Status.DELIVERED
    assert NotificationWebhookEvent.objects.filter(provider="meta_whatsapp").count() == 1
