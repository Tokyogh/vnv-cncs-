"""ES: Este módulo define formularios y validación de entrada en backend para el dominio de ayuda.

EN: This module defines forms and server-side input validation for the help center domain.

Contexto existente / Existing context:
Server-side forms and input validation for the help center domain.
"""

from django import forms


class HelpSearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        max_length=120,
        label="Buscar",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Busca por módulo, tarea o palabra clave",
                "autocomplete": "off",
            }
        ),
    )
