from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.audit.services import audit_log
from apps.notifications.models import NotificationMessage, NotificationRecipient, NotificationTemplate


def _message_snapshot(message: NotificationMessage):
    return {
        "title": message.title,
        "message_type": message.message_type,
        "priority": message.priority,
        "status": message.status,
        "branch_id": message.branch_id,
        "related_customer_id": message.related_customer_id,
        "related_vehicle_id": message.related_vehicle_id,
        "related_sale_id": message.related_sale_id,
        "related_document_id": message.related_document_id,
    }


def _template_snapshot(template: NotificationTemplate):
    return {"name": template.name, "template_type": template.template_type, "subject": template.subject, "is_active": template.is_active}


def _user_display_name(user):
    return user.get_full_name() or user.username or user.email


def _customer_display_name(customer):
    return customer.display_name or customer.email or customer.identification_number or f"Cliente #{customer.pk}"


@transaction.atomic
def create_notification_message(*, actor, form) -> NotificationMessage:
    users = list(form.cleaned_data.get("recipient_users") or [])
    customers = list(form.cleaned_data.get("recipient_customers") or [])
    if not users and not customers:
        raise ValidationError("Selecciona al menos un usuario interno o cliente destinatario.")
    message = form.save(commit=False)
    message.sender = actor if getattr(actor, "is_authenticated", False) else None
    message.created_by = actor if getattr(actor, "is_authenticated", False) else None
    message.status = NotificationMessage.Status.SENT
    if not message.sent_at:
        message.sent_at = timezone.now()
    message.save()
    recipients = []
    for user in users:
        recipients.append(
            NotificationRecipient(
                notification=message,
                recipient_type=NotificationRecipient.RecipientType.USER,
                user=user,
                display_name_snapshot=_user_display_name(user),
                email_snapshot=user.email or "",
            )
        )
    for customer in customers:
        recipients.append(
            NotificationRecipient(
                notification=message,
                recipient_type=NotificationRecipient.RecipientType.CUSTOMER,
                customer=customer,
                display_name_snapshot=_customer_display_name(customer),
                email_snapshot=customer.email or "",
            )
        )
    NotificationRecipient.objects.bulk_create(recipients, ignore_conflicts=True)
    audit_log(user=actor, action="notifications.message.send", target=message, after={**_message_snapshot(message), "recipients": len(recipients)})
    return message


@transaction.atomic
def mark_recipient_read(*, actor, recipient: NotificationRecipient) -> NotificationRecipient:
    if recipient.status != NotificationRecipient.DeliveryStatus.READ:
        before = {"status": recipient.status, "read_at": recipient.read_at.isoformat() if recipient.read_at else None}
        recipient.status = NotificationRecipient.DeliveryStatus.READ
        recipient.read_at = timezone.now()
        recipient.save(update_fields=["status", "read_at", "updated_at"])
        audit_log(user=actor, action="notifications.recipient.read", target=recipient.notification, before=before, after={"status": recipient.status, "read_at": recipient.read_at.isoformat()})
    return recipient


@transaction.atomic
def archive_recipient(*, actor, recipient: NotificationRecipient) -> NotificationRecipient:
    before = {"status": recipient.status}
    recipient.status = NotificationRecipient.DeliveryStatus.ARCHIVED
    recipient.archived_at = timezone.now()
    recipient.save(update_fields=["status", "archived_at", "updated_at"])
    audit_log(user=actor, action="notifications.recipient.archive", target=recipient.notification, before=before, after={"status": recipient.status})
    return recipient


@transaction.atomic
def archive_message(*, actor, message: NotificationMessage) -> NotificationMessage:
    before = _message_snapshot(message)
    message.status = NotificationMessage.Status.ARCHIVED
    message.is_deleted = True
    message.deleted_at = timezone.now()
    message.save(update_fields=["status", "is_deleted", "deleted_at", "updated_at"])
    audit_log(user=actor, action="notifications.message.archive", target=message, before=before, after={"status": message.status, "is_deleted": True})
    return message


@transaction.atomic
def create_notification_template(*, actor, form) -> NotificationTemplate:
    template = form.save(commit=False)
    template.created_by = actor if getattr(actor, "is_authenticated", False) else None
    template.save()
    audit_log(user=actor, action="notifications.template.create", target=template, after=_template_snapshot(template))
    return template


@transaction.atomic
def update_notification_template(*, actor, template: NotificationTemplate, form) -> NotificationTemplate:
    before = _template_snapshot(template)
    template = form.save()
    audit_log(user=actor, action="notifications.template.update", target=template, before=before, after=_template_snapshot(template))
    return template


@transaction.atomic
def archive_notification_template(*, actor, template: NotificationTemplate) -> NotificationTemplate:
    before = _template_snapshot(template)
    template.is_active = False
    template.soft_delete()
    audit_log(user=actor, action="notifications.template.archive", target=template, before=before, after={"is_active": False, "is_deleted": True})
    return template
