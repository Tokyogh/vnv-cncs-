from __future__ import annotations

from django import forms

from apps.branches.models import Branch
from apps.documents.models import DocumentCategory, PrivateDocument, ReusableAsset


class DocumentSearchForm(forms.Form):
    q = forms.CharField(required=False, label="Buscar", widget=forms.TextInput(attrs={"placeholder": "Documento, cliente, VIN, venta, archivo..."}))
    document_type = forms.ChoiceField(required=False, label="Tipo")
    status = forms.ChoiceField(required=False, label="Estado")
    branch = forms.ModelChoiceField(queryset=Branch.objects.filter(is_active=True).order_by("name"), required=False, label="Sucursal")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["document_type"].choices = [("", "Todos los tipos")] + list(PrivateDocument.DocumentType.choices)
        self.fields["status"].choices = [("", "Todos los estados")] + list(PrivateDocument.Status.choices)


class AssetSearchForm(forms.Form):
    q = forms.CharField(required=False, label="Buscar", widget=forms.TextInput(attrs={"placeholder": "Título, archivo, hash, descripción..."}))
    asset_type = forms.ChoiceField(required=False, label="Tipo")
    visibility = forms.ChoiceField(required=False, label="Visibilidad")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["asset_type"].choices = [("", "Todos los tipos")] + list(ReusableAsset.AssetType.choices)
        self.fields["visibility"].choices = [("", "Toda visibilidad")] + list(ReusableAsset.Visibility.choices)


class ReusableAssetForm(forms.ModelForm):
    class Meta:
        model = ReusableAsset
        fields = ["title", "asset_type", "file", "visibility", "description", "alt_text", "branch", "is_active"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}


class PrivateDocumentForm(forms.ModelForm):
    class Meta:
        model = PrivateDocument
        fields = [
            "title", "document_type", "category", "file", "status", "branch", "customer", "vehicle", "sale", "expires_at", "is_confidential", "notes",
        ]
        widgets = {
            "expires_at": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }


class DocumentCategoryForm(forms.ModelForm):
    class Meta:
        model = DocumentCategory
        fields = ["name", "scope", "description", "is_active"]
