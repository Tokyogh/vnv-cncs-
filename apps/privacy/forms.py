"""Server-side forms and input validation for the privacy domain."""

from django import forms
from django.utils import timezone

from apps.accounts.scopes import accessible_users_queryset, scope_queryset_to_user_branches
from apps.customers.models import Customer
from apps.privacy.models import DataSubjectRequest, RetentionPolicy


class PublicDataSubjectRequestForm(forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.HiddenInput())
    privacy_acknowledgement = forms.BooleanField(label="Confirmo que los datos son míos y acepto ser contactado para verificar mi identidad.")

    class Meta:
        model = DataSubjectRequest
        fields = ["request_type", "requester_name", "requester_email", "requester_phone", "identification_hint", "description"]
        labels = {
            "request_type": "Tipo de solicitud", "requester_name": "Nombre completo", "requester_email": "Correo",
            "requester_phone": "Teléfono", "identification_hint": "Últimos dígitos de identificación (opcional)",
            "description": "Describe tu solicitud",
        }
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Solicitud no válida.")
        return ""

    def clean(self):
        cleaned = super().clean()
        if not (cleaned.get("requester_email") or cleaned.get("requester_phone")):
            self.add_error("requester_email", "Registra correo o teléfono para verificar la identidad.")
        return cleaned

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.status = DataSubjectRequest.Status.IDENTITY_PENDING
        instance.received_at = timezone.now()
        if commit:
            instance.save()
        return instance


class InternalDataSubjectRequestForm(forms.ModelForm):
    class Meta:
        model = DataSubjectRequest
        fields = [
            "request_type", "status", "customer", "requester_name", "requester_email", "requester_phone",
            "identification_hint", "description", "due_at", "assigned_to", "resolution", "legal_hold_reason",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 4}), "resolution": forms.Textarea(attrs={"rows": 4}), "legal_hold_reason": forms.Textarea(attrs={"rows": 3}), "due_at": forms.DateTimeInput(attrs={"type": "datetime-local"})}

    def __init__(self, *args, user=None, permission_code="privacy.manage", **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["customer"].queryset = scope_queryset_to_user_branches(
            Customer.objects.filter(is_deleted=False),
            user=user,
            permission_codes=(permission_code,),
            branch_lookup="assigned_branch",
        ).order_by("business_name", "first_name", "last_name")
        self.fields["assigned_to"].queryset = accessible_users_queryset(
            user,
            permission_codes=(permission_code,),
        )
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class RequestStatusForm(forms.Form):
    status = forms.ChoiceField(label="Nuevo estado", choices=DataSubjectRequest.Status.choices)
    resolution = forms.CharField(required=False, label="Resolución / nota", widget=forms.Textarea(attrs={"rows": 4}))
    legal_hold_reason = forms.CharField(required=False, label="Motivo de retención legal", widget=forms.Textarea(attrs={"rows": 3}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class RetentionPolicyForm(forms.ModelForm):
    class Meta:
        model = RetentionPolicy
        fields = ["code", "name", "data_category", "retention_days", "action", "is_active", "requires_legal_review", "description", "next_review_at"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4}), "next_review_at": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
