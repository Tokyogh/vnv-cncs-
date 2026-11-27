"""ES: Catálogo versionado y validación compartida de ubicaciones de Ecuador.

EN: Versioned catalog and shared validation for Ecuador locations.

La fuente primaria es el Clasificador Geográfico Estadístico 2025 del INEC,
actualizado al 31 de diciembre de 2024. Los cantones se contrastan con el
conjunto MDG_OTC_2025_v1 del Ministerio de Gobierno (Datos Abiertos Ecuador).
La interfaz conserva el término «ciudad» usado por el producto y muestra los
cantones oficiales como opciones geográficas; Quito usa su nombre ciudadano en
lugar del nombre administrativo completo del distrito metropolitano.
"""

from __future__ import annotations

from collections import defaultdict

from django import forms

INEC_CATALOG_VERSION = "CGE 2025 (actualizado 2024-12-31)"
INEC_CATALOG_URL = "https://aplicaciones2.ecuadorencifras.gob.ec/SIN/descargas/cge2025.pdf"
MDG_DATASET_VERSION = "MDG_OTC_2025_v1"
MDG_DATASET_URL = "https://www.datosabiertos.gob.ec/dataset/organizacion-territorial-cantonal"

# ES: Valores oficiales en orden DPA; se excluyen «Isla» y la zona Juval porque
# no son provincias. EN: Official DPA order; non-province study zones excluded.
_OFFICIAL_CANTONS = {
    "AZUAY": ("CUENCA", "GIRÓN", "GUALACEO", "NABÓN", "PAUTE", "PUCARÁ", "SAN FERNANDO", "SANTA ISABEL", "SÍGSIG", "OÑA", "CHORDELEG", "EL PAN", "SEVILLA DE ORO", "GUACHAPALA", "CAMILO PONCE ENRÍQUEZ"),
    "BOLÍVAR": ("GUARANDA", "CHILLANES", "CHIMBO", "ECHEANDÍA", "SAN MIGUEL", "CALUMA", "LAS NAVES"),
    "CAÑAR": ("AZOGUES", "BIBLIÁN", "CAÑAR", "LA TRONCAL", "EL TAMBO", "DÉLEG", "SUSCAL"),
    "CARCHI": ("TULCÁN", "BOLÍVAR", "ESPEJO", "MIRA", "MONTÚFAR", "SAN PEDRO DE HUACA"),
    "COTOPAXI": ("LATACUNGA", "LA MANÁ", "PANGUA", "PUJILÍ", "SALCEDO", "SAQUISILÍ", "SIGCHOS"),
    "CHIMBORAZO": ("RIOBAMBA", "ALAUSÍ", "COLTA", "CHAMBO", "CHUNCHI", "GUAMOTE", "GUANO", "PALLATANGA", "PENIPE", "CUMANDÁ"),
    "EL ORO": ("MACHALA", "ARENILLAS", "ATAHUALPA", "BALSAS", "CHILLA", "EL GUABO", "HUAQUILLAS", "MARCABELÍ", "PASAJE", "PIÑAS", "PORTOVELO", "SANTA ROSA", "ZARUMA", "LAS LAJAS"),
    "ESMERALDAS": ("ESMERALDAS", "ELOY ALFARO", "MUISNE", "QUININDÉ", "SAN LORENZO", "ATACAMES", "RIOVERDE"),
    "GUAYAS": ("GUAYAQUIL", "ALFREDO BAQUERIZO MORENO (JUJÁN)", "BALAO", "BALZAR", "COLIMES", "DAULE", "DURÁN", "EL EMPALME", "EL TRIUNFO", "MILAGRO", "NARANJAL", "NARANJITO", "PALESTINA", "PEDRO CARBO", "SAMBORONDÓN", "SANTA LUCÍA", "SALITRE", "SAN JACINTO DE YAGUACHI", "PLAYAS", "SIMÓN BOLÍVAR", "CORONEL MARCELINO MARIDUEÑA", "LOMAS DE SARGENTILLO", "NOBOL", "GENERAL ANTONIO ELIZALDE", "ISIDRO AYORA"),
    "IMBABURA": ("IBARRA", "ANTONIO ANTE", "COTACACHI", "OTAVALO", "PIMAMPIRO", "SAN MIGUEL DE URCUQUÍ"),
    "LOJA": ("LOJA", "CALVAS", "CATAMAYO", "CELICA", "CHAGUARPAMBA", "ESPÍNDOLA", "GONZANAMÁ", "MACARÁ", "PALTAS", "PUYANGO", "SARAGURO", "SOZORANGA", "ZAPOTILLO", "PINDAL", "QUILANGA", "OLMEDO"),
    "LOS RÍOS": ("BABAHOYO", "BABA", "MONTALVO", "PUEBLOVIEJO", "QUEVEDO", "URDANETA", "VENTANAS", "VINCES", "PALENQUE", "BUENA FE", "VALENCIA", "MOCACHE", "QUINSALOMA"),
    "MANABÍ": ("PORTOVIEJO", "BOLÍVAR", "CHONE", "EL CARMEN", "FLAVIO ALFARO", "JIPIJAPA", "JUNÍN", "MANTA", "MONTECRISTI", "PAJÁN", "PICHINCHA", "ROCAFUERTE", "SANTA ANA", "SUCRE", "TOSAGUA", "24 DE MAYO", "PEDERNALES", "OLMEDO", "PUERTO LÓPEZ", "JAMA", "JARAMIJÓ", "SAN VICENTE"),
    "MORONA SANTIAGO": ("MORONA", "GUALAQUIZA", "LIMÓN INDANZA", "PALORA", "SANTIAGO", "SUCÚA", "HUAMBOYA", "SAN JUAN BOSCO", "TAISHA", "LOGROÑO", "PABLO SEXTO", "TIWINTZA", "SEVILLA DON BOSCO"),
    "NAPO": ("TENA", "ARCHIDONA", "EL CHACO", "QUIJOS", "CARLOS JULIO AROSEMENA TOLA"),
    "PASTAZA": ("PASTAZA", "MERA", "SANTA CLARA", "ARAJUNO"),
    "PICHINCHA": ("DISTRITO METROPOLITANO DE QUITO", "CAYAMBE", "MEJÍA", "PEDRO MONCAYO", "RUMIÑAHUI", "SAN MIGUEL DE LOS BANCOS", "PEDRO VICENTE MALDONADO", "PUERTO QUITO"),
    "TUNGURAHUA": ("AMBATO", "BAÑOS DE AGUA SANTA", "CEVALLOS", "MOCHA", "PATATE", "QUERO", "SAN PEDRO DE PELILEO", "SANTIAGO DE PÍLLARO", "TISALEO"),
    "ZAMORA CHINCHIPE": ("ZAMORA", "CHINCHIPE", "NANGARITZA", "YACUAMBI", "YANTZAZA", "EL PANGUI", "CENTINELA DEL CÓNDOR", "PALANDA", "PAQUISHA"),
    "GALÁPAGOS": ("SAN CRISTÓBAL", "ISABELA", "SANTA CRUZ"),
    "SUCUMBÍOS": ("LAGO AGRIO", "GONZALO PIZARRO", "PUTUMAYO", "SHUSHUFINDI", "SUCUMBÍOS", "CASCALES", "CUYABENO"),
    "ORELLANA": ("FRANCISCO DE ORELLANA", "AGUARICO", "LA JOYA DE LOS SACHAS", "LORETO"),
    "SANTO DOMINGO DE LOS TSÁCHILAS": ("SANTO DOMINGO", "LA CONCORDIA"),
    "SANTA ELENA": ("SANTA ELENA", "LA LIBERTAD", "SALINAS"),
}

_LOWERCASE_WORDS = {"de", "del", "la", "las", "los", "y", "en"}


def _display_name(value: str) -> str:
    words = value.title().split()
    return " ".join(word.lower() if index and word.lower() in _LOWERCASE_WORDS else word for index, word in enumerate(words))


def _city_name(value: str) -> str:
    if value == "DISTRITO METROPOLITANO DE QUITO":
        return "Quito"
    return _display_name(value)


PROVINCE_CITIES = {
    _display_name(province): tuple(_city_name(city) for city in cities)
    for province, cities in _OFFICIAL_CANTONS.items()
}
PROVINCE_CHOICES = tuple((province, province) for province in PROVINCE_CITIES)
CITY_CHOICES = tuple(
    (city, f"{city} — {province}")
    for province, cities in PROVINCE_CITIES.items()
    for city in cities
)
_CITY_PROVINCES: dict[str, set[str]] = defaultdict(set)
for _province, _cities in PROVINCE_CITIES.items():
    for _city in _cities:
        _CITY_PROVINCES[_city].add(_province)


def is_valid_ecuador_location(province: str, city: str) -> bool:
    """ES: Comprueba la pareja oficial. EN: Checks the official pair."""

    return province in PROVINCE_CITIES and city in PROVINCE_CITIES[province]


def ecuador_location_errors(province: str, city: str) -> dict[str, str]:
    """ES: Devuelve errores de contrato sin depender del adaptador de entrada.

    EN: Returns contract errors without depending on the input adapter.
    """

    if not province and not city:
        return {}
    if not province:
        return {"province": "Selecciona la provincia correspondiente a la ciudad."}
    if not city:
        return {"city": "Selecciona una ciudad o cantón de la provincia."}
    if not is_valid_ecuador_location(province, city):
        return {"city": "La ciudad o cantón no pertenece a la provincia seleccionada."}
    return {}


class EcuadorCitySelect(forms.Select):
    """ES: Expone la provincia por opción para el filtro progresivo del navegador.

    EN: Exposes each option's province for progressive browser filtering.
    """

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        text = str(label)
        if value and " — " in text:
            province = text.split(" — ", 1)[1].removesuffix(" (valor histórico)")
            option["attrs"]["data-province"] = province
        return option


def configure_ecuador_location_fields(
    form,
    *,
    province_name: str = "province",
    city_name: str = "city",
    province_label: str | None = None,
    city_label: str | None = None,
) -> None:
    """ES: Sustituye dos campos conservando obligatoriedad, valores y fallback.

    EN: Replaces two fields while preserving required state, values, and fallback.
    """

    old_province = form.fields[province_name]
    old_city = form.fields[city_name]
    province_value = str(form.initial.get(province_name) or "").strip()
    city_value = str(form.initial.get(city_name) or "").strip()
    legacy_pair = (province_value, city_value)

    province_choices = [("", "Selecciona una provincia"), *PROVINCE_CHOICES]
    city_choices = [("", "Selecciona primero una provincia"), *CITY_CHOICES]
    if province_value and province_value not in PROVINCE_CITIES:
        province_choices.append((province_value, f"{province_value} (valor histórico)"))
    if city_value and not is_valid_ecuador_location(province_value, city_value):
        city_choices.append((city_value, f"{city_value} — {province_value} (valor histórico)"))

    province_field = forms.ChoiceField(
        label=province_label or old_province.label,
        required=old_province.required,
        help_text=old_province.help_text,
        choices=province_choices,
        initial=province_value or old_province.initial,
        widget=forms.Select(
            attrs={
                **old_province.widget.attrs,
                "class": "form-control",
                "autocomplete": "address-level1",
                "data-ecuador-province": "true",
                "data-city-target": f"id_{city_name}",
                "data-searchable-select": "true",
                "data-search-placeholder": "Buscar provincia...",
            }
        ),
    )
    city_field = forms.ChoiceField(
        label=city_label or old_city.label,
        required=old_city.required,
        help_text=old_city.help_text,
        choices=city_choices,
        initial=city_value or old_city.initial,
        widget=EcuadorCitySelect(
            attrs={
                **old_city.widget.attrs,
                "class": "form-control",
                "autocomplete": "address-level2",
                "data-ecuador-city": "true",
                "data-searchable-select": "true",
                "data-search-placeholder": "Buscar ciudad o cantón...",
            }
        ),
    )
    form.fields[province_name] = province_field
    form.fields[city_name] = city_field
    form._ecuador_location_fields = (province_name, city_name)
    form._ecuador_legacy_location = legacy_pair if any(legacy_pair) and not is_valid_ecuador_location(*legacy_pair) else None


def validate_ecuador_location(form, cleaned_data: dict) -> dict:
    """ES: Rechaza valores parciales o combinaciones ajenas al catálogo.

    EN: Rejects partial values or combinations outside the catalog.
    """

    province_name, city_name = getattr(form, "_ecuador_location_fields", ("province", "city"))
    province = cleaned_data.get(province_name) or ""
    city = cleaned_data.get(city_name) or ""
    errors = ecuador_location_errors(province, city)
    if errors and getattr(form, "_ecuador_legacy_location", None) != (province, city):
        for field_name, message in errors.items():
            target = province_name if field_name == "province" else city_name
            form.add_error(target, message)
    return cleaned_data
