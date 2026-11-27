"""ES: Este módulo define formularios y validación de entrada en backend para el dominio de continuidad.

EN: This module defines forms and server-side input validation for the continuity domain.

Contexto existente / Existing context:
Server-side forms and input validation for the continuity domain.
"""

from django import forms

from apps.continuity.models import BackupPolicy, BackupRecord, RestoreDrill


class BackupCreateForm(forms.Form):
    backup_type = forms.ChoiceField(label="Tipo de backup", choices=BackupRecord.BackupType.choices, initial=BackupRecord.BackupType.FULL)
    notes = forms.CharField(required=False, label="Notas", widget=forms.Textarea(attrs={"rows": 3}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class BackupPolicyForm(forms.ModelForm):
    class Meta:
        model = BackupPolicy
        fields = [
            "name", "is_active", "frequency", "retention_days", "include_database", "include_media",
            "include_private", "external_copy_required", "destination_hint", "next_review_at", "notes",
        ]
        widgets = {"next_review_at": forms.DateInput(attrs={"type": "date"}), "notes": forms.Textarea(attrs={"rows": 4})}
        labels = {
            "is_active": "Política activa",
            "frequency": "Frecuencia soportada",
            "retention_days": "Retención local (días)",
            "include_database": "Incluir base de datos",
            "include_media": "Incluir multimedia",
            "include_private": "Incluir archivos privados",
            "external_copy_required": "Exigir copia externa operativa",
            "destination_hint": "Destino externo previsto (informativo)",
            "next_review_at": "Próxima revisión de la política",
            "notes": "Notas operativas",
        }
        help_texts = {
            "frequency": "No activa Celery por sí sola. La automatización depende del entorno y admite diario, semanal o mensual.",
            "retention_days": "Entre 7 y 3650 días. La eliminación automática de copias vencidas no forma parte de este formulario.",
            "destination_hint": "Describe el proveedor o custodia; no incluyas rutas sensibles, credenciales ni secretos.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["retention_days"].widget.attrs.update({"min": 7, "max": 3650})
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean(self):
        cleaned = super().clean()
        retention_days = cleaned.get("retention_days")
        if retention_days is not None and not 7 <= retention_days <= 3650:
            self.add_error("retention_days", "La retención debe estar entre 7 y 3650 días.")
        components = (
            cleaned.get("include_database"),
            cleaned.get("include_media"),
            cleaned.get("include_private"),
        )
        if not any(components):
            raise forms.ValidationError("Selecciona al menos un componente para respaldar.")
        if (
            cleaned.get("is_active")
            and cleaned.get("frequency") != BackupPolicy.Frequency.MANUAL
            and not cleaned.get("include_database")
        ):
            self.add_error(
                "include_database",
                "Una política automática principal debe incluir la base de datos.",
            )
        if cleaned.get("external_copy_required") and not (cleaned.get("destination_hint") or "").strip():
            self.add_error(
                "destination_hint",
                "Indica la custodia externa prevista sin incluir credenciales.",
            )
        return cleaned


class RestoreDrillForm(forms.ModelForm):
    class Meta:
        model = RestoreDrill
        fields = ["backup", "environment", "planned_at"]
        widgets = {"planned_at": forms.DateTimeInput(attrs={"type": "datetime-local"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["backup"].queryset = BackupRecord.objects.filter(status__in=[BackupRecord.Status.COMPLETED, BackupRecord.Status.VERIFIED]).order_by("-created_at")
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class RestoreDrillResultForm(forms.ModelForm):
    class Meta:
        model = RestoreDrill
        fields = ["status", "result_summary"]
        widgets = {"result_summary": forms.Textarea(attrs={"rows": 5})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status"].choices = [
            (RestoreDrill.Status.PASSED, "Aprobado"),
            (RestoreDrill.Status.FAILED, "Fallido"),
            (RestoreDrill.Status.CANCELLED, "Cancelado"),
        ]
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
