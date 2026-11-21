"""ES: Regla central y de solo lectura para el distintivo de perfil verificado.

EN: Central read-only policy for the verified-profile badge.
"""

from __future__ import annotations

from dataclasses import dataclass

from apps.accounts.models import ContactVerification
from apps.common.normalization import normalize_email, normalize_phone
from apps.customers.models import Customer, CustomerIdentityVerification


@dataclass(frozen=True, slots=True)
class CustomerVerificationStatus:
    """ES: Expone hechos separados; solo ``profile_verified`` gobierna la insignia.

    EN: Exposes separate facts; only ``profile_verified`` governs the badge.
    """

    email_confirmed: bool
    phone_confirmed: bool
    identity_reviewed: bool
    identity_officially_verified: bool
    identity_current: bool
    revoked: bool
    profile_verified: bool


def customer_verification_status(customer: Customer) -> CustomerVerificationStatus:
    """ES: Deriva el estado sin convertir formato de cédula en prueba de identidad.

    EN: Derives status without treating ID-number format as identity proof.
    """

    account = customer.account
    email_confirmed = phone_confirmed = False
    if account is not None and account.is_active:
        try:
            contact = account.contact_verification
        except ContactVerification.DoesNotExist:
            contact = None
        email_confirmed = bool(
            contact
            and contact.is_email_verified
            and normalize_email(customer.email) == normalize_email(account.email)
        )
        phone_confirmed = bool(
            contact
            and contact.is_phone_verified
            and normalize_phone(customer.phone) == normalize_phone(account.phone)
        )

    try:
        identity = customer.identity_verification
    except CustomerIdentityVerification.DoesNotExist:
        identity = None
    revoked = bool(identity and identity.status == CustomerIdentityVerification.Status.REVOKED)
    identity_current = bool(identity and identity.matches_current_identity)
    identity_reviewed = bool(
        identity
        and not revoked
        and identity_current
        and identity.status
        in (
            CustomerIdentityVerification.Status.REVIEWED,
            CustomerIdentityVerification.Status.OFFICIALLY_VERIFIED,
        )
    )
    identity_officially_verified = bool(
        identity_reviewed
        and identity.status == CustomerIdentityVerification.Status.OFFICIALLY_VERIFIED
    )
    eligible_profile = bool(
        customer.customer_type == Customer.CustomerType.NATURAL
        and not customer.is_deleted
        and customer.status in (Customer.Status.ACTIVE, Customer.Status.VIP)
        and account is not None
        and account.is_active
    )
    return CustomerVerificationStatus(
        email_confirmed=email_confirmed,
        phone_confirmed=phone_confirmed,
        identity_reviewed=identity_reviewed,
        identity_officially_verified=identity_officially_verified,
        identity_current=identity_current,
        revoked=revoked,
        profile_verified=bool(
            eligible_profile and email_confirmed and phone_confirmed and identity_reviewed
        ),
    )
