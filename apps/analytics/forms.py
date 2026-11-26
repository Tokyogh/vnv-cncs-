"""ES: Este módulo define formularios y validación de entrada en backend para el dominio de analítica.

EN: This module defines forms and server-side input validation for the analytics domain.

Contexto existente / Existing context:
Server-side forms and input validation for the analytics domain.
"""

from datetime import date, timedelta

from django import forms
from django.utils import timezone

from apps.accounts.scopes import accessible_branches_queryset, accessible_users_queryset
from apps.accounts.models import User
from apps.branches.models import Branch
from apps.invoices.models import InvoiceRecord
from apps.leads.models import Lead
from apps.sales.models import SaleRecord
from apps.vehicles.models import VehicleModel


class CommercialAnalyticsFilterForm(forms.Form):
    """ES: Valida alcance, periodos y agrupación del centro de analítica.

    EN: Validates scope, periods, and grouping for the analytics center.
    """

    PERIOD_CHOICES = (
        ("custom", "Rango personalizado"),
        ("current_month", "Mes actual (a la fecha)"),
        ("previous_month", "Mes anterior"),
        ("current_quarter", "Trimestre actual (a la fecha)"),
        ("previous_quarter", "Trimestre anterior"),
        ("current_year", "Año actual (a la fecha)"),
        ("previous_year", "Año anterior"),
    )
    GRANULARITY_CHOICES = (
        ("auto", "Granularidad automática"),
        ("day", "Diaria"),
        ("month", "Mensual"),
        ("quarter", "Trimestral"),
        ("year", "Anual"),
    )

    period = forms.ChoiceField(required=False, label="Periodo", choices=PERIOD_CHOICES)
    start_date = forms.DateField(required=False, label="Desde", widget=forms.DateInput(attrs={"type": "date"}))
    end_date = forms.DateField(required=False, label="Hasta", widget=forms.DateInput(attrs={"type": "date"}))
    granularity = forms.ChoiceField(required=False, label="Agrupación", choices=GRANULARITY_CHOICES)
    branch = forms.ModelChoiceField(required=False, label="Sucursal", queryset=Branch.objects.none())
    advisor = forms.ModelChoiceField(required=False, label="Asesor", queryset=User.objects.none())
    source = forms.ChoiceField(required=False, label="Origen", choices=[("", "Todos los orígenes")] + list(Lead.Source.choices))
    sale_status = forms.ChoiceField(
        required=False,
        label="Estado comercial",
        choices=[("", "Todos los estados")] + list(SaleRecord.Status.choices),
    )
    operation_kind = forms.ChoiceField(
        required=False,
        label="Tipo de operación",
        choices=[("", "Todos los tipos")] + list(SaleRecord.Kind.choices),
    )
    vehicle_segment = forms.ChoiceField(
        required=False,
        label="Segmento vehicular",
        choices=(("", "Todos los segmentos"),),
    )
    invoice_status = forms.ChoiceField(
        required=False,
        label="Estado del documento",
        choices=[("", "Todos los estados documentales")] + list(InvoiceRecord.Status.choices),
    )
    invoice_type = forms.ChoiceField(
        required=False,
        label="Tipo de documento",
        choices=[("", "Todos los tipos documentales")] + list(InvoiceRecord.InvoiceType.choices),
    )
    low_rotation_days = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=3650,
        label="Umbral baja rotación (días)",
        help_text="Opcional; se interpreta como antigüedad desde el alta en VINOVA.",
    )

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        permission_codes = kwargs.pop("permission_codes", ("analytics.view",))
        visibility = kwargs.pop("visibility", None)
        super().__init__(*args, **kwargs)
        self.fields["branch"].queryset = accessible_branches_queryset(
            user, permission_codes=permission_codes
        )
        self.fields["advisor"].queryset = accessible_users_queryset(
            user, permission_codes=permission_codes
        )
        segments = VehicleModel.objects.exclude(segment="").values_list("segment", flat=True).distinct().order_by("segment")
        self.fields["vehicle_segment"].choices = [("", "Todos los segmentos")] + [
            (segment, segment) for segment in segments
        ]
        self.fields["branch"].empty_label = "Todas las sucursales"
        self.fields["advisor"].empty_label = "Todos los asesores"
        if visibility is not None and not visibility.crm:
            # ES: Un filtro no debe revelar usuarios de CRM cuando su dataset
            # está denegado. EN: A filter must not reveal CRM users when its
            # dataset is denied.
            self.fields["advisor"].queryset = User.objects.none()
            self.fields["source"].choices = [("", "Todos los orígenes")]
        if not self.is_bound:
            today = timezone.localdate()
            self.fields["period"].initial = "current_month"
            self.fields["start_date"].initial = today.replace(day=1)
            self.fields["end_date"].initial = today
            self.fields["granularity"].initial = "auto"
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean(self):
        """ES: Normaliza presets o exige un rango personalizado completo.

        EN: Normalizes presets or requires a complete custom range.
        """

        cleaned = super().clean()
        start = cleaned.get("start_date")
        end = cleaned.get("end_date")
        period = cleaned.get("period") or ("custom" if start or end else "current_month")
        cleaned["period"] = period
        cleaned["granularity"] = cleaned.get("granularity") or "auto"
        if period != "custom":
            start, end = _period_range(period, timezone.localdate())
            cleaned["start_date"] = start
            cleaned["end_date"] = end
        elif not start or not end:
            if not start:
                self.add_error("start_date", "Indica la fecha inicial del rango personalizado.")
            if not end:
                self.add_error("end_date", "Indica la fecha final del rango personalizado.")
        if start and end and start > end:
            self.add_error("end_date", "La fecha final debe ser posterior a la inicial.")
        return cleaned


def _period_range(period: str, today: date) -> tuple[date, date]:
    """ES: Resuelve periodos calendario sin incluir fechas futuras.

    EN: Resolves calendar periods without including future dates.
    """

    month_start = today.replace(day=1)
    quarter_month = ((today.month - 1) // 3) * 3 + 1
    quarter_start = today.replace(month=quarter_month, day=1)
    if period == "current_month":
        return month_start, today
    if period == "previous_month":
        previous_end = month_start - timedelta(days=1)
        return previous_end.replace(day=1), previous_end
    if period == "current_quarter":
        return quarter_start, today
    if period == "previous_quarter":
        previous_end = quarter_start - timedelta(days=1)
        previous_month = ((previous_end.month - 1) // 3) * 3 + 1
        return previous_end.replace(month=previous_month, day=1), previous_end
    if period == "current_year":
        return today.replace(month=1, day=1), today
    if period == "previous_year":
        year = today.year - 1
        return date(year, 1, 1), date(year, 12, 31)
    return month_start, today
