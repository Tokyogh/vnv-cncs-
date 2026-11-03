"""ES: Servicios transaccionales de verificación de correo y posesión telefónica.

EN: Transactional services for email and phone-possession verification.
"""

from __future__ import annotations

import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.accounts.models import ContactVerification, PhoneVerificationChallenge
from apps.accounts.phone_verification import PhoneProviderUnavailable, get_phone_provider
from apps.audit.services import audit_log
from apps.common.normalization import normalize_phone


def contact_verification_for(user) -> ContactVerification:
    verification, _ = ContactVerification.objects.get_or_create(user=user)
    return verification


def mark_email_verified(*, user, email: str | None = None) -> ContactVerification:
    """ES: Marca el valor exacto confirmado por el enlace consumido.

    EN: Marks the exact value confirmed by the consumed link.
    """

    value = (email or user.email or "").strip().lower()
    if not value or value != (user.email or "").strip().lower():
        raise ValidationError("El correo confirmado ya no coincide con la cuenta.")
    verification = contact_verification_for(user)
    verification.verified_email = value
    verification.email_verified_at = timezone.now()
    verification.save(update_fields=["verified_email", "email_verified_at", "updated_at"])
    return verification


def _otp_lifetime() -> timedelta:
    seconds = max(120, min(600, int(getattr(settings, "VINOVA_PHONE_OTP_TTL_SECONDS", 300))))
    return timedelta(seconds=seconds)


def _request_limits(user) -> tuple[int, int]:
    window_minutes = max(15, min(1440, int(getattr(settings, "VINOVA_PHONE_OTP_WINDOW_MINUTES", 60))))
    limit = max(1, min(10, int(getattr(settings, "VINOVA_PHONE_OTP_MAX_SENDS_PER_WINDOW", 3))))
    cutoff = timezone.now() - timedelta(minutes=window_minutes)
    return PhoneVerificationChallenge.objects.filter(user=user, created_at__gte=cutoff).count(), limit


def request_phone_verification(*, user, actor=None):
    """ES: Genera y entrega un OTP de un solo uso sin persistirlo en texto plano.

    EN: Generates and delivers a single-use OTP without persisting plaintext.
    """

    if not user.is_active:
        raise PermissionDenied("La cuenta debe estar activa.")
    phone = normalize_phone(user.phone)
    if not phone:
        raise ValidationError("Registra un teléfono válido antes de solicitar la verificación.")
    with transaction.atomic():
        total, limit = _request_limits(user)
        if total >= limit:
            raise ValidationError("Se alcanzó el límite temporal de envíos. Inténtalo más tarde.")
        now = timezone.now()
        PhoneVerificationChallenge.objects.filter(
            user=user,
            status=PhoneVerificationChallenge.Status.PENDING,
        ).update(status=PhoneVerificationChallenge.Status.SUPERSEDED, updated_at=now)
        sequence = total + 1
        code = f"{secrets.randbelow(1_000_000):06d}"
        challenge = PhoneVerificationChallenge(
            user=user,
            phone_snapshot=phone,
            code_hash=make_password(code),
            expires_at=now + _otp_lifetime(),
            max_attempts=max(3, min(10, int(getattr(settings, "VINOVA_PHONE_OTP_MAX_ATTEMPTS", 5)))),
            resend_sequence=sequence,
        )
        try:
            challenge.save(force_insert=True)
        except IntegrityError as exc:
            raise ValidationError("Ya existe una verificación telefónica pendiente.") from exc
    try:
        delivery = get_phone_provider().send(phone=phone, code=code)
    except PhoneProviderUnavailable:
        PhoneVerificationChallenge.objects.filter(pk=challenge.pk).update(
            status=PhoneVerificationChallenge.Status.DELIVERY_FAILED,
            updated_at=timezone.now(),
        )
        challenge.status = PhoneVerificationChallenge.Status.DELIVERY_FAILED
        audit_log(
            user=actor or user,
            action="accounts.phone_verification.delivery_unavailable",
            target=challenge,
            result="failed",
            is_sensitive=True,
        )
        raise ValidationError("La verificación telefónica no está disponible en este entorno.")
    challenge.delivered_at = now if delivery.delivered else None
    challenge.provider_reference = delivery.provider_reference[:160]
    challenge.save(update_fields=["delivered_at", "provider_reference", "updated_at"])
    audit_log(
        user=actor or user,
        action="accounts.phone_verification.requested",
        target=challenge,
        after={"simulated_provider": delivery.simulated, "expires_at": challenge.expires_at.isoformat()},
        is_sensitive=True,
    )
    return challenge


def verify_phone_code(*, user, challenge_id: int, code: str, actor=None) -> ContactVerification:
    """ES: Consume el OTP una sola vez y vincula la prueba al número actual.

    EN: Consumes the OTP once and binds proof to the current phone number.
    """

    error = None
    verification = None
    challenge = None
    with transaction.atomic():
        challenge = PhoneVerificationChallenge.objects.select_for_update().filter(pk=challenge_id, user=user).first()
        if challenge is None or challenge.status != PhoneVerificationChallenge.Status.PENDING:
            error = "El código no es válido o ya fue utilizado."
        else:
            now = timezone.now()
            if challenge.expires_at <= now:
                challenge.status = PhoneVerificationChallenge.Status.EXPIRED
                challenge.save(update_fields=["status", "updated_at"])
                error = "El código caducó. Solicita uno nuevo."
            else:
                current_phone = normalize_phone(user.phone)
                if not current_phone or current_phone != normalize_phone(challenge.phone_snapshot):
                    challenge.status = PhoneVerificationChallenge.Status.SUPERSEDED
                    challenge.save(update_fields=["status", "updated_at"])
                    error = "El teléfono cambió. Solicita un código nuevo."
                else:
                    challenge.attempts += 1
                    if not code or not check_password(code.strip(), challenge.code_hash):
                        if challenge.attempts >= challenge.max_attempts:
                            challenge.status = PhoneVerificationChallenge.Status.LOCKED
                        challenge.save(update_fields=["attempts", "status", "updated_at"])
                        error = "El código no es válido."
                    else:
                        challenge.status = PhoneVerificationChallenge.Status.VERIFIED
                        challenge.consumed_at = now
                        challenge.save(update_fields=["attempts", "status", "consumed_at", "updated_at"])
                        verification = contact_verification_for(user)
                        verification.verified_phone = current_phone
                        verification.phone_verified_at = now
                        verification.save(update_fields=["verified_phone", "phone_verified_at", "updated_at"])
    if error:
        if challenge is not None:
            audit_log(
                user=actor or user,
                action="accounts.phone_verification.failed",
                target=challenge,
                result="failed",
                after={"attempts": challenge.attempts, "status": challenge.status},
                is_sensitive=True,
            )
        raise ValidationError(error)
    if verification is None or challenge is None:
        raise ValidationError("No fue posible completar la verificación.")
    audit_log(
        user=actor or user,
        action="accounts.phone_verification.completed",
        target=verification,
        is_sensitive=True,
    )
    return verification


def contact_status(user) -> dict[str, bool]:
    try:
        verification = user.contact_verification
    except ContactVerification.DoesNotExist:
        return {"email_verified": False, "phone_verified": False}
    return {
        "email_verified": verification.is_email_verified,
        "phone_verified": verification.is_phone_verified,
    }
