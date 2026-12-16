"""ES: Este módulo define formularios y validación de entrada en backend para el dominio de ventas.

EN: This module defines forms and server-side input validation for the sales domain.

Contexto existente / Existing context:
Server-side forms and input validation for the sales domain.
"""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP

from django import forms
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Q
from django.utils import timezone

from apps.accounts.scopes import (
    accessible_branch_ids,
    accessible_branches_queryset,
    accessible_commercial_users_queryset,
    has_commercial_assignment,
)
from apps.branches.models import Branch
from apps.customers.models import Customer
from apps.customers.identification import find_exact_duplicate, normalize_for_storage, validate_identification_value
from apps.inventory.models import InventoryItem
from apps.sales.models import SaleLine, SalePayment, SaleRecord
from apps.vehicles.models import Vehicle
from apps.common.form_widgets import FlexibleDecimalField, configure_accessible_filter_fields, make_searchable_select


def _money(value) -> Decimal:
    if isinstance(value, str):
        value = FlexibleDecimalField(max_digits=12, decimal_places=2).clean(value)
    return Decimal(value or 0).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# ES: Formato HTML5 exigido por <input type="datetime-local">. Fijarlo en el
# widget impide que la localización es-ec escriba "dd/mm/aaaa hh:mm:ss" en el
# atributo value, valor que Chromium descarta dejando el campo vacío. El
# step=1 de estos widgets admite segundos sin marcar stepMismatch al editar.
# EN: HTML5 format required by <input type="datetime-local">. Pinning it on the
# widget prevents the es-ec localization from writing "dd/mm/yyyy hh:mm:ss"
# into the value attribute, which Chromium discards leaving the field empty.
# The widgets' step=1 accepts seconds without flagging stepMismatch on edit.
HTML5_DATETIME_LOCAL_FORMAT = "%Y-%m-%dT%H:%M:%S"


class SaleVehicleSelect(forms.Select):
    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        vehicle = getattr(value, "instance", None)
        if vehicle is not None:
            option["attrs"]["data-branch-id"] = str(vehicle.branch_id or "")
            option["attrs"]["data-price"] = str(vehicle.price or Decimal("0.00"))
        return option


class SaleSearchForm(forms.Form):
    q = forms.CharField(required=False, label="Buscar", widget=forms.TextInput(attrs={"placeholder": "Número, cliente, cédula/RUC, VIN, placa, vehículo..."}))
    status = forms.ChoiceField(required=False, label="Estado")
    kind = forms.ChoiceField(required=False, label="Tipo")
    branch = forms.ModelChoiceField(required=False, label="Sucursal", queryset=Branch.objects.none())
    sort = forms.ChoiceField(required=False, label="Orden", choices=[
        ("", "Más recientes"), ("oldest", "Más antiguos"),
        ("total_desc", "Total: mayor a menor"), ("total_asc", "Total: menor a mayor"),
    ])

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        self.fields["status"].choices = [("", "Todos los estados")] + list(SaleRecord.Status.choices)
        self.fields["kind"].choices = [("", "Todos los tipos")] + list(SaleRecord.Kind.choices)
        self.fields["branch"].queryset = accessible_branches_queryset(
            user, permission_codes=("sales.quote", "sales.reserve", "sales.sell")
        )
        self.fields["branch"].empty_label = "Todas las sucursales"
        configure_accessible_filter_fields(self.fields)


class SaleRecordForm(forms.ModelForm):
    """ES: Agrupa el componente “sale record form” del dominio de ventas y sus reglas relacionadas.

    EN: Groups the “sale record form” component and its related rules in the sales domain.
    """

    vehicle_discount = FlexibleDecimalField(
        label="Descuento del vehículo",
        required=False,
        min_value=Decimal("0.00"),
        max_digits=12,
        decimal_places=2,
        localize=False,
    )
    tax_rate = FlexibleDecimalField(
        label="IVA (%)",
        required=False,
        min_value=Decimal("0.00"),
        max_value=Decimal("100.00"),
        max_digits=5,
        decimal_places=2,
        localize=False,
        quantize_to_scale=False,
    )
    quick_customer_type = forms.ChoiceField(
        required=False,
        choices=Customer.CustomerType.choices,
        label="Tipo de cliente",
        initial=Customer.CustomerType.NATURAL,
    )
    quick_identification_type = forms.ChoiceField(
        required=False,
        choices=[("", "Seleccionar…")] + list(Customer.IdentificationType.choices),
        label="Tipo de identificación",
    )
    quick_identification_number = forms.CharField(
        required=False,
        max_length=30,
        label="Cédula / RUC / identificación",
    )
    quick_first_name = forms.CharField(required=False, max_length=100, label="Nombres completos")
    quick_last_name = forms.CharField(required=False, max_length=120, label="Apellidos completos")
    quick_business_name = forms.CharField(required=False, max_length=180, label="Razón social")
    quick_email = forms.EmailField(required=False, label="Correo del cliente")
    quick_phone = forms.CharField(required=False, max_length=30, label="Teléfono del cliente")
    quick_create_profile = forms.BooleanField(
        required=False,
        label="Crear también un expediente de cliente",
        help_text="Opcional. La operación conserva estos datos aunque no se cree un perfil ni una cuenta de portal.",
    )

    class Meta:
        model = SaleRecord
        fields = [
            "kind",
            "customer",
            "branch",
            "advisor",
            "vehicle",
            "source",
            "vehicle_price",
            "vehicle_discount",
            "tax_rate",
            "valid_until",
            "reserved_until",
            "notes",
            "internal_notes",
        ]
        labels = {
            "kind": "Tipo de operación",
            "customer": "Cliente existente (opcional)",
            "branch": "Sucursal",
            "advisor": "Asesor responsable",
            "vehicle": "Vehículo asociado",
            "source": "Origen",
            "vehicle_price": "Precio del vehículo",
            "vehicle_discount": "Descuento del vehículo",
            "tax_rate": "IVA (%)",
            "valid_until": "Cotización válida hasta",
            "reserved_until": "Reserva vigente hasta",
            "notes": "Notas visibles / comerciales",
            "internal_notes": "Notas internas",
        }
        widgets = {
            "valid_until": forms.DateInput(attrs={"type": "date"}),
            "reserved_until": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
            "internal_notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        branch_queryset = accessible_branches_queryset(
            self.user,
            permission_codes=("sales.quote", "sales.reserve", "sales.sell"),
        )
        self.fields["branch"].queryset = branch_queryset
        branch_ids = accessible_branch_ids(
            self.user,
            permission_codes=("sales.quote", "sales.reserve", "sales.sell"),
        )
        customers = Customer.objects.filter(is_deleted=False)
        if branch_ids is not None:
            customers = customers.filter(Q(assigned_branch_id__in=branch_ids) | Q(assigned_branch__isnull=True))
        self.fields["customer"].queryset = customers.order_by("business_name", "first_name", "last_name")
        self.fields["advisor"].queryset = accessible_commercial_users_queryset(
            self.user,
            permission_codes=("sales.quote", "sales.reserve", "sales.sell"),
        )
        self.fields["advisor"].required = False
        self.fields["advisor"].empty_label = "Sin asesor específico"
        self.fields["vehicle"].queryset = (
            Vehicle.objects.filter(is_deleted=False, status=Vehicle.Status.AVAILABLE, branch__in=branch_queryset)
            .exclude(customer_links__is_active=True, customer_links__role_type="owner")
            .select_related("brand", "model", "model__brand", "branch")
            .order_by("brand__name", "model__name", "year")
        )
        self.fields["vehicle"].required = False
        self.fields["vehicle"].widget = SaleVehicleSelect()
        # ES: Un widget nuevo nace sin opciones; se enlaza al iterador del campo para que renderice el queryset.
        # EN: A new widget starts with no choices; bind it to the field iterator so it renders the queryset.
        self.fields["vehicle"].widget.choices = self.fields["vehicle"].choices
        self.fields["vehicle"].empty_label = "Sin vehículo asociado todavía"
        self.fields["vehicle"].label_from_instance = lambda vehicle: vehicle.selector_label
        self.fields["customer"].required = False
        self.fields["customer"].empty_label = "Cliente directo / datos manuales"
        self.fields["customer"].label_from_instance = lambda customer: (
            f"{customer.display_name} · {customer.identification_number or 'Sin identificación'}"
        )
        make_searchable_select(self.fields["customer"], "Buscar cliente por nombre, cédula/RUC o correo...")
        make_searchable_select(self.fields["branch"], "Buscar sucursal...")
        make_searchable_select(self.fields["advisor"], "Buscar asesor...")
        make_searchable_select(self.fields["vehicle"], "Buscar vehículo por código, marca, modelo, placa o VIN...")
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        self.fields["vehicle_price"].disabled = True
        self.fields["vehicle_price"].required = False
        self.fields["vehicle_price"].help_text = "Se obtiene automáticamente del precio vigente del vehículo."
        self.order_fields(
            [
                "kind",
                "customer",
                "quick_customer_type",
                "quick_identification_type",
                "quick_identification_number",
                "quick_first_name",
                "quick_last_name",
                "quick_business_name",
                "quick_email",
                "quick_phone",
                "quick_create_profile",
                "branch",
                "advisor",
                "vehicle",
                "source",
                "vehicle_price",
                "vehicle_discount",
                "tax_rate",
                "valid_until",
                "reserved_until",
                "notes",
                "internal_notes",
            ]
        )
        self.customer_data = {
            str(customer.pk): {
                "type": customer.customer_type,
                "identification_type": customer.identification_type,
                "identification": customer.identification_number or "",
                "first_name": customer.first_name,
                "last_name": customer.last_name,
                "business_name": customer.business_name,
                "email": customer.email,
                "phone": customer.phone,
            }
            for customer in self.fields["customer"].queryset
        }
        if self.instance.pk and not self.instance.customer_id:
            snapshot_name = (self.instance.customer_name_snapshot or "").strip()
            natural_names = snapshot_name.rsplit(" ", 1) if " " in snapshot_name else [snapshot_name, ""]
            self.initial.update(
                {
                    "quick_customer_type": self.instance.customer_type_snapshot or Customer.CustomerType.NATURAL,
                    "quick_identification_type": self.instance.customer_identification_type_snapshot,
                    "quick_identification_number": self.instance.customer_identification_number_snapshot,
                    "quick_business_name": self.instance.customer_name_snapshot
                    if self.instance.customer_type_snapshot == Customer.CustomerType.COMPANY
                    else "",
                    "quick_first_name": natural_names[0]
                    if self.instance.customer_type_snapshot != Customer.CustomerType.COMPANY
                    else "",
                    "quick_last_name": natural_names[1]
                    if self.instance.customer_type_snapshot != Customer.CustomerType.COMPANY and len(natural_names) > 1
                    else "",
                    "quick_email": self.instance.customer_email_snapshot,
                    "quick_phone": self.instance.customer_phone_snapshot,
                }
            )

    def clean(self):
        cleaned = super().clean()
        vehicle = cleaned.get("vehicle")
        branch = cleaned.get("branch")
        advisor = cleaned.get("advisor")
        customer = cleaned.get("customer")
        quick_identification = (cleaned.get("quick_identification_number") or "").strip()
        quick_first_name = (cleaned.get("quick_first_name") or "").strip()
        quick_last_name = (cleaned.get("quick_last_name") or "").strip()
        quick_business_name = (cleaned.get("quick_business_name") or "").strip()
        quick_customer_type = cleaned.get("quick_customer_type") or Customer.CustomerType.NATURAL
        if not customer:
            identification_type = cleaned.get("quick_identification_type") or ""
            if quick_identification:
                if not identification_type:
                    self.add_error("quick_identification_type", "Selecciona el tipo de identificación.")
                normalized = normalize_for_storage(identification_type, quick_identification)
                try:
                    validate_identification_value(identification_type, normalized)
                except DjangoValidationError as exc:
                    self.add_error("quick_identification_number", exc)
                else:
                    cleaned["quick_identification_number"] = normalized
                    existing = find_exact_duplicate(normalized)
                    if existing and not existing.is_deleted:
                        cleaned["customer"] = existing
                    elif existing:
                        self.add_error(
                            "quick_identification_number",
                            "Existe un expediente archivado con esta identificación; debe revisarse antes de vender.",
                        )
            if not cleaned.get("customer"):
                if cleaned.get("quick_create_profile") and not quick_identification:
                    self.add_error(
                        "quick_identification_number",
                        "La identificación es obligatoria solo si deseas crear un expediente reutilizable.",
                    )
                if quick_customer_type == Customer.CustomerType.COMPANY:
                    if not quick_business_name:
                        self.add_error("quick_business_name", "La razón social es obligatoria para una empresa.")
                elif not quick_first_name or not quick_last_name:
                    self.add_error("quick_first_name", "Registra nombres y apellidos completos para la persona.")
                if not cleaned.get("quick_email") and not cleaned.get("quick_phone"):
                    self.add_error("quick_phone", "Registra al menos un teléfono o correo de contacto.")
        if vehicle and branch and vehicle.branch_id and vehicle.branch_id != branch.id:
            self.add_error(
                "vehicle",
                "El vehículo pertenece a otra sucursal. Registra y autoriza primero el traslado de inventario; no se moverá automáticamente.",
            )
        if advisor and not has_commercial_assignment(advisor, branch=branch):
            self.add_error(
                "advisor",
                "Selecciona un trabajador con permisos comerciales activos para esta sucursal.",
            )
        if vehicle and vehicle.customer_links.filter(is_active=True, role_type="owner").exists():
            self.add_error("vehicle", "El vehículo tiene un titular activo y no está disponible para venta.")
        if vehicle and vehicle.status != Vehicle.Status.AVAILABLE:
            self.add_error("vehicle", "El vehículo ya no está disponible para esta operación.")
        if vehicle:
            cleaned["vehicle_price"] = _money(vehicle.price)
        else:
            cleaned["vehicle_price"] = _money(self.instance.vehicle_price) if getattr(self.instance, "pk", None) else Decimal("0.00")
        vehicle_price = cleaned.get("vehicle_price") or Decimal("0.00")
        if cleaned.get("vehicle_discount") is None:
            cleaned["vehicle_discount"] = Decimal("0.00")
        if cleaned.get("tax_rate") is None:
            cleaned["tax_rate"] = (
                self.instance.tax_rate
                if getattr(self.instance, "pk", None) and self.instance.tax_rate is not None
                else Decimal("15.00")
            )
        if cleaned["vehicle_discount"] > vehicle_price:
            self.add_error("vehicle_discount", "El descuento no puede superar el precio del vehículo.")
        kind = cleaned.get("kind")
        if kind == SaleRecord.Kind.QUOTE:
            cleaned["reserved_until"] = None
        elif kind == SaleRecord.Kind.RESERVATION:
            cleaned["valid_until"] = None
            if not cleaned.get("reserved_until"):
                self.add_error("reserved_until", "Indica hasta cuándo estará vigente la reserva.")
            elif cleaned["reserved_until"] <= timezone.now():
                self.add_error("reserved_until", "La fecha de reserva debe ser futura.")
        else:
            cleaned["valid_until"] = None
            cleaned["reserved_until"] = None
        if not cleaned.get("customer"):
            # ES: El modelo exige el nombre comercial del cliente directo; se fija antes de su validación para que no
            #     falle en un campo que el formulario no tiene. El servicio completa el resto de datos al guardar.
            # EN: The model requires the direct customer's name; set it before model validation so it does not fail on
            #     a field the form lacks. The service fills in the remaining data on save.
            self.instance.customer_name_snapshot = (
                quick_business_name
                if quick_customer_type == Customer.CustomerType.COMPANY
                else f"{quick_first_name} {quick_last_name}".strip()
            )
        return cleaned

    SNAPSHOT_ERROR_FIELDS = {
        "customer_name_snapshot": "quick_first_name",
        "customer_email_snapshot": "quick_email",
        "customer_phone_snapshot": "quick_phone",
        "customer_identification_number_snapshot": "quick_identification_number",
        "customer_identification_type_snapshot": "quick_identification_type",
    }

    def _update_errors(self, errors):
        # ES: Errores del modelo en campos ausentes del formulario se muestran (datos manuales o generales) en vez de un 500.
        # EN: Model errors on fields missing from the form are shown (manual data or general) instead of a 500.
        if hasattr(errors, "error_dict"):
            remapped = {}
            for field, messages in errors.error_dict.items():
                target = field if field in self.fields or field == forms.forms.NON_FIELD_ERRORS else self.SNAPSHOT_ERROR_FIELDS.get(field)
                if target is None or target not in self.fields:
                    target = forms.forms.NON_FIELD_ERRORS
                remapped.setdefault(target, []).extend(messages)
            errors = DjangoValidationError(remapped)
        super()._update_errors(errors)


class SaleLineForm(forms.ModelForm):
    unit_price = FlexibleDecimalField(
        label="Precio unitario",
        min_value=Decimal("0.00"),
        max_digits=12,
        decimal_places=2,
        localize=False,
    )
    discount_amount = FlexibleDecimalField(
        label="Descuento",
        required=False,
        min_value=Decimal("0.00"),
        max_digits=12,
        decimal_places=2,
        localize=False,
    )

    class Meta:
        model = SaleLine
        fields = ["item", "description", "quantity", "unit_price", "discount_amount", "notes"]
        labels = {"item": "Artículo / servicio", "description": "Descripción", "quantity": "Cantidad", "unit_price": "Precio unitario", "discount_amount": "Descuento", "notes": "Notas"}
        widgets = {"notes": forms.TextInput(attrs={"placeholder": "Opcional"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["item"].queryset = InventoryItem.objects.filter(is_deleted=False, status=InventoryItem.Status.ACTIVE).order_by("sku", "name")
        self.fields["item"].required = False
        self.fields["item"].empty_label = "Sin artículo del inventario"
        make_searchable_select(self.fields["item"], "Buscar artículo por SKU o nombre...")
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean(self):
        cleaned = super().clean()
        item = cleaned.get("item")
        description = (cleaned.get("description") or "").strip()
        if item and not description:
            cleaned["description"] = item.name
        if item and not cleaned.get("unit_price"):
            cleaned["unit_price"] = item.price
        if item and item.track_stock and cleaned.get("quantity") is not None:
            quantity = cleaned["quantity"]
            if quantity != quantity.to_integral_value():
                self.add_error("quantity", "Los artículos con stock físico solo admiten cantidades enteras.")
        if cleaned.get("discount_amount") is None:
            cleaned["discount_amount"] = Decimal("0.00")
        if not item and not description:
            self.add_error("description", "La línea requiere una descripción si no eliges un artículo.")
        return cleaned


class SalePaymentForm(forms.ModelForm):
    amount = FlexibleDecimalField(
        label="Monto",
        min_value=Decimal("0.01"),
        max_digits=12,
        decimal_places=2,
        localize=False,
    )

    class Meta:
        model = SalePayment
        fields = ["method", "status", "amount", "reference", "paid_at", "notes"]
        labels = {"method": "Método", "status": "Estado", "amount": "Monto", "reference": "Referencia", "paid_at": "Fecha de pago", "notes": "Notas"}
        widgets = {
            "paid_at": forms.DateTimeInput(
                format=HTML5_DATETIME_LOCAL_FORMAT,
                attrs={"type": "datetime-local", "step": "1"},
            ),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status"].choices = [
            choice for choice in SalePayment.Status.choices if choice[0] != SalePayment.Status.VOID
        ]
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class SaleActionForm(forms.Form):
    note = forms.CharField(label="Nota interna", required=False, widget=forms.Textarea(attrs={"rows": 3, "placeholder": "Motivo, observación o condición comercial..."}))
    reserved_until = forms.DateTimeField(
        label="Reservar hasta",
        required=False,
        widget=forms.DateTimeInput(
            format=HTML5_DATETIME_LOCAL_FORMAT,
            attrs={"type": "datetime-local", "step": "1"},
        ),
    )

    def __init__(self, *args, **kwargs):
        require_reservation_date = kwargs.pop("require_reservation_date", False)
        super().__init__(*args, **kwargs)
        self.require_reservation_date = require_reservation_date
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean_reserved_until(self):
        value = self.cleaned_data.get("reserved_until")
        if self.require_reservation_date and not value:
            raise forms.ValidationError("Define hasta cuándo se mantiene la reserva.")
        if value and value <= timezone.now():
            raise forms.ValidationError("La reserva debe vencer en una fecha futura.")
        return value
