"""ES: Sustituye textos técnicos heredados por mensajes públicos neutrales.

EN: Replaces inherited technical copy with neutral public messages.
"""

from django.db import migrations, models


LEGACY_VALUES = {
    "hero_subtitle": (
        "Catálogo público profesional conectado con operación interna protegida para equipo autorizado.",
        "Explora vehículos publicados y solicita información al equipo de la concesionaria.",
    ),
    "attention_title": (
        "Un flujo simple para clientes, completo para la empresa",
        "Atención para cada etapa de tu vehículo",
    ),
    "footer_text": (
        "Plataforma web empresarial para operación automotriz y experiencia comercial de concesionaria.",
        "Vehículos, atención y servicios de concesionaria en un solo lugar.",
    ),
}


def replace_legacy_copy(apps, schema_editor):
    """ES: Cambia solo valores históricos exactos y preserva textos del propietario.

    EN: Changes only exact legacy values and preserves owner-authored copy.
    """

    settings_model = apps.get_model("enterprise", "CompanyPublicSettings")
    for field, (legacy, replacement) in LEGACY_VALUES.items():
        settings_model.objects.filter(**{field: legacy}).update(**{field: replacement})


class Migration(migrations.Migration):
    """ES: Versiona defaults seguros y su actualización de datos acotada.

    EN: Versions safe defaults and their scoped data update.
    """

    dependencies = [("enterprise", "0005_enable_public_client_registration")]

    operations = [
        migrations.AlterField(
            model_name="companypublicsettings",
            name="hero_subtitle",
            field=models.TextField(
                default="Explora vehículos publicados y solicita información al equipo de la concesionaria."
            ),
        ),
        migrations.AlterField(
            model_name="companypublicsettings",
            name="attention_title",
            field=models.CharField(
                default="Atención para cada etapa de tu vehículo",
                max_length=160,
            ),
        ),
        migrations.AlterField(
            model_name="companypublicsettings",
            name="footer_text",
            field=models.TextField(
                default="Vehículos, atención y servicios de concesionaria en un solo lugar."
            ),
        ),
        migrations.RunPython(replace_legacy_copy, migrations.RunPython.noop),
    ]
