from __future__ import annotations

from django import forms
from django.utils import timezone

from apps.accounts.scopes import accessible_branches_queryset
from apps.branches.models import Branch


REPORT_PERMISSION_CODES = ("reports.view",)


class ReportFilterForm(forms.Form):
    start_date = forms.DateField(
        required=False,
        label="Desde",
        widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}),
    )
    end_date = forms.DateField(
        required=False,
        label="Hasta",
        widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}),
    )
    branch = forms.ModelChoiceField(
        required=False,
        label="Sucursal",
        queryset=Branch.objects.none(),
        widget=forms.Select(attrs={"class": "form-control"}),
    )
    q = forms.CharField(
        required=False,
        label="Buscar",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Cliente, factura, VIN, SKU, usuario..."}),
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["branch"].queryset = accessible_branches_queryset(
            user,
            permission_codes=REPORT_PERMISSION_CODES,
        )
        self.fields["branch"].empty_label = "Todas las sucursales permitidas"

    def clean(self):
        cleaned = super().clean()
        today = timezone.localdate()
        start = cleaned.get("start_date")
        end = cleaned.get("end_date")
        if not start:
            start = today.replace(day=1)
        if not end:
            end = today
        if start > end:
            raise forms.ValidationError("La fecha desde no puede ser posterior a la fecha hasta.")
        cleaned["start_date"] = start
        cleaned["end_date"] = end
        return cleaned
