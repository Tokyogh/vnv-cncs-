"""ES: Modelos, estados y restricciones persistentes del agendamiento comercial.

EN: Persistent models, states, and constraints for commercial scheduling.
"""

from __future__ import annotations

import uuid

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q

from apps.common.models import TimeStampedModel


class AppointmentType(TimeStampedModel):
    """ES: Define un servicio agendable sin mezclarlo con una orden de postventa.

    EN: Defines a schedulable service without conflating it with a post-sales order.
    """

    code = models.SlugField(max_length=60, unique=True, db_index=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveSmallIntegerField(
        default=30,
        validators=[MinValueValidator(15), MaxValueValidator(480)],
    )
    default_capacity = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
    )
    requires_vehicle = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["name", "pk"]
        verbose_name = "Tipo de cita"
        verbose_name_plural = "Tipos de cita"

    def __str__(self):
        return self.name


class AppointmentAvailability(TimeStampedModel):
    """ES: Ventana semanal y capacidad autorizada de una sucursal.

    EN: Authorized weekly window and capacity for a branch.
    """

    class Weekday(models.IntegerChoices):
        MONDAY = 0, "Lunes"
        TUESDAY = 1, "Martes"
        WEDNESDAY = 2, "Miércoles"
        THURSDAY = 3, "Jueves"
        FRIDAY = 4, "Viernes"
        SATURDAY = 5, "Sábado"
        SUNDAY = 6, "Domingo"

    branch = models.ForeignKey(
        "branches.Branch",
        on_delete=models.PROTECT,
        related_name="appointment_availabilities",
    )
    appointment_type = models.ForeignKey(
        AppointmentType,
        on_delete=models.PROTECT,
        related_name="availabilities",
    )
    weekday = models.PositiveSmallIntegerField(choices=Weekday.choices, db_index=True)
    starts_at = models.TimeField()
    ends_at = models.TimeField()
    slot_minutes = models.PositiveSmallIntegerField(
        default=30,
        validators=[MinValueValidator(15), MaxValueValidator(480)],
    )
    capacity = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
    )
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["branch", "appointment_type", "weekday", "starts_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["branch", "appointment_type", "weekday", "starts_at", "ends_at"],
                name="unique_appointment_availability_window",
            )
        ]
        indexes = [
            models.Index(fields=["branch", "appointment_type", "weekday", "is_active"]),
        ]
        verbose_name = "Disponibilidad de citas"
        verbose_name_plural = "Disponibilidades de citas"

    def clean(self):
        if self.ends_at <= self.starts_at:
            raise ValidationError({"ends_at": "La hora final debe ser posterior a la inicial."})

    def __str__(self):
        return f"{self.branch} · {self.appointment_type} · {self.get_weekday_display()}"


class AppointmentRequest(TimeStampedModel):
    """ES: Solicitud del cliente y cita confirmada dentro de una máquina de estados.

    EN: Customer request and confirmed appointment governed by a state machine.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente"
        CONTACTING = "contacting", "En contacto"
        AWAITING_CUSTOMER = "awaiting_customer", "Pendiente de respuesta del cliente"
        CONFIRMED = "confirmed", "Confirmada"
        REJECTED = "rejected", "Rechazada"
        CANCELLED = "cancelled", "Cancelada"
        RESCHEDULE_PROPOSED = "reschedule_proposed", "Reprogramación propuesta"
        COMPLETED = "completed", "Completada"
        NO_SHOW = "no_show", "No presentada"

    class Source(models.TextChoices):
        PORTAL = "portal", "Portal del cliente"
        PHONE = "phone", "Atención telefónica"
        IN_PERSON = "in_person", "Atención presencial"
        INTERNAL = "internal", "Gestión interna"

    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    customer = models.ForeignKey(
        "customers.Customer",
        on_delete=models.PROTECT,
        related_name="appointment_requests",
    )
    requested_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="requested_appointments",
    )
    appointment_type = models.ForeignKey(
        AppointmentType,
        on_delete=models.PROTECT,
        related_name="requests",
    )
    branch = models.ForeignKey(
        "branches.Branch",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="appointment_requests",
    )
    province = models.CharField(max_length=90, blank=True, db_index=True)
    city = models.CharField(max_length=90, blank=True, db_index=True)
    vehicle = models.ForeignKey(
        "vehicles.Vehicle",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="appointment_requests",
    )
    assigned_staff = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_appointments",
    )
    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.PORTAL)
    preferred_start = models.DateTimeField(db_index=True)
    preferred_end = models.DateTimeField()
    proposed_start = models.DateTimeField(null=True, blank=True)
    proposed_end = models.DateTimeField(null=True, blank=True)
    confirmed_start = models.DateTimeField(null=True, blank=True, db_index=True)
    confirmed_end = models.DateTimeField(null=True, blank=True, db_index=True)
    customer_notes = models.TextField(blank=True)
    staff_response = models.TextField(blank=True)
    resolution_reason = models.CharField(max_length=300, blank=True)
    contacted_at = models.DateTimeField(null=True, blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    confirmed_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="confirmed_appointments",
    )
    created_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_appointments",
    )
    version = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["-created_at", "-pk"]
        indexes = [
            models.Index(fields=["branch", "status", "preferred_start"]),
            models.Index(fields=["customer", "status", "-created_at"]),
            models.Index(fields=["assigned_staff", "status", "preferred_start"]),
            models.Index(fields=["branch", "appointment_type", "confirmed_start", "confirmed_end"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(preferred_end__gt=models.F("preferred_start")),
                name="appointment_preferred_end_after_start",
            ),
            models.CheckConstraint(
                condition=(Q(proposed_start__isnull=True) & Q(proposed_end__isnull=True))
                | (Q(proposed_start__isnull=False) & Q(proposed_end__gt=models.F("proposed_start"))),
                name="appointment_valid_proposal_pair",
            ),
            models.CheckConstraint(
                condition=(Q(confirmed_start__isnull=True) & Q(confirmed_end__isnull=True))
                | (Q(confirmed_start__isnull=False) & Q(confirmed_end__gt=models.F("confirmed_start"))),
                name="appointment_valid_confirmation_pair",
            ),
        ]
        verbose_name = "Solicitud de cita"
        verbose_name_plural = "Solicitudes de citas"

    @property
    def is_terminal(self):
        return self.status in {
            self.Status.REJECTED,
            self.Status.CANCELLED,
            self.Status.COMPLETED,
            self.Status.NO_SHOW,
        }

    @property
    def display_start(self):
        return self.confirmed_start or self.proposed_start or self.preferred_start

    def clean(self):
        """ES: Rechaza pares horarios incompletos y relaciones entre sucursales.

        EN: Rejects incomplete time pairs and cross-branch relationships.
        """

        errors = {}
        if self.preferred_end and self.preferred_start and self.preferred_end <= self.preferred_start:
            errors["preferred_end"] = "La hora final debe ser posterior a la inicial."
        if self.proposed_start and not self.proposed_end:
            errors["proposed_end"] = "La propuesta necesita hora final."
        if self.proposed_end and not self.proposed_start:
            errors["proposed_start"] = "La propuesta necesita hora inicial."
        if self.confirmed_start and not self.confirmed_end:
            errors["confirmed_end"] = "La confirmación necesita hora final."
        if self.confirmed_end and not self.confirmed_start:
            errors["confirmed_start"] = "La confirmación necesita hora inicial."
        if self.status == self.Status.CONFIRMED and not self.branch_id:
            errors["branch"] = "Define la sucursal acordada antes de confirmar la cita."
        if self.branch_id and self.vehicle_id and self.vehicle.branch_id and self.vehicle.branch_id != self.branch_id:
            errors["vehicle"] = "El vehículo pertenece a otra sucursal."
        if self.appointment_type_id and self.appointment_type.requires_vehicle and not self.vehicle_id:
            errors["vehicle"] = "Este tipo de cita requiere seleccionar un vehículo."
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.public_id} · {self.customer} · {self.get_status_display()}"


class AppointmentHistory(TimeStampedModel):
    """ES: Evidencia inmutable de cada transición o acción relevante.

    EN: Immutable evidence for every relevant transition or action.
    """

    appointment = models.ForeignKey(
        AppointmentRequest,
        on_delete=models.CASCADE,
        related_name="history",
    )
    action = models.CharField(max_length=60, db_index=True)
    previous_status = models.CharField(max_length=30, blank=True)
    new_status = models.CharField(max_length=30, choices=AppointmentRequest.Status.choices)
    actor = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="appointment_history_entries",
    )
    note = models.CharField(max_length=500, blank=True)
    snapshot = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        indexes = [models.Index(fields=["appointment", "-created_at"])]
        verbose_name = "Historial de cita"
        verbose_name_plural = "Historial de citas"


class AppointmentContact(TimeStampedModel):
    """ES: Registra intentos humanos de contacto sin fingir confirmación automática.

    EN: Records human contact attempts without pretending an automatic confirmation.
    """

    class Channel(models.TextChoices):
        PHONE = "phone", "Teléfono"
        EMAIL = "email", "Correo"
        IN_PERSON = "in_person", "Presencial"
        OTHER = "other", "Otro"

    class Outcome(models.TextChoices):
        REACHED = "reached", "Contacto realizado"
        NO_ANSWER = "no_answer", "Sin respuesta"
        FAILED = "failed", "Contacto fallido"

    appointment = models.ForeignKey(
        AppointmentRequest,
        on_delete=models.CASCADE,
        related_name="contacts",
    )
    channel = models.CharField(max_length=20, choices=Channel.choices)
    outcome = models.CharField(max_length=20, choices=Outcome.choices)
    note = models.CharField(max_length=500, blank=True)
    contacted_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="appointment_contacts",
    )

    class Meta:
        ordering = ["-created_at", "-pk"]
        indexes = [models.Index(fields=["appointment", "-created_at"])]
        verbose_name = "Contacto de cita"
        verbose_name_plural = "Contactos de citas"
