from django import forms

from apps.customers.models import Customer
from apps.notifications.models import CustomerNotificationPreference


class PortalCustomerProfileForm(forms.Form):
    phone = forms.CharField(label="Teléfono", max_length=30, required=False, widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "tel"}))
    whatsapp = forms.CharField(label="WhatsApp", max_length=30, required=False, widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "tel"}))
    address = forms.CharField(label="Dirección", max_length=220, required=False, widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "street-address"}))
    city = forms.CharField(label="Ciudad", max_length=90, required=False, widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "address-level2"}))
    province = forms.CharField(label="Provincia", max_length=90, required=False, widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "address-level1"}))
    preferred_contact_method = forms.ChoiceField(label="Canal de contacto preferido", choices=Customer.ContactMethod.choices, widget=forms.Select(attrs={"class": "form-control"}))


class PortalVehicleSearchForm(forms.Form):
    q = forms.CharField(
        label="Buscar",
        required=False,
        max_length=100,
        widget=forms.SearchInput(
            attrs={"class": "form-control", "placeholder": "Marca, modelo, versión o placa"}
        ),
    )


class PortalVehicleRedeemForm(forms.Form):
    code = forms.CharField(
        label="Código de vinculación",
        min_length=10,
        max_length=30,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "autocomplete": "off",
                "placeholder": "VNV-XXXX-XXXX-XXXX",
            }
        ),
    )
    mileage = forms.IntegerField(
        label="Kilometraje actual",
        required=False,
        min_value=0,
        max_value=9_999_999,
        widget=forms.NumberInput(attrs={"class": "form-control", "inputmode": "numeric"}),
    )


class PortalNotificationPreferenceForm(forms.ModelForm):
    class Meta:
        model = CustomerNotificationPreference
        fields = (
            "invoice_updates",
            "document_updates",
            "service_updates",
            "general_alerts",
            "email_enabled",
        )
        labels = {
            "invoice_updates": "Facturas y comprobantes",
            "document_updates": "Documentos publicados",
            "service_updates": "Cambios en servicios",
            "general_alerts": "Alertas generales",
            "email_enabled": "Permitir correo cuando exista un proveedor configurado",
        }
