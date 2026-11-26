"""ES: Campos y normalización internacional reutilizables para teléfonos.

EN: Reusable international phone fields and normalization.
"""

from __future__ import annotations

import re
from functools import lru_cache

import phonenumbers
from django import forms
from django.core.exceptions import ValidationError
from phonenumbers import PhoneNumberFormat


DEFAULT_PHONE_REGION = "EC"
_PRIORITY_REGIONS = ("EC", "US", "CO", "PE", "ES")
_PRIORITY_NAMES = {
    "EC": "Ecuador",
    "US": "Estados Unidos",
    "CO": "Colombia",
    "PE": "Perú",
    "ES": "España",
}
_PHONE_CHARACTERS = re.compile(r"^\+?[0-9() .-]+$")


def _flag(region: str) -> str:
    return "".join(chr(127397 + ord(character)) for character in region)


@lru_cache(maxsize=1)
def phone_region_choices() -> tuple[tuple[str, str], ...]:
    """ES: Devuelve todos los territorios soportados, no una lista manual parcial.

    EN: Returns every supported territory rather than a partial manual list.
    """

    choices = []
    for region in phonenumbers.SUPPORTED_REGIONS:
        country_name = _PRIORITY_NAMES.get(region, region)
        prefix = phonenumbers.country_code_for_region(region)
        choices.append((region, f"{_flag(region)} {country_name} ({region}) +{prefix}"))
    ordered = {region: label for region, label in choices}
    priority = [(region, ordered.pop(region)) for region in _PRIORITY_REGIONS]
    return tuple(priority + sorted(ordered.items(), key=lambda item: item[1].casefold()))


def normalize_phone_e164(value: str | None, *, region: str = DEFAULT_PHONE_REGION) -> str:
    """ES: Valida con metadatos nacionales y devuelve un teléfono E.164.

    EN: Validates against national metadata and returns an E.164 phone number.
    """

    text = str(value or "").strip()
    if not text:
        return ""
    if not _PHONE_CHARACTERS.fullmatch(text):
        raise ValidationError("Usa únicamente dígitos y los signos + ( ) espacio punto o guion.")
    normalized_region = (region or DEFAULT_PHONE_REGION).upper()
    if normalized_region not in phonenumbers.SUPPORTED_REGIONS:
        raise ValidationError("Selecciona un país o región telefónica válida.")
    try:
        parsed = phonenumbers.parse(text, None if text.startswith("+") else normalized_region)
    except phonenumbers.NumberParseException as exc:
        raise ValidationError("Ingresa un número telefónico válido para el país seleccionado.") from exc
    if not phonenumbers.is_possible_number(parsed) or not phonenumbers.is_valid_number(parsed):
        raise ValidationError("Ingresa un número telefónico válido para el país seleccionado.")
    return phonenumbers.format_number(parsed, PhoneNumberFormat.E164)


def split_phone_for_input(value: str | None, *, default_region: str = DEFAULT_PHONE_REGION) -> list[str]:
    """ES: Presenta E.164 o números históricos sin reescribir datos persistidos.

    EN: Presents E.164 or legacy numbers without rewriting persisted data.
    """

    text = str(value or "").strip()
    if not text:
        return [default_region, ""]
    candidates = [(text, None if text.startswith("+") else default_region)]
    digits = re.sub(r"\D", "", text)
    if not text.startswith("+") and digits:
        candidates.append((f"+{digits}", None))
    for candidate, region in candidates:
        try:
            parsed = phonenumbers.parse(candidate, region)
        except phonenumbers.NumberParseException:
            continue
        if not phonenumbers.is_possible_number(parsed):
            continue
        parsed_region = phonenumbers.region_code_for_number(parsed) or default_region
        national = phonenumbers.format_number(parsed, PhoneNumberFormat.NATIONAL)
        return [parsed_region, national]
    return [default_region, text]


class InternationalPhoneWidget(forms.MultiWidget):
    """ES: Mantiene el nombre histórico del input y añade un selector de país.

    EN: Keeps the legacy input name while adding a country selector.
    """

    template_name = "widgets/international_phone.html"

    def __init__(self, attrs=None, *, default_region=DEFAULT_PHONE_REGION):
        self.default_region = default_region
        widgets = (
            forms.Select(
                choices=phone_region_choices(),
                attrs={"class": "form-control phone-country", "aria-label": "País o región telefónica"},
            ),
            forms.TextInput(
                attrs={
                    "class": "form-control phone-national",
                    "autocomplete": "tel-national",
                    "inputmode": "tel",
                    "placeholder": "Número nacional",
                }
            ),
        )
        super().__init__(widgets, attrs)

    def decompress(self, value):
        if isinstance(value, (list, tuple)):
            return value
        return split_phone_for_input(value, default_region=self.default_region)

    def value_from_datadict(self, data, files, name):
        region = data.get(f"{name}_region", data.get(f"{name}_0", self.default_region))
        number = data.get(name, data.get(f"{name}_1", ""))
        return [region, number]

    def value_omitted_from_data(self, data, files, name):
        return name not in data and f"{name}_1" not in data

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        subwidgets = context["widget"]["subwidgets"]
        base_id = context["widget"]["attrs"].get("id")
        subwidgets[0]["name"] = f"{name}_region"
        subwidgets[1]["name"] = name
        if base_id:
            subwidgets[0]["attrs"]["id"] = f"{base_id}_region"
            subwidgets[1]["attrs"]["id"] = base_id
        return context


class InternationalPhoneField(forms.MultiValueField):
    """ES: Combina país y número nacional y entrega exclusivamente E.164.

    EN: Combines country and national number and emits E.164 exclusively.
    """

    widget = InternationalPhoneWidget

    def __init__(self, *args, default_region=DEFAULT_PHONE_REGION, **kwargs):
        self.default_region = default_region
        fields = (
            forms.ChoiceField(choices=phone_region_choices(), required=False),
            forms.CharField(required=False, max_length=30),
        )
        kwargs.setdefault("help_text", "Selecciona el país e ingresa el número nacional; se guardará en formato internacional.")
        kwargs["widget"] = InternationalPhoneWidget(default_region=default_region)
        super().__init__(fields=fields, require_all_fields=False, *args, **kwargs)

    def compress(self, data_list):
        if not data_list:
            return ""
        region, number = data_list
        if not str(number or "").strip():
            if self.required:
                raise ValidationError(self.error_messages["required"], code="required")
            return ""
        return normalize_phone_e164(number, region=region or self.default_region)


def use_international_phone_field(form, name: str) -> InternationalPhoneField:
    """ES: Sustituye un campo de modelo conservando su contrato de formulario.

    EN: Replaces a model field while preserving its form contract.
    """

    previous = form.fields[name]
    field = InternationalPhoneField(
        label=previous.label,
        required=previous.required,
        disabled=previous.disabled,
    )
    field.initial = previous.initial
    form.fields[name] = field
    return field
