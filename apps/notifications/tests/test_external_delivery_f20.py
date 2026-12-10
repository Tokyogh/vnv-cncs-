"""ES: Regresiones F20 para comunicaciones externas seguras.

EN: F20 regression coverage for safe external communications.
"""

from __future__ import annotations

import hashlib
import hmac
import json

import pytest
from django.core import mail
from django.test import override_settings

from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.notifications.forms import NotificationMessageForm
from apps.notifications.models import (
    CustomerNotificationPreference,
    NotificationDelivery,
    NotificationMessage,
    NotificationRecipient,
    NotificationWebhookEvent,
)
from apps.notifications.services import (
    create_customer_event_notification,
    create_notification_message,
    process_external_delivery,
)


@pytest.fixture
def delivery_context(django_user_model):
    company = Company.objects.create(legal_name="F20 QA SA", commercial_name="F20 QA", ruc="1791234567001")
    branch = Branch.objects.create(
        company=company,
        name="F20 Centro",
        code="F20-C",
        branch_type=Branch.BranchType.DEALERSHIP,
        city="Quito",
    )
    actor = django_user_model.objects.create_superuser(
        username="f20-notifier",
        email="f20-notifier@example.com",
        password="local-test-only",
    )
    customer = Customer.objects.create(
        first_name="Cliente",
        last_name="F20",
        email="customer-f20@example.com",
        phone="0991112233",
        whatsapp="0991112233",
        assigned_branch=branch,
    )
    CustomerNotificationPreference.objects.create(customer=customer, email_enabled=True, whatsapp_enabled=True)
    return actor, customer, branch


def _message_form(actor, customer, branch, **extra):
    data = {
        "title": "Seguimiento seguro",
        "body": "Mensaje transaccional de prueba.",
        "message_type": NotificationMessage.MessageType.MESSAGE,
        "priority": NotificationMessage.Priority.NORMAL,
        "branch": branch.pk,
        "recipient_users": [],
        "recipient_customers": [customer.pk],
        **extra,
    }
    return NotificationMessageForm(data=data, user=actor)


@pytest.mark.django_db
def test_preview_does_not_persist_or_dispatch(client, delivery_context):
    actor, customer, branch = delivery_context
    client.force_login(actor)
    response = client.post(
        "/dashboard/notifications/compose/",
        data=_message_form(actor, customer, branch).data | {"action": "preview"},
    )
    assert response.status_code == 200
    assert "Vista previa: no enviada" in response.content.decode()
    assert NotificationMessage.objects.count() == 0
    assert NotificationDelivery.objects.count() == 0


@pytest.mark.django_db
@override_settings(
    VINOVA_NOTIFICATION_EMAIL_PROVIDER="memory",
    VINOVA_NOTIFICATION_ALLOW_SIMULATED_PROVIDER=True,
)
def test_provider_acceptance_is_not_reported_as_delivery(delivery_context):
    actor, customer, branch = delivery_context
    form = _message_form(
        actor,
        customer,
        branch,
        external_channels=[NotificationDelivery.Channel.EMAIL],
        communication_purpose=NotificationDelivery.Purpose.TRANSACTIONAL,
    )
    assert form.is_valid(), form.errors
    message = create_notification_message(actor=actor, form=form)
    delivery = NotificationDelivery.objects.get(recipient__notification=message)
    process_external_delivery(delivery_id=delivery.pk)
    delivery.refresh_from_db()
    assert delivery.status == NotificationDelivery.Status.ACCEPTED
    assert delivery.accepted_at is not None
    assert delivery.delivered_at is None
    assert "customer-f20@example.com" not in delivery.destination_hint


@pytest.mark.django_db
@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    VINOVA_EMAIL_TRANSPORT="brevo",
    VINOVA_NOTIFICATION_EMAIL_PROVIDER="django",
    VINOVA_PUBLIC_BASE_URL="https://portal.example.com",
)
def test_commercial_customer_event_queues_email_automatically(delivery_context):
    actor, customer, branch = delivery_context
    customer.account = actor
    customer.save(update_fields=["account", "updated_at"])

    message = create_customer_event_notification(
        customer=customer,
        title="Documento comercial emitido",
        body="El documento está disponible en el portal.",
        message_type=NotificationMessage.MessageType.INVOICE,
        dedup_key="invoice:qa:issued",
        actor=actor,
        branch=branch,
    )

    delivery = NotificationDelivery.objects.get(recipient__notification=message)
    assert delivery.channel == NotificationDelivery.Channel.EMAIL
    assert delivery.status == NotificationDelivery.Status.QUEUED
    assert delivery.destination_hint != customer.email
    process_external_delivery(delivery_id=delivery.pk)
    delivery.refresh_from_db()
    assert delivery.status == NotificationDelivery.Status.ACCEPTED
    assert delivery.delivered_at is None
    assert len(mail.outbox) == 1
    assert "https://portal.example.com/mi-cuenta/notificaciones/" in mail.outbox[0].body


@pytest.mark.django_db
@override_settings(VINOVA_NOTIFICATION_EMAIL_PROVIDER="disabled")
def test_disabled_provider_fails_closed(delivery_context):
    actor, customer, branch = delivery_context
    form = _message_form(actor, customer, branch, external_channels=[NotificationDelivery.Channel.EMAIL])
    assert form.is_valid(), form.errors
    message = create_notification_message(actor=actor, form=form)
    delivery = NotificationDelivery.objects.get(recipient__notification=message)
    process_external_delivery(delivery_id=delivery.pk)
    delivery.refresh_from_db()
    assert delivery.status == NotificationDelivery.Status.FAILED
    assert delivery.last_error_code == "provider_disabled"
    assert not delivery.provider_message_id


@pytest.mark.django_db
def test_preference_is_rechecked_before_provider_call(delivery_context):
    actor, customer, branch = delivery_context
    form = _message_form(actor, customer, branch, external_channels=[NotificationDelivery.Channel.EMAIL])
    assert form.is_valid(), form.errors
    message = create_notification_message(actor=actor, form=form)
    delivery = NotificationDelivery.objects.get(recipient__notification=message)
    preference = customer.notification_preference
    preference.email_enabled = False
    preference.save(update_fields=["email_enabled", "updated_at"])
    process_external_delivery(delivery_id=delivery.pk)
    delivery.refresh_from_db()
    assert delivery.status == NotificationDelivery.Status.CANCELLED
    assert delivery.last_error_code == "preference_disabled"
    assert delivery.attempt_count == 0


@pytest.mark.django_db
def test_promotional_delivery_without_consent_is_cancelled(delivery_context):
    actor, customer, branch = delivery_context
    form = _message_form(
        actor,
        customer,
        branch,
        external_channels=[NotificationDelivery.Channel.WHATSAPP],
        communication_purpose=NotificationDelivery.Purpose.PROMOTIONAL,
    )
    assert form.is_valid(), form.errors
    message = create_notification_message(actor=actor, form=form)
    delivery = NotificationDelivery.objects.get(recipient__notification=message)
    assert delivery.status == NotificationDelivery.Status.CANCELLED
    assert delivery.last_error_code == "consent_missing"
    assert delivery.attempt_count == 0


@pytest.mark.django_db
@override_settings(VINOVA_NOTIFICATION_WEBHOOK_SECRET="f20-local-webhook-secret")
def test_webhook_requires_signature_and_is_idempotent(client, delivery_context):
    actor, customer, branch = delivery_context
    message = NotificationMessage.objects.create(title="Callback", body="Estado", branch=branch, sender=actor)
    recipient = NotificationRecipient.objects.create(
        notification=message,
        recipient_type=NotificationRecipient.RecipientType.CUSTOMER,
        customer=customer,
        display_name_snapshot=customer.display_name,
    )
    delivery = NotificationDelivery.objects.create(
        recipient=recipient,
        channel=NotificationDelivery.Channel.WHATSAPP,
        status=NotificationDelivery.Status.ACCEPTED,
        provider="memory",
        provider_message_id="qa-provider-message",
        idempotency_key="f20-webhook-delivery",
    )
    payload = json.dumps(
        {
            "provider": "memory",
            "event_id": "f20-event-1",
            "provider_message_id": "qa-provider-message",
            "status": "delivered",
        },
        separators=(",", ":"),
    ).encode()
    url = "/webhooks/notifications/delivery-status/"
    assert client.post(url, data=payload, content_type="application/json").status_code == 403
    signature = "sha256=" + hmac.new(b"f20-local-webhook-secret", payload, hashlib.sha256).hexdigest()
    first = client.post(url, data=payload, content_type="application/json", HTTP_X_VINOVA_SIGNATURE=signature)
    second = client.post(url, data=payload, content_type="application/json", HTTP_X_VINOVA_SIGNATURE=signature)
    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["duplicate"] is True
    delivery.refresh_from_db()
    assert delivery.status == NotificationDelivery.Status.DELIVERED
    assert NotificationWebhookEvent.objects.count() == 1
