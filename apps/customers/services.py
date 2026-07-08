from __future__ import annotations

from django.db import transaction
from django.utils import timezone

from apps.audit.services import audit_log
from apps.customers.models import Customer, CustomerNote, CustomerVehicleInterest


def _customer_snapshot(customer: Customer) -> dict:
    return {
        "customer_type": customer.customer_type,
        "identification_number": customer.identification_number,
        "display_name": customer.display_name,
        "email": customer.email,
        "phone": customer.phone,
        "whatsapp": customer.whatsapp,
        "status": customer.status,
        "assigned_branch": customer.assigned_branch_id,
        "assigned_advisor": customer.assigned_advisor_id,
    }


@transaction.atomic
def create_customer(*, actor, form) -> Customer:
    customer = form.save(commit=False)
    customer.created_by = actor if getattr(actor, "is_authenticated", False) else None
    customer.save()
    form.save_m2m()
    audit_log(user=actor, action="customers.create", target=customer, after=_customer_snapshot(customer))
    return customer


@transaction.atomic
def update_customer(*, actor, customer: Customer, form) -> Customer:
    before = _customer_snapshot(customer)
    customer = form.save(commit=False)
    customer.save()
    form.save_m2m()
    audit_log(user=actor, action="customers.update", target=customer, before=before, after=_customer_snapshot(customer))
    return customer


@transaction.atomic
def archive_customer(*, actor, customer: Customer) -> Customer:
    before = _customer_snapshot(customer)
    customer.status = Customer.Status.ARCHIVED
    customer.is_deleted = False
    customer.save(update_fields=["status", "is_deleted", "updated_at"])
    audit_log(user=actor, action="customers.archive", target=customer, before=before, after=_customer_snapshot(customer))
    return customer


@transaction.atomic
def activate_customer(*, actor, customer: Customer) -> Customer:
    before = _customer_snapshot(customer)
    customer.status = Customer.Status.ACTIVE
    customer.deleted_at = None
    customer.is_deleted = False
    customer.save(update_fields=["status", "deleted_at", "is_deleted", "updated_at"])
    audit_log(user=actor, action="customers.activate", target=customer, before=before, after=_customer_snapshot(customer))
    return customer


@transaction.atomic
def soft_delete_customer(*, actor, customer: Customer) -> Customer:
    before = _customer_snapshot(customer)
    customer.is_deleted = True
    customer.deleted_at = timezone.now()
    customer.status = Customer.Status.ARCHIVED
    customer.save(update_fields=["is_deleted", "deleted_at", "status", "updated_at"])
    audit_log(user=actor, action="customers.soft_delete", target=customer, before=before, after=_customer_snapshot(customer))
    return customer


@transaction.atomic
def add_customer_note(*, actor, customer: Customer, form) -> CustomerNote:
    note = form.save(commit=False)
    note.customer = customer
    note.created_by = actor if getattr(actor, "is_authenticated", False) else None
    note.save()
    audit_log(user=actor, action="customers.note_create", target=customer, after={"note": note.title or note.note_type, "important": note.is_important})
    return note


@transaction.atomic
def add_vehicle_interest(*, actor, customer: Customer, form) -> CustomerVehicleInterest:
    interest = form.save(commit=False)
    interest.customer = customer
    interest.created_by = actor if getattr(actor, "is_authenticated", False) else None
    interest.save()
    audit_log(
        user=actor,
        action="customers.interest_create",
        target=customer,
        after={"vehicle": interest.vehicle_id, "brand": interest.brand, "model": interest.model_name, "status": interest.status},
    )
    return interest
