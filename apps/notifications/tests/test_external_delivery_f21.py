"""ES: Contratos F21 para correo SMTP local y contenido seguro.

EN: F21 contracts for local SMTP email and safe content rendering.
"""

from __future__ import annotations

import json
import os
from urllib.request import urlopen

import pytest
from django.core import mail
from django.test import override_settings

from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.notifications.models import NotificationDelivery, NotificationMessage, NotificationRecipient
from apps.notifications.providers import DjangoEmailProvider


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
