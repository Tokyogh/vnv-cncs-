"""ES: Este módulo define modelos persistentes, estados y restricciones para el dominio de configuración SRI heredada.

EN: This module defines persistent models, states, and constraints for the sri integration domain.

Contexto existente / Existing context:
Persistent domain models and database constraints for the sri integration domain.
"""

from __future__ import annotations

from django.core.validators import MinLengthValidator
from django.db import models

from apps.common.models import TimeStampedModel
from apps.common.validators import validate_upload_extension, validate_upload_size
from apps.documents.storage import PrivateMediaStorage


def sri_certificate_upload_to(instance, filename):
    return f"sri/certificates/company_{instance.company_id}/{filename}"


def sri_artifact_upload_to(instance, filename):
    """ES: Ubica artefactos tributarios bajo la ruta privada de la empresa.

    EN: Places tax artifacts under the company private path.
    """

    # ES: Ruta corta para respetar max_length y evitar rutas predecibles largas.
    # EN: Short path to honor max_length and avoid long predictable paths.
    return (
        f"sri/tax/{instance.document.configuration.company_id}/"
        f"{instance.document.access_key[-16:]}/{instance.kind}/{filename}"
    )


class SriConfiguration(TimeStampedModel):
    """Base de compatibilidad SRI para Ecuador.

    Esta app no afirma emisión oficial terminada. Deja lista la estructura para
    que la empresa complete datos reales, certificado, pruebas y validaciones
    tributarias con su equipo autorizado.
    """

    class Environment(models.TextChoices):
        TEST = "test", "Pruebas"
        PRODUCTION = "production", "Producción (bloqueada)"

    class Status(models.TextChoices):
        NOT_CONFIGURED = "not_configured", "No configurado"
        DRAFT = "draft", "Borrador"
        READY_FOR_TESTS = "ready_for_tests", "Listo para pruebas"
        READY_FOR_PRODUCTION = "ready_for_production", "Preparado para revisión productiva"
        ERROR = "error", "Con errores"

    company = models.OneToOneField("companies.Company", on_delete=models.CASCADE, related_name="sri_configuration")
    is_enabled = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Activa la preparación tributaria de esta empresa únicamente dentro del ambiente permitido.",
    )
    ruc = models.CharField(max_length=13, db_index=True)
    legal_name = models.CharField(max_length=180)
    commercial_name = models.CharField(max_length=140, blank=True)
    matrix_address = models.TextField(blank=True)
    environment = models.CharField(max_length=20, choices=Environment.choices, default=Environment.TEST, db_index=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.NOT_CONFIGURED, db_index=True)
    emission_type = models.CharField(max_length=10, default="1", help_text="Tipo de emisión SRI. Normalmente 1 = normal.")
    accounting_required = models.BooleanField(default=False)
    special_taxpayer_resolution = models.CharField(max_length=60, blank=True)
    withholding_agent_resolution = models.CharField(max_length=60, blank=True)
    taxpayer_regime = models.CharField(max_length=120, blank=True)
    electronic_signature_provider = models.CharField(max_length=120, blank=True)
    certificate_file = models.FileField(
        storage=PrivateMediaStorage(),
        upload_to=sri_certificate_upload_to,
        validators=[validate_upload_extension, validate_upload_size],
        blank=True,
        null=True,
    )
    certificate_password_reference = models.CharField(
        max_length=180,
        blank=True,
        help_text="Referencia segura a la clave del certificado. No guardar claves reales en texto plano.",
    )
    certificate_expires_at = models.DateField(null=True, blank=True)
    technical_contact_name = models.CharField(max_length=120, blank=True)
    technical_contact_email = models.EmailField(blank=True)
    notes = models.TextField(blank=True)
    last_validation_message = models.TextField(blank=True)

    class Meta:
        indexes = [models.Index(fields=["ruc", "environment", "status"]), models.Index(fields=["status"])]
        verbose_name = "Configuración SRI"
        verbose_name_plural = "Configuraciones SRI"

    def __str__(self):
        return f"SRI {self.company.commercial_name} ({self.get_environment_display()})"


class SriElectronicDocument(TimeStampedModel):
    """ES: Estado tributario separado de la factura comercial interna.

    EN: Tax workflow state kept separate from the internal commercial invoice.

    No almacena XML ni respuestas SOAP en claro. Esos artefactos pueden contener
    datos personales y solo deben persistirse mediante almacenamiento privado.
    """

    class Status(models.TextChoices):
        DRAFT = "draft", "Borrador"
        XML_GENERATED = "xml_generated", "XML generado (sin validar)"
        XSD_VALIDATED = "xsd_validated", "XML validado localmente con XSD configurado"
        SIGN_PENDING = "sign_pending", "Firma pendiente"
        SIGNED = "signed", "Firmado localmente (sin enviar)"
        RECEIVED = "received", "Recibido por SRI (no autorizado)"
        AUTHORIZATION_PENDING = "authorization_pending", "Recibido; autorización pendiente"
        AUTHORIZED = "authorized", "Autorizado por SRI"
        REJECTED = "rejected", "Rechazado por SRI"
        ERROR = "error", "Error"

    invoice = models.OneToOneField(
        "invoices.InvoiceRecord", on_delete=models.PROTECT, related_name="sri_electronic_document"
    )
    configuration = models.ForeignKey(
        SriConfiguration, on_delete=models.PROTECT, related_name="electronic_documents"
    )
    establishment = models.ForeignKey(
        "SriEstablishment", on_delete=models.PROTECT, related_name="electronic_documents"
    )
    status = models.CharField(max_length=32, choices=Status.choices, default=Status.DRAFT, db_index=True)
    environment = models.CharField(max_length=20, choices=SriConfiguration.Environment.choices, db_index=True)
    schema_version = models.CharField(max_length=12, default="2.1.0")
    sequential_number = models.PositiveIntegerField()
    access_key = models.CharField(max_length=49, unique=True, validators=[MinLengthValidator(49)])
    idempotency_key = models.CharField(max_length=64, unique=True)
    xml_sha256 = models.CharField(max_length=64, blank=True)
    authorization_number = models.CharField(max_length=80, blank=True, db_index=True)
    authorized_at = models.DateTimeField(null=True, blank=True)
    last_error_code = models.CharField(max_length=80, blank=True)
    last_error_detail = models.TextField(blank=True)
    created_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_sri_documents",
    )

    class Meta:
        indexes = [
            models.Index(fields=["configuration", "status"]),
            models.Index(fields=["environment", "status"]),
        ]
        verbose_name = "Documento electrónico SRI"
        verbose_name_plural = "Documentos electrónicos SRI"

    def __str__(self):
        return f"{self.access_key} · {self.get_status_display()}"

    @property
    def has_verifiable_authorization(self) -> bool:
        """ES: Exige estado, número y fecha para afirmar autorización SRI.

        EN: Requires status, number, and timestamp before claiming SRI authorization.
        """

        return bool(
            self.status == self.Status.AUTHORIZED
            and (self.authorization_number or "").strip()
            and self.authorized_at is not None
        )


class SriDocumentArtifact(TimeStampedModel):
    """ES: Artefacto tributario privado (XML firmado, respuestas, RIDE).

    EN: Private tax artifact (signed XML, responses, RIDE).

    Nunca se expone por URL pública: se resuelve mediante storage privado y
    permisos de backend. No almacena contraseñas ni claves privadas.
    """

    class Kind(models.TextChoices):
        SIGNED_XML = "signed_xml", "XML firmado"
        RECEIPT_RESPONSE = "receipt_response", "Respuesta de recepción"
        AUTHORIZATION_RESPONSE = "authorization_response", "Respuesta de autorización"
        AUTHORIZED_XML = "authorized_xml", "XML autorizado"
        RIDE_HTML = "ride_html", "RIDE HTML"
        RIDE_PDF = "ride_pdf", "RIDE PDF"

    document = models.ForeignKey(
        SriElectronicDocument, on_delete=models.CASCADE, related_name="artifacts"
    )
    kind = models.CharField(max_length=32, choices=Kind.choices, db_index=True)
    file = models.FileField(storage=PrivateMediaStorage(), upload_to=sri_artifact_upload_to)
    sha256 = models.CharField(max_length=64)
    size_bytes = models.PositiveBigIntegerField(default=0)
    content_type = models.CharField(max_length=80, blank=True)
    created_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_sri_artifacts",
    )

    class Meta:
        indexes = [models.Index(fields=["document", "kind", "created_at"])]
        ordering = ["-created_at", "-pk"]
        verbose_name = "Artefacto tributario SRI"
        verbose_name_plural = "Artefactos tributarios SRI"

    def __str__(self):
        return f"{self.document.access_key} · {self.get_kind_display()}"


class SriEstablishment(TimeStampedModel):
    configuration = models.ForeignKey(SriConfiguration, on_delete=models.CASCADE, related_name="establishments")
    establishment_code = models.CharField(max_length=3, db_index=True)
    emission_point_code = models.CharField(max_length=3, db_index=True)
    name = models.CharField(max_length=140)
    address = models.TextField(blank=True)
    branch = models.ForeignKey("branches.Branch", null=True, blank=True, on_delete=models.SET_NULL, related_name="sri_establishments")
    is_default = models.BooleanField(default=False, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["configuration", "establishment_code", "emission_point_code"],
                name="unique_sri_establishment_emission_point",
            )
        ]
        indexes = [models.Index(fields=["configuration", "is_active"]), models.Index(fields=["establishment_code", "emission_point_code"])]
        ordering = ["establishment_code", "emission_point_code"]
        verbose_name = "Establecimiento SRI"
        verbose_name_plural = "Establecimientos SRI"

    def __str__(self):
        return f"{self.establishment_code}-{self.emission_point_code} · {self.name}"


class SriSequence(TimeStampedModel):
    class DocumentType(models.TextChoices):
        INVOICE = "invoice", "Factura"
        CREDIT_NOTE = "credit_note", "Nota de crédito"
        DEBIT_NOTE = "debit_note", "Nota de débito"
        RETENTION = "retention", "Retención"
        WAYBILL = "waybill", "Guía de remisión"
        INTERNAL_RECEIPT = "internal_receipt", "Comprobante interno"

    establishment = models.ForeignKey(SriEstablishment, on_delete=models.CASCADE, related_name="sequences")
    document_type = models.CharField(max_length=30, choices=DocumentType.choices, db_index=True)
    current_number = models.PositiveIntegerField(default=0)
    start_number = models.PositiveIntegerField(default=1)
    max_number = models.PositiveIntegerField(default=999999999)
    is_active = models.BooleanField(default=True, db_index=True)
    notes = models.TextField(blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["establishment", "document_type"], name="unique_sri_sequence_document_type")]
        indexes = [models.Index(fields=["document_type", "is_active"])]
        ordering = ["establishment", "document_type"]
        verbose_name = "Secuencia SRI"
        verbose_name_plural = "Secuencias SRI"

    def __str__(self):
        return f"{self.establishment} · {self.get_document_type_display()}"

    @property
    def next_number_preview(self):
        next_number = max(self.current_number + 1, self.start_number)
        return f"{self.establishment.establishment_code}-{self.establishment.emission_point_code}-{next_number:09d}"
