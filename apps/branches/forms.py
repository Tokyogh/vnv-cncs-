from django import forms
from apps.branches.models import Branch


class BranchSearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        label="Buscar",
        widget=forms.SearchInput(attrs={"class": "form-control", "placeholder": "Buscar por nombre, código, ciudad o empresa"}),
    )
    branch_type = forms.ChoiceField(
        required=False,
        label="Tipo",
        choices=[("", "Todos los tipos")] + list(Branch.BranchType.choices),
        widget=forms.Select(attrs={"class": "form-control"}),
    )


class BranchForm(forms.ModelForm):
    class Meta:
        model = Branch
        fields = ["company", "name", "code", "branch_type", "city", "address", "phone", "email", "is_public", "is_active"]
        labels = {
            "company": "Empresa",
            "name": "Nombre",
            "code": "Código interno",
            "branch_type": "Tipo de sede",
            "city": "Ciudad",
            "address": "Dirección",
            "phone": "Teléfono",
            "email": "Correo",
            "is_public": "Visible públicamente",
            "is_active": "Sucursal activa",
        }
        help_texts = {
            "code": "Usa un código corto y estable, por ejemplo QUITO-NORTE o GYE-CENTRO.",
            "is_public": "Solo las sedes públicas deberían mostrarse en páginas comerciales o catálogos externos.",
        }
        widgets = {
            "company": forms.Select(attrs={"class": "form-control"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "code": forms.TextInput(attrs={"class": "form-control"}),
            "branch_type": forms.Select(attrs={"class": "form-control"}),
            "city": forms.TextInput(attrs={"class": "form-control"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
        }
