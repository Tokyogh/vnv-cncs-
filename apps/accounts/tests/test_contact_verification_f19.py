"""ES: Regresiones F19 de verificación real de correo y teléfono.

EN: F19 regressions for real email and phone verification.
"""

from __future__ import annotations

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.accounts.contact_verification import (
    contact_status,
    mark_email_verified,
    request_phone_verification,
    verify_phone_code,
)
from apps.accounts.models import ContactVerification, PhoneVerificationChallenge
from apps.accounts.phone_verification import QA_OUTBOX


pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def clear_qa_phone_outbox():
    QA_OUTBOX.clear()
    yield
    QA_OUTBOX.clear()


def test_phone_otp_is_hashed_single_use_and_bound_to_current_number(django_user_model):
    user = django_user_model.objects.create_user(
        username="phone-owner",
        email="phone-owner@example.invalid",
        phone="0991002200",
        password="clave de prueba segura",
    )
    challenge = request_phone_verification(user=user)
    raw_code = QA_OUTBOX[-1]["code"]

    assert raw_code not in challenge.code_hash
    assert not PhoneVerificationChallenge.objects.filter(code_hash=raw_code).exists()

    verification = verify_phone_code(user=user, challenge_id=challenge.pk, code=raw_code)
    assert verification.is_phone_verified
    with pytest.raises(ValidationError, match="ya fue utilizado"):
        verify_phone_code(user=user, challenge_id=challenge.pk, code=raw_code)

    user.phone = "0991003300"
    user.save(update_fields=["phone"])
    assert not contact_status(user)["phone_verified"]


def test_phone_otp_attempt_limit_locks_challenge(django_user_model, settings):
    settings.VINOVA_PHONE_OTP_MAX_ATTEMPTS = 3
    user = django_user_model.objects.create_user(
        username="phone-attempts",
        email="phone-attempts@example.invalid",
        phone="0991004400",
        password="clave de prueba segura",
    )
    challenge = request_phone_verification(user=user)

    for _ in range(3):
        with pytest.raises(ValidationError, match="código no es válido"):
            verify_phone_code(user=user, challenge_id=challenge.pk, code="000000")
    challenge.refresh_from_db()
    assert challenge.status == PhoneVerificationChallenge.Status.LOCKED


def test_phone_send_limit_and_disabled_provider_fail_closed(django_user_model, settings):
    settings.VINOVA_PHONE_OTP_MAX_SENDS_PER_WINDOW = 1
    user = django_user_model.objects.create_user(
        username="phone-limit",
        email="phone-limit@example.invalid",
        phone="0991005500",
        password="clave de prueba segura",
    )
    request_phone_verification(user=user)
    with pytest.raises(ValidationError, match="límite"):
        request_phone_verification(user=user)

    other = django_user_model.objects.create_user(
        username="phone-disabled",
        email="phone-disabled@example.invalid",
        phone="0991006600",
        password="clave de prueba segura",
    )
    settings.VINOVA_PHONE_OTP_PROVIDER = "disabled"
    with pytest.raises(ValidationError, match="no está disponible"):
        request_phone_verification(user=other)
    assert PhoneVerificationChallenge.objects.get(user=other).status == PhoneVerificationChallenge.Status.DELIVERY_FAILED


def test_email_verification_is_bound_to_current_value(django_user_model):
    user = django_user_model.objects.create_user(
        username="email-owner",
        email="email-owner@example.invalid",
        password="clave de prueba segura",
    )
    verification = mark_email_verified(user=user)
    assert verification.is_email_verified

    user.email = "changed@example.invalid"
    user.save(update_fields=["email"])
    assert not ContactVerification.objects.get(user=user).is_email_verified


def test_expired_phone_code_cannot_be_consumed(django_user_model):
    user = django_user_model.objects.create_user(
        username="phone-expired",
        email="phone-expired@example.invalid",
        phone="0991007700",
        password="clave de prueba segura",
    )
    challenge = request_phone_verification(user=user)
    challenge.expires_at = timezone.now() - timezone.timedelta(seconds=1)
    challenge.save(update_fields=["expires_at", "updated_at"])

    with pytest.raises(ValidationError, match="caducó"):
        verify_phone_code(user=user, challenge_id=challenge.pk, code=QA_OUTBOX[-1]["code"])
