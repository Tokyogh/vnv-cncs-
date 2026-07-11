from django import forms

from apps.accounts.models import User
from apps.branches.models import Branch
from apps.leads.models import Lead


class CommercialAnalyticsFilterForm(forms.Form):
    start_date = forms.DateField(required=False, label="Desde", widget=forms.DateInput(attrs={"type": "date"}))
    end_date = forms.DateField(required=False, label="Hasta", widget=forms.DateInput(attrs={"type": "date"}))
    branch = forms.ModelChoiceField(required=False, label="Sucursal", queryset=Branch.objects.filter(is_active=True).order_by("name"))
    advisor = forms.ModelChoiceField(required=False, label="Asesor", queryset=User.objects.filter(is_active=True).order_by("first_name", "last_name", "username"))
    source = forms.ChoiceField(required=False, label="Origen", choices=[("", "Todos los orígenes")] + list(Lead.Source.choices))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["branch"].empty_label = "Todas las sucursales"
        self.fields["advisor"].empty_label = "Todos los asesores"
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("start_date") and cleaned.get("end_date") and cleaned["start_date"] > cleaned["end_date"]:
            self.add_error("end_date", "La fecha final debe ser posterior a la inicial.")
        return cleaned
