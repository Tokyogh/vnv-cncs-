"""ES: Este módulo implementa el componente form widgets para el dominio de infraestructura compartida.

EN: This module implements the form widgets component for the common domain.

Contexto existente / Existing context:
Form widgets support for the common domain.
"""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
import re

from django import forms
from django.core.exceptions import ValidationError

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


class FlexibleDecimalField(forms.DecimalField):
    """ES: Campo decimal que prioriza formato Ecuador (1.234,56) y rechaza separadores ambiguos o inválidos.

    EN: Decimal field prioritizing Ecuador format (1.234,56) and rejecting ambiguous or invalid separators.
    """

    _PLAIN_INT_RE = re.compile(r"^[+-]?\d+$")
    _AMBIGUOUS_SINGLE_GROUP_RE = re.compile(r"^[+-]?\d{1,3}[.,]\d{3}$")
    _DOT_THOUSAND_GROUP_RE = re.compile(r"^[+-]?\d{1,3}(?:\.\d{3}){2,}$")
    _COMMA_THOUSAND_GROUP_RE = re.compile(r"^[+-]?\d{1,3}(?:,\d{3}){2,}$")
    _SPACE_THOUSAND_GROUP_RE = re.compile(r"^[+-]?\d{1,3}(?:\s\d{3})+$")
    _DOT_THOUSAND_COMMA_DEC_RE = re.compile(r"^[+-]?\d{1,3}(?:\.\d{3})+,\d+$")
    _COMMA_THOUSAND_DOT_DEC_RE = re.compile(r"^[+-]?\d{1,3}(?:,\d{3})+\.\d+$")
    _SPACE_THOUSAND_DEC_RE = re.compile(r"^[+-]?\d{1,3}(?:\s\d{3})+[.,]\d+$")
    _SIMPLE_DECIMAL_RE = re.compile(r"^[+-]?(?:\d+[.,]\d+|[.,]\d+)$")

    AMBIGUOUS_ERROR = (
        "Formato numérico ambiguo. Usa formato Ecuador (ej. 1.234,56) "
        "o decimal simple sin separador de miles (ej. 1234,56 o 1234.56)."
    )
    INVALID_FORMAT_ERROR = (
        "Ingresa un número válido en formato Ecuador (ej. 1.234,56) "
        "o decimal simple (ej. 1234,56 o 1234.56)."
    )

    def __init__(self, *args, quantize_to_scale: bool = True, **kwargs):
        self.quantize_to_scale = quantize_to_scale
        kwargs.setdefault("localize", False)
        kwargs.setdefault("widget", forms.TextInput(attrs={"inputmode": "decimal"}))
        super().__init__(*args, **kwargs)

    @classmethod
    def normalize_raw(cls, raw: str) -> str:
        text = raw.replace("\u00a0", " ").replace("\u202f", " ").strip()
        if not text:
            return ""
        if cls._PLAIN_INT_RE.fullmatch(text):
            return text
        if cls._AMBIGUOUS_SINGLE_GROUP_RE.fullmatch(text):
            raise ValidationError(cls.AMBIGUOUS_ERROR, code="ambiguous")
        if cls._DOT_THOUSAND_COMMA_DEC_RE.fullmatch(text):
            return text.replace(".", "").replace(",", ".")
        if cls._COMMA_THOUSAND_DOT_DEC_RE.fullmatch(text):
            return text.replace(",", "")
        if cls._SPACE_THOUSAND_DEC_RE.fullmatch(text):
            return re.sub(r"\s+", "", text).replace(",", ".")
        if (
            cls._DOT_THOUSAND_GROUP_RE.fullmatch(text)
            or cls._COMMA_THOUSAND_GROUP_RE.fullmatch(text)
            or cls._SPACE_THOUSAND_GROUP_RE.fullmatch(text)
        ):
            return re.sub(r"[.,\s]", "", text)
        if cls._SIMPLE_DECIMAL_RE.fullmatch(text):
            return text.replace(",", ".")
        raise ValidationError(cls.INVALID_FORMAT_ERROR, code="invalid")

    def to_python(self, value):
        if isinstance(value, str):
            value = self.normalize_raw(value)
        result = super().to_python(value)
        if result is not None and self.quantize_to_scale and self.decimal_places is not None:
            quantum = Decimal("1").scaleb(-self.decimal_places)
            result = result.quantize(quantum, rounding=ROUND_HALF_UP)
        return result
