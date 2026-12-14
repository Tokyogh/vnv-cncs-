"""ES: Este módulo implementa el componente form widgets para el dominio de infraestructura compartida.

EN: This module implements the form widgets component for the common domain.

Contexto existente / Existing context:
Form widgets support for the common domain.
"""

from __future__ import annotations

from django import forms

# ES: Formato HTML5 exigido por <input type="date">. Fijarlo en el widget
# impide que la localización es-ec escriba "dd/mm/aaaa" en el atributo value,
# valor que Chromium descarta dejando el campo vacío. Los input_formats
# aceptan primero ISO-8601 y conservan los formatos es-ec ya admitidos.
# EN: HTML5 format required by <input type="date">. Pinning it on the widget
# prevents the es-ec localization from writing "dd/mm/yyyy" into the value
# attribute, which Chromium discards leaving the field empty. The input_formats
# accept ISO-8601 first and keep the already supported es-ec formats.
HTML5_DATE_FORMAT = "%Y-%m-%d"
HTML5_DATE_INPUT_FORMATS = (HTML5_DATE_FORMAT, "%d/%m/%Y", "%d/%m/%y")


def make_html5_date_field(**kwargs):
    """ES: Devuelve un DateField con widget nativo <input type="date"> en ISO.

    EN: Return a DateField bound to a native <input type="date"> widget in ISO.
    """

    kwargs.setdefault("localize", False)
    kwargs.setdefault("input_formats", list(HTML5_DATE_INPUT_FORMATS))
    kwargs.setdefault(
        "widget",
        forms.DateInput(format=HTML5_DATE_FORMAT, attrs={"type": "date"}),
    )
    return forms.DateField(**kwargs)


def make_searchable_select(field, placeholder="Buscar en la lista..."):
    """Progressive enhancement for large selects.

    The form remains a normal Django select if JavaScript is disabled. With JS,
    Vinova adds a search box above the select to avoid scrolling through very
    large lists.
    """

    field.widget.attrs.setdefault("class", "form-control")
    field.widget.attrs["data-searchable-select"] = "true"
    field.widget.attrs["data-search-placeholder"] = placeholder
    return field


def configure_accessible_filter_fields(fields):
    """Apply consistent styling and accessible names to compact filter forms.

    Internal list templates render filter widgets directly to keep toolbars
    compact. Because the Django ``label`` element is not rendered there, every
    control must carry its own accessible name.
    """

    for name, field in fields.items():
        field.widget.attrs.setdefault("class", "form-control")
        field.widget.attrs.setdefault(
            "aria-label",
            field.label or name.replace("_", " ").title(),
        )
    return fields
