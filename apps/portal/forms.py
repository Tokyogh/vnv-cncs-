from django import forms

from apps.customers.models import Customer


class PortalCustomerProfileForm(forms.Form):
    phone = forms.CharField(label="Teléfono", max_length=30, required=False, widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "tel"}))
    whatsapp = forms.CharField(label="WhatsApp", max_length=30, required=False, widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "tel"}))
    address = forms.CharField(label="Dirección", max_length=220, required=False, widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "street-address"}))
    city = forms.CharField(label="Ciudad", max_length=90, required=False, widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "address-level2"}))
    province = forms.CharField(label="Provincia", max_length=90, required=False, widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "address-level1"}))
    preferred_contact_method = forms.ChoiceField(label="Canal de contacto preferido", choices=Customer.ContactMethod.choices, widget=forms.Select(attrs={"class": "form-control"}))
