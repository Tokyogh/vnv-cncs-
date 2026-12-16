"""ES: Formularios y validación backend para citas comerciales.

EN: Server-side forms and validation for commercial appointments.
"""

from __future__ import annotations

from datetime import timedelta

from django import forms
from django.utils import timezone
from django.utils.html import format_html

from apps.accounts.scopes import accessible_branches_queryset, accessible_users_queryset, scope_queryset_to_user_branches
from apps.appointments.business_hours import branch_hours_text, find_business_window, hours_message
from apps.appointments.models import (
    AppointmentAvailability,
    AppointmentContact,
    AppointmentRequest,
    AppointmentType,
)
from apps.appointments.selectors import (
    ATTENTION_STATUS,
    public_appointment_branches_queryset,
    public_appointment_types_queryset,
)
from apps.common.ecuador_locations import configure_ecuador_location_fields, validate_ecuador_location
from apps.common.form_widgets import make_searchable_select
from apps.common.validators import validate_human_name
from apps.branches.models import Branch
from apps.customers.models import Customer
from apps.vehicles.models import Vehicle


def _future_start(value):
    if value and value <= timezone.now() + timedelta(minutes=5):
        raise forms.ValidationError("Selecciona un horario futuro.")
    return value


class BranchLocationSelect(forms.Select):
    """Expose location metadata without restricting the authorized queryset."""

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        branch = getattr(value, "instance", None)
        if branch is not None:
            option["attrs"]["data-province"] = branch.province or ""
            option["attrs"]["data-city"] = branch.city or ""
            option["attrs"]["data-hours"] = branch_hours_text(branch)
        return option


class VehicleBranchSelect(forms.Select):
    """ES: Marca cada vehículo con su sede para filtrarlo en el navegador; el servidor sigue validando.

    EN: Tags each vehicle with its branch for browser filtering; the server still validates.
    """

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        vehicle = getattr(value, "instance", None)
        if vehicle is not None:
            option["attrs"]["data-branch"] = vehicle.branch_id or ""
        return option


class CustomerAppointmentRequestForm(forms.Form):
    """ES: Captura una preferencia; nunca la presenta como cita confirmada.

    EN: Captures a preference and never presents it as a confirmed appointment.
    """

    appointment_type = forms.ModelChoiceField(label="Tipo de cita", queryset=AppointmentType.objects.none())
    province = forms.CharField(
        label="Provincia de residencia",
        max_length=90,
        validators=[validate_human_name],
        widget=forms.TextInput(attrs={"autocomplete": "address-level1"}),
    )
    city = forms.CharField(
        label="Ciudad de residencia",
        max_length=90,
        validators=[validate_human_name],
        widget=forms.TextInput(attrs={"autocomplete": "address-level2"}),
    )
    branch = forms.ModelChoiceField(
        label="Sucursal",
        queryset=Branch.objects.none(),
        required=True,
        empty_label="Selecciona una sucursal",
        help_text="Elige la sede donde deseas recibir el servicio; puedes cambiar la sugerida.",
        widget=BranchLocationSelect(),
    )
    vehicle = forms.ModelChoiceField(
        label="Vehículo de interés",
        queryset=Vehicle.objects.none(),
        required=False,
        widget=VehicleBranchSelect(attrs={"data-branch-filtered-vehicle": "true"}),
    )
    preferred_start = forms.DateTimeField(
        label="Fecha y hora preferida",
        validators=[_future_start],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local", "autocomplete": "off", "step": "60"}),
    )
    customer_notes = forms.CharField(
        label="¿Qué necesitas?",
        max_length=2000,
        required=False,
        widget=forms.Textarea(attrs={"rows": 4}),
    )

    def __init__(self, *args, initial_context=None, **kwargs):
        super().__init__(*args, **kwargs)
        configure_ecuador_location_fields(self)
        self.fields["appointment_type"].queryset = public_appointment_types_queryset()
        self.fields["branch"].queryset = public_appointment_branches_queryset()
        self.fields["vehicle"].queryset = (
            Vehicle.objects.filter(
                is_deleted=False,
                status=Vehicle.Status.AVAILABLE,
                published_at__isnull=False,
                branch__is_active=True,
                branch__is_public=True,
            )
            .select_related("brand", "model", "branch")
            .order_by("brand__name", "model__name", "year")
        )
        context = initial_context or {}
        for field in ("appointment_type", "province", "city", "branch", "vehicle"):
            value = context.get(field)
            if value:
                self.fields[field].initial = value
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        make_searchable_select(self.fields["appointment_type"], "Buscar servicio...")
        make_searchable_select(self.fields["branch"], "Buscar sucursal...")
        make_searchable_select(self.fields["vehicle"], "Buscar vehículo por código, marca, modelo, placa o VIN...")
        self.fields["vehicle"].label_from_instance = lambda vehicle: (
            vehicle.selector_label if vehicle.branch_id else str(vehicle)
        )
        self._set_hours_help(self.fields["branch"].initial)

    def _set_hours_help(self, branch):
        """ES: Muestra el horario de la sede bajo la fecha; el JS lo actualiza al cambiar la sede.

        EN: Shows branch hours under the date field; JS refreshes it when the branch changes.
        """

        if self.is_bound:
            try:
                branch = self.fields["branch"].queryset.filter(pk=self.data.get(self.add_prefix("branch")) or None).first()
            except (TypeError, ValueError):
                branch = None
        elif branch is not None and not isinstance(branch, Branch):
            branch = self.fields["branch"].queryset.filter(pk=branch).first()
        self.fields["preferred_start"].help_text = format_html(
            'Horario de atención: <span data-branch-hours>{}</span>. Fuera de ese horario no se reciben solicitudes.',
            branch_hours_text(branch),
        )

    def clean(self):
        """ES: Valida coherencia entre tipo, sede, vehículo y ventana seleccionada.

        EN: Validates consistency across type, branch, vehicle, and selected window.
        """

        cleaned = super().clean()
        validate_ecuador_location(self, cleaned)
        appointment_type = cleaned.get("appointment_type")
        branch = cleaned.get("branch")
        vehicle = cleaned.get("vehicle")
        start = cleaned.get("preferred_start")
        if appointment_type and appointment_type.requires_vehicle and not vehicle:
            self.add_error("vehicle", "Este tipo de cita requiere seleccionar un vehículo.")
        if vehicle and branch and vehicle.branch_id != branch.pk:
            self.add_error("vehicle", "El vehículo pertenece a otra sucursal.")
        if appointment_type and branch and start:
            # ES: Ventanas publicadas o, sin ellas, lunes a viernes 7:00–18:00 (incluida la duración de la cita).
            # EN: Published windows or, without them, Monday to Friday 7:00–18:00 (appointment duration included).
            end = start + timedelta(minutes=appointment_type.duration_minutes)
            if find_business_window(branch=branch, appointment_type=appointment_type, starts_at=start, ends_at=end) is None:
                self.add_error(
                    "preferred_start",
                    f"Selecciona un horario dentro de la atención de la sede. {hours_message(branch, appointment_type)}",
                )
        return cleaned


class StaffAppointmentCreateForm(CustomerAppointmentRequestForm):
    customer = forms.ModelChoiceField(label="Cliente", queryset=Customer.objects.none())
    assigned_staff = forms.ModelChoiceField(label="Responsable", queryset=Customer.objects.none(), required=False)
    source = forms.ChoiceField(label="Origen", choices=AppointmentRequest.Source.choices)

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        permissions = ("appointments.manage",)
        branches = accessible_branches_queryset(user, permission_codes=permissions)
        self.fields["branch"].queryset = branches
        self.fields["branch"].required = True
        self.fields["branch"].label = "Sucursal"
        self.fields["branch"].empty_label = None
        if not self.is_bound and not self.initial.get("branch") and branches.count() == 1:
            self.initial["branch"] = branches.first()
        self.fields["province"].required = False
        self.fields["city"].required = False
        self.fields["customer"].queryset = scope_queryset_to_user_branches(
            Customer.objects.filter(is_deleted=False),
            user=user,
            permission_codes=permissions,
            branch_lookup="assigned_branch",
        ).order_by("first_name", "last_name", "business_name")
        self.fields["vehicle"].queryset = scope_queryset_to_user_branches(
            Vehicle.objects.filter(is_deleted=False).exclude(status__in=[Vehicle.Status.SOLD, Vehicle.Status.ARCHIVED]),
            user=user,
            permission_codes=permissions,
        ).select_related("brand", "model", "branch")
        self.fields["vehicle"].label_from_instance = lambda vehicle: vehicle.selector_label
        self.fields["assigned_staff"].queryset = accessible_users_queryset(user, permission_codes=permissions)
        self.order_fields(
            [
                "customer",
                "appointment_type",
                "province",
                "city",
                "branch",
                "vehicle",
                "assigned_staff",
                "preferred_start",
                "source",
                "customer_notes",
            ]
        )
        self._set_hours_help(self.initial.get("branch") or self.fields["branch"].initial)

    # ES: Sin bloqueo por sucursal del cliente: es un dato administrativo y la cita puede ser en cualquier sede accesible.
    # EN: No customer-branch block: it is administrative and the appointment may be at any accessible branch.


class AppointmentBranchAssignmentForm(forms.Form):
    """ES: Permite acordar una sede sin alterar la residencia declarada.

    EN: Lets authorized staff agree on a venue without changing residence data.
    """

    branch = forms.ModelChoiceField(label="Sucursal acordada", queryset=Branch.objects.none())
    note = forms.CharField(
        label="Observación",
        max_length=500,
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["branch"].queryset = accessible_branches_queryset(
            user,
            permission_codes=("appointments.manage",),
        )
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class AppointmentSearchForm(forms.Form):
    q = forms.CharField(label="Buscar", required=False, max_length=100)
    status = forms.ChoiceField(
        label="Estado",
        required=False,
        choices=[
            ("", "Todos los estados"),
            (ATTENTION_STATUS, "Requieren atención"),
            *AppointmentRequest.Status.choices,
        ],
    )
    branch = forms.ModelChoiceField(label="Sucursal", required=False, queryset=Branch.objects.none())

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["branch"].queryset = accessible_branches_queryset(
            user,
            permission_codes=("appointments.view", "appointments.manage", "appointments.approve"),
        )
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class AppointmentStatusForm(forms.Form):
    status = forms.ChoiceField(label="Nuevo estado", choices=())
    note = forms.CharField(label="Motivo u observación", max_length=500, required=False)

    def __init__(self, *args, current_status=None, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.appointments.services import STAFF_TRANSITIONS

        labels = dict(AppointmentRequest.Status.choices)
        independent_actions = {
            AppointmentRequest.Status.CONFIRMED,
            AppointmentRequest.Status.RESCHEDULE_PROPOSED,
        }
        allowed = STAFF_TRANSITIONS.get(current_status, set()) - independent_actions
        self.fields["status"].choices = [
            (value, labels[value]) for value in AppointmentRequest.Status.values if value in allowed
        ]
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class AppointmentContactForm(forms.Form):
    channel = forms.ChoiceField(label="Canal", choices=AppointmentContact.Channel.choices)
    outcome = forms.ChoiceField(label="Resultado", choices=AppointmentContact.Outcome.choices)
    note = forms.CharField(label="Observación", max_length=500, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class AppointmentRescheduleForm(forms.Form):
    starts_at = forms.DateTimeField(
        label="Nuevo horario propuesto",
        validators=[_future_start],
        help_text="Debe caer dentro del horario de la sede (por defecto, lunes a viernes de 7:00 a 18:00).",
        widget=forms.DateTimeInput(attrs={"type": "datetime-local", "step": "60"}),
    )
    note = forms.CharField(label="Mensaje para el cliente", max_length=500, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class AppointmentReasonForm(forms.Form):
    reason = forms.CharField(label="Motivo", max_length=300, widget=forms.Textarea(attrs={"rows": 3}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class AppointmentTypeForm(forms.ModelForm):
    class Meta:
        model = AppointmentType
        fields = ["code", "name", "description", "duration_minutes", "default_capacity", "requires_vehicle", "is_active"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class AppointmentAvailabilityForm(forms.ModelForm):
    class Meta:
        model = AppointmentAvailability
        fields = ["branch", "appointment_type", "weekday", "starts_at", "ends_at", "slot_minutes", "capacity", "is_active"]
        widgets = {
            "starts_at": forms.TimeInput(attrs={"type": "time"}),
            "ends_at": forms.TimeInput(attrs={"type": "time"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["branch"].queryset = accessible_branches_queryset(
            user,
            permission_codes=("appointments.configure",),
        )
        self.fields["appointment_type"].queryset = AppointmentType.objects.order_by("name")
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
