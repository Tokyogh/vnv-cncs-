"""ES: Este módulo define modelos persistentes, estados y restricciones para el dominio de notificaciones.

EN: This module defines persistent models, states, and constraints for the notifications domain.

Contexto existente / Existing context:
Persistent domain models and database constraints for the notifications domain.
"""

from __future__ import annotations

from django.core.validators import RegexValidator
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
    whatsapp_template_name = models.CharField(
        max_length=512,
        blank=True,
        validators=[
            RegexValidator(
                regex=r"^[a-z0-9_]+$",
                message="Use únicamente el nombre aprobado en minúsculas, números y guiones bajos.",
            )
        ],
        help_text="Nombre exacto de la plantilla aprobada por WhatsApp Business; no es el nombre interno.",
    )
    whatsapp_language_code = models.CharField(
        max_length=16,
        blank=True,
        default="es",
        validators=[
            RegexValidator(
                regex=r"^[a-z]{2,3}(?:_[A-Z]{2})?$",
                message="Use un código de idioma como es o es_MX.",
            )
        ],
        help_text="Código de idioma aprobado por el proveedor, por ejemplo es o es_MX.",
    )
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
        INVOICE = "invoice", "Documento comercial"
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
    def sender_display_name(self):
        """Return a stable label for automated messages or deleted users."""

        if not self.sender_id or self.sender is None:
            return "Sistema"
        return self.sender.get_full_name() or self.sender.username or self.sender.email or "Usuario no disponible"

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
        recipient = self.display_name_snapshot
        if not recipient and self.user_id and self.user is not None:
            recipient = self.user.get_full_name() or self.user.username or self.user.email
        if not recipient and self.customer_id and self.customer is not None:
            recipient = self.customer.display_name
        return f"{self.notification.title} → {recipient or 'Destinatario no disponible'}"

    @property
    def is_read(self):
        return self.status == self.DeliveryStatus.READ


class NotificationDelivery(TimeStampedModel):
    """ES: Registra una entrega externa sin confundir aceptación con entrega.

    EN: Tracks an external delivery without conflating acceptance with delivery.
    """

    class Channel(models.TextChoices):
        EMAIL = "email", "Correo"
        WHATSAPP = "whatsapp", "WhatsApp Business"

    class Purpose(models.TextChoices):
        TRANSACTIONAL = "transactional", "Transaccional"
        PROMOTIONAL = "promotional", "Promocional"

    class Status(models.TextChoices):
        QUEUED = "queued", "En cola"
        PROCESSING = "processing", "Procesando"
        ACCEPTED = "accepted", "Aceptada por proveedor"
        DELIVERED = "delivered", "Entregada"
        RETRY = "retry", "Pendiente de reintento"
        FAILED = "failed", "Fallida"
        CANCELLED = "cancelled", "Cancelada"

    recipient = models.ForeignKey(NotificationRecipient, on_delete=models.CASCADE, related_name="deliveries")
    channel = models.CharField(max_length=20, choices=Channel.choices, db_index=True)
    purpose = models.CharField(max_length=20, choices=Purpose.choices, default=Purpose.TRANSACTIONAL, db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.QUEUED, db_index=True)
    provider = models.CharField(max_length=40, default="disabled")
    provider_message_id = models.CharField(max_length=180, blank=True, db_index=True)
    idempotency_key = models.CharField(max_length=180, unique=True)
    destination_hint = models.CharField(max_length=80, blank=True)
    attempt_count = models.PositiveSmallIntegerField(default=0)
    max_attempts = models.PositiveSmallIntegerField(default=3)
    next_attempt_at = models.DateTimeField(null=True, blank=True, db_index=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    failed_at = models.DateTimeField(null=True, blank=True)
    last_error_code = models.CharField(max_length=80, blank=True)
    last_error_detail = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "next_attempt_at"]),
            models.Index(fields=["channel", "provider", "status"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "provider_message_id"],
                condition=~models.Q(provider_message_id=""),
                name="unique_notification_provider_message",
            ),
        ]
        verbose_name = "Entrega de notificación"
        verbose_name_plural = "Entregas de notificaciones"

    def __str__(self):
        return f"{self.get_channel_display()} · {self.get_status_display()} · {self.destination_hint}"


class NotificationWebhookEvent(TimeStampedModel):
    """ES: Conserva la huella de callbacks autenticados para evitar replay.

    EN: Stores authenticated callback fingerprints to prevent replay.
    """

    provider = models.CharField(max_length=40)
    event_id = models.CharField(max_length=180)
    delivery = models.ForeignKey(NotificationDelivery, on_delete=models.CASCADE, related_name="webhook_events")
    payload_digest = models.CharField(max_length=64)
    reported_status = models.CharField(max_length=30)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["provider", "event_id"], name="unique_notification_provider_event")
        ]
        ordering = ["-created_at"]


class CustomerNotificationPreference(TimeStampedModel):
    customer = models.OneToOneField(
        "customers.Customer",
        on_delete=models.CASCADE,
        related_name="notification_preference",
    )
    invoice_updates = models.BooleanField(default=True)
    document_updates = models.BooleanField(default=True)
    service_updates = models.BooleanField(default=True)
    general_alerts = models.BooleanField(default=True)
    email_enabled = models.BooleanField(
        default=False,
        help_text="Reserva la preferencia; no activa envíos externos sin un proveedor configurado.",
    )
    whatsapp_enabled = models.BooleanField(
        default=False,
        help_text="Reserva la preferencia; WhatsApp permanece inactivo sin proveedor y consentimiento.",
    )

    class Meta:
        verbose_name = "Preferencia de notificaciones de cliente"
        verbose_name_plural = "Preferencias de notificaciones de clientes"

    def __str__(self):
        return f"Preferencias de {self.customer.display_name}"

    def allows(self, message_type: str) -> bool:
        mapping = {
            NotificationMessage.MessageType.INVOICE: self.invoice_updates,
            NotificationMessage.MessageType.DOCUMENT: self.document_updates,
            NotificationMessage.MessageType.MAINTENANCE: self.service_updates,
            NotificationMessage.MessageType.ALERT: self.general_alerts,
            NotificationMessage.MessageType.SYSTEM: self.general_alerts,
        }
        return mapping.get(message_type, self.general_alerts)


class Campaign(TimeStampedModel, SoftDeleteModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Borrador"
        REVIEW = "review", "En revisión"
        READY = "ready", "Lista para confirmar"
        SENT = "sent", "Enviada"
        CANCELLED = "cancelled", "Cancelada"

    class SegmentType(models.TextChoices):
        ALL = "all", "Todos los clientes"
        RECENT = "recent", "Actividad reciente"
        INACTIVE = "inactive", "Clientes inactivos"
        BUYERS = "buyers", "Compradores"
        BRAND = "brand", "Interés o compra por marca"
        MODEL = "model", "Interés o compra por modelo"
        CREATED_RANGE = "created_range", "Alta en rango de fechas"
        SERVICE = "service", "Clientes de postventa"

    class Channel(models.TextChoices):
        IN_APP = "in_app", "Notificación registrada"

    class ConsentPurpose(models.TextChoices):
        MARKETING = "marketing", "Marketing"
        COMMERCIAL_CONTACT = "commercial_contact", "Contacto comercial"

    name = models.CharField(max_length=160, db_index=True)
    branch = models.ForeignKey("branches.Branch", on_delete=models.PROTECT, related_name="notification_campaigns")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT, db_index=True)
    segment_type = models.CharField(max_length=30, choices=SegmentType.choices, default=SegmentType.ALL, db_index=True)
    inactivity_days = models.PositiveSmallIntegerField(default=90)
    brand = models.ForeignKey("vehicles.VehicleBrand", null=True, blank=True, on_delete=models.PROTECT, related_name="notification_campaigns")
    vehicle_model = models.ForeignKey("vehicles.VehicleModel", null=True, blank=True, on_delete=models.PROTECT, related_name="notification_campaigns")
    customer_created_from = models.DateField(null=True, blank=True)
    customer_created_to = models.DateField(null=True, blank=True)
    template = models.ForeignKey(NotificationTemplate, null=True, blank=True, on_delete=models.SET_NULL, related_name="campaigns")
    subject = models.CharField(max_length=180, blank=True)
    body = models.TextField(blank=True)
    channel = models.CharField(max_length=20, choices=Channel.choices, default=Channel.IN_APP)
    consent_purpose = models.CharField(max_length=32, choices=ConsentPurpose.choices, default=ConsentPurpose.MARKETING)
    recipient_count = models.PositiveIntegerField(default=0)
    calculated_at = models.DateTimeField(null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="created_campaigns")
    reviewed_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="reviewed_campaigns")
    confirmed_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="confirmed_campaigns")
    notification = models.OneToOneField(NotificationMessage, null=True, blank=True, on_delete=models.SET_NULL, related_name="campaign")

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["branch", "status"]), models.Index(fields=["segment_type", "created_at"])]

    def __str__(self):
        return self.name


class CampaignRecipient(TimeStampedModel):
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name="recipient_snapshots")
    customer = models.ForeignKey("customers.Customer", null=True, blank=True, on_delete=models.SET_NULL, related_name="campaign_snapshots")
    display_name_snapshot = models.CharField(max_length=180)
    email_snapshot = models.EmailField(blank=True)
    phone_snapshot = models.CharField(max_length=30, blank=True)
    rendered_subject = models.CharField(max_length=180, blank=True)
    rendered_body = models.TextField(blank=True)

    class Meta:
        ordering = ["id"]
        constraints = [models.UniqueConstraint(fields=["campaign", "customer"], name="unique_campaign_customer_snapshot")]
        indexes = [models.Index(fields=["campaign", "created_at"])]

    def __str__(self):
        return f"{self.campaign} â†’ {self.display_name_snapshot}"
