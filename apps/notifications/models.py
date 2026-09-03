from __future__ import annotations

from django.db import models
from django.utils import timezone

from apps.common.models import SoftDeleteModel, TimeStampedModel


class NotificationTemplate(TimeStampedModel, SoftDeleteModel):
    """Plantilla reutilizable para mensajes internos.

    Permite que personal no técnico prepare textos estándar desde la web sin
    editar HTML, código ni archivos del proyecto.
    """

    class TemplateType(models.TextChoices):
        GENERAL = "general", "General"
        SALE = "sale", "Venta / cotización"
        DOCUMENT = "document", "Documento"
        MAINTENANCE = "maintenance", "Mantenimiento"
        CUSTOMER_SERVICE = "customer_service", "Atención al cliente"
        SYSTEM = "system", "Sistema"

    name = models.CharField(max_length=140, unique=True, db_index=True)
    template_type = models.CharField(max_length=30, choices=TemplateType.choices, default=TemplateType.GENERAL, db_index=True)
    subject = models.CharField(max_length=180)
    body = models.TextField(help_text="Texto base. Puede contener variables documentadas en la interfaz.")
    is_active = models.BooleanField(default=True, db_index=True)
    created_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="created_notification_templates")

    class Meta:
        ordering = ["template_type", "name"]
        indexes = [models.Index(fields=["template_type", "is_active"])]
        verbose_name = "Plantilla de notificación"
        verbose_name_plural = "Plantillas de notificación"

    def __str__(self):
        return self.name


class NotificationMessage(TimeStampedModel, SoftDeleteModel):
    """Mensaje interno enviado a usuarios y/o clientes.

    Un único mensaje puede tener muchos destinatarios. Las lecturas se guardan
    en NotificationRecipient para mantener trazabilidad individual.
    """

    class MessageType(models.TextChoices):
        MESSAGE = "message", "Mensaje"
        ALERT = "alert", "Alerta"
        INVOICE = "invoice", "Factura"
        DOCUMENT = "document", "Documento"
        MAINTENANCE = "maintenance", "Mantenimiento"
        SYSTEM = "system", "Sistema"

    class Priority(models.TextChoices):
        NORMAL = "normal", "Normal"
        HIGH = "high", "Alta"
        URGENT = "urgent", "Urgente"

    class Status(models.TextChoices):
        DRAFT = "draft", "Borrador"
        SENT = "sent", "Enviado"
        ARCHIVED = "archived", "Archivado"

    title = models.CharField(max_length=180, db_index=True)
    body = models.TextField()
    message_type = models.CharField(max_length=30, choices=MessageType.choices, default=MessageType.MESSAGE, db_index=True)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.NORMAL, db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SENT, db_index=True)
    sender = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="sent_notifications")
    template = models.ForeignKey(NotificationTemplate, null=True, blank=True, on_delete=models.SET_NULL, related_name="messages")
    branch = models.ForeignKey("branches.Branch", null=True, blank=True, on_delete=models.SET_NULL, related_name="notifications")
    related_customer = models.ForeignKey("customers.Customer", null=True, blank=True, on_delete=models.SET_NULL, related_name="notifications")
    related_vehicle = models.ForeignKey("vehicles.Vehicle", null=True, blank=True, on_delete=models.SET_NULL, related_name="notifications")
    related_sale = models.ForeignKey("sales.SaleRecord", null=True, blank=True, on_delete=models.SET_NULL, related_name="notifications")
    related_document = models.ForeignKey("documents.PrivateDocument", null=True, blank=True, on_delete=models.SET_NULL, related_name="notifications")
    dedup_key = models.CharField(max_length=160, blank=True, db_index=True)
    sent_at = models.DateTimeField(default=timezone.now, db_index=True)
    created_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="created_notifications")

    class Meta:
        ordering = ["-sent_at", "-created_at"]
        indexes = [
            models.Index(fields=["status", "priority"]),
            models.Index(fields=["message_type", "sent_at"]),
            models.Index(fields=["branch", "sent_at"]),
            models.Index(fields=["sender", "sent_at"]),
            models.Index(fields=["sent_at"]),
        ]
        constraints = [
            models.UniqueConstraint(fields=["dedup_key"], condition=~models.Q(dedup_key=""), name="unique_notification_dedup_key"),
        ]
        verbose_name = "Notificación"
        verbose_name_plural = "Notificaciones"

    def __str__(self):
        return self.title

    @property
    def recipient_count(self):
        return self.recipients.count()


class NotificationRecipient(TimeStampedModel):
    class RecipientType(models.TextChoices):
        USER = "user", "Usuario interno"
        CUSTOMER = "customer", "Cliente"

    class DeliveryStatus(models.TextChoices):
        UNREAD = "unread", "No leído"
        READ = "read", "Leído"
        ARCHIVED = "archived", "Archivado"

    notification = models.ForeignKey(NotificationMessage, on_delete=models.CASCADE, related_name="recipients")
    recipient_type = models.CharField(max_length=20, choices=RecipientType.choices, db_index=True)
    user = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.CASCADE, related_name="notification_recipients")
    customer = models.ForeignKey("customers.Customer", null=True, blank=True, on_delete=models.CASCADE, related_name="notification_recipients")
    display_name_snapshot = models.CharField(max_length=180, blank=True)
    email_snapshot = models.EmailField(blank=True)
    status = models.CharField(max_length=20, choices=DeliveryStatus.choices, default=DeliveryStatus.UNREAD, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True, db_index=True)
    archived_at = models.DateTimeField(null=True, blank=True, db_index=True)

    class Meta:
        ordering = ["-notification__sent_at", "id"]
        constraints = [
            models.UniqueConstraint(fields=["notification", "user"], condition=models.Q(user__isnull=False), name="unique_notification_user_recipient"),
            models.UniqueConstraint(fields=["notification", "customer"], condition=models.Q(customer__isnull=False), name="unique_notification_customer_recipient"),
        ]
        indexes = [
            models.Index(fields=["recipient_type", "status"]),
            models.Index(fields=["user", "status"]),
            models.Index(fields=["customer", "status"]),
            models.Index(fields=["read_at"]),
        ]
        verbose_name = "Destinatario de notificación"
        verbose_name_plural = "Destinatarios de notificación"

    def __str__(self):
        return f"{self.notification.title} → {self.display_name_snapshot or self.user or self.customer}"

    @property
    def is_read(self):
        return self.status == self.DeliveryStatus.READ
