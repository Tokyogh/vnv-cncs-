"""ES: Este módulo define formularios y validación de entrada en backend para el dominio de portal cliente.

EN: This module defines forms and server-side input validation for the portal domain.

Contexto existente / Existing context:
Server-side forms and input validation for the portal domain.
"""

from django import forms

from apps.customers.models import Customer
from apps.documents.models import PrivateDocument
from apps.invoices.models import InvoiceRecord
from apps.notifications.models import CustomerNotificationPreference, NotificationMessage, NotificationRecipient
from apps.post_sales.models import ServiceOrder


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


class PortalDocumentFilterForm(forms.Form):
    q = forms.CharField(
        label="Buscar documentos",
        required=False,
        max_length=100,
        widget=forms.SearchInput(attrs={"class": "form-control", "placeholder": "Título, archivo o vehículo"}),
    )
    document_type = forms.ChoiceField(
        label="Tipo",
        required=False,
        choices=[("", "Todos los tipos"), *PrivateDocument.DocumentType.choices],
        widget=forms.Select(attrs={"class": "form-control"}),
    )


class PortalInvoiceFilterForm(forms.Form):
    q = forms.CharField(
        label="Buscar comprobantes",
        required=False,
        max_length=100,
        widget=forms.SearchInput(attrs={"class": "form-control", "placeholder": "Número de comprobante"}),
    )
    status = forms.ChoiceField(
        label="Estado",
        required=False,
        choices=[("", "Todos los estados"), *InvoiceRecord.Status.choices],
        widget=forms.Select(attrs={"class": "form-control"}),
    )


class PortalNotificationFilterForm(forms.Form):
    q = forms.CharField(
        label="Buscar notificaciones",
        required=False,
        max_length=100,
        widget=forms.SearchInput(attrs={"class": "form-control", "placeholder": "Título o contenido"}),
    )
    message_type = forms.ChoiceField(
        label="Categoría",
        required=False,
        choices=[("", "Todas las categorías"), *NotificationMessage.MessageType.choices],
        widget=forms.Select(attrs={"class": "form-control"}),
    )
    delivery_status = forms.ChoiceField(
        label="Lectura",
        required=False,
        choices=[
            ("", "Leídas y no leídas"),
            (NotificationRecipient.DeliveryStatus.UNREAD, "No leídas"),
            (NotificationRecipient.DeliveryStatus.READ, "Leídas"),
        ],
        widget=forms.Select(attrs={"class": "form-control"}),
    )


class PortalServiceFilterForm(forms.Form):
    q = forms.CharField(
        label="Buscar servicios",
        required=False,
        max_length=100,
        widget=forms.SearchInput(attrs={"class": "form-control", "placeholder": "Orden, vehículo o descripción"}),
    )
    status = forms.ChoiceField(
        label="Estado",
        required=False,
        choices=[("", "Todos los estados"), *ServiceOrder.Status.choices],
        widget=forms.Select(attrs={"class": "form-control"}),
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
