from __future__ import annotations

from django.db.models import Count, Q

from apps.notifications.models import NotificationMessage, NotificationRecipient, NotificationTemplate


def notification_messages_queryset(*, query="", message_type="", priority="", branch=None):
    qs = NotificationMessage.objects.filter(is_deleted=False).select_related(
        "sender", "branch", "related_customer", "related_vehicle", "related_sale", "related_document", "template"
    ).prefetch_related("recipients")
    if query:
        qs = qs.filter(
            Q(title__icontains=query)
            | Q(body__icontains=query)
            | Q(sender__first_name__icontains=query)
            | Q(sender__last_name__icontains=query)
            | Q(sender__email__icontains=query)
            | Q(related_customer__first_name__icontains=query)
            | Q(related_customer__last_name__icontains=query)
            | Q(related_customer__business_name__icontains=query)
            | Q(related_customer__identification_number__icontains=query)
            | Q(related_vehicle__internal_code__icontains=query)
            | Q(related_vehicle__vin__icontains=query)
            | Q(related_vehicle__plate__icontains=query)
            | Q(related_sale__number__icontains=query)
        )
    if message_type:
        qs = qs.filter(message_type=message_type)
    if priority:
        qs = qs.filter(priority=priority)
    if branch:
        qs = qs.filter(branch=branch)
    return qs.annotate(total_recipients=Count("recipients", distinct=True)).order_by("-sent_at", "-created_at")


def notification_detail_queryset():
    return NotificationMessage.objects.filter(is_deleted=False).select_related(
        "sender", "branch", "related_customer", "related_vehicle", "related_sale", "related_document", "template"
    ).prefetch_related("recipients__user", "recipients__customer")


def user_inbox_queryset(user, *, query="", status=""):
    qs = NotificationRecipient.objects.filter(
        user=user,
        notification__is_deleted=False,
        notification__status=NotificationMessage.Status.SENT,
    ).select_related("notification", "notification__sender", "notification__branch")
    if query:
        qs = qs.filter(Q(notification__title__icontains=query) | Q(notification__body__icontains=query) | Q(notification__sender__email__icontains=query))
    if status:
        qs = qs.filter(status=status)
    return qs.order_by("-notification__sent_at", "-created_at")


def sent_notifications_queryset(user=None, *, query=""):
    qs = notification_messages_queryset(query=query)
    if user is not None and not getattr(user, "is_superuser", False):
        qs = qs.filter(sender=user)
    return qs


def notification_templates_queryset(*, query="", template_type=""):
    qs = NotificationTemplate.objects.filter(is_deleted=False)
    if query:
        qs = qs.filter(Q(name__icontains=query) | Q(subject__icontains=query) | Q(body__icontains=query))
    if template_type:
        qs = qs.filter(template_type=template_type)
    return qs.order_by("template_type", "name")


def notification_metrics(user=None):
    messages = NotificationMessage.objects.filter(is_deleted=False)
    recipients = NotificationRecipient.objects.all()
    if user is not None and not getattr(user, "is_superuser", False):
        recipients = recipients.filter(user=user)
    return {
        "sent_messages": messages.filter(status=NotificationMessage.Status.SENT).count(),
        "urgent_messages": messages.filter(priority=NotificationMessage.Priority.URGENT, status=NotificationMessage.Status.SENT).count(),
        "unread_for_user": recipients.filter(status=NotificationRecipient.DeliveryStatus.UNREAD).count(),
        "templates": NotificationTemplate.objects.filter(is_deleted=False, is_active=True).count(),
    }
