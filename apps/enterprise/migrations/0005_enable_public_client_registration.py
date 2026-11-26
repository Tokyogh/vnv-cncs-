"""ES: Activa el registro público exclusivamente para clientes.

EN: Enables public self-registration exclusively for customer accounts.
"""

from django.db import migrations, models


def enable_client_registration(apps, schema_editor):
    """ES: Corrige el valor heredado sin alterar roles ni cuentas existentes.

    EN: Corrects the inherited setting without changing existing roles or accounts.
    """

    public_settings = apps.get_model("enterprise", "CompanyPublicSettings")
    public_settings.objects.filter(allow_client_registration=False).update(
        allow_client_registration=True
    )


class Migration(migrations.Migration):
    dependencies = [
        ("enterprise", "0004_alter_approvalpolicy_action"),
    ]

    operations = [
        migrations.AlterField(
            model_name="companypublicsettings",
            name="allow_client_registration",
            field=models.BooleanField(
                default=True,
                help_text=(
                    "Permite crear cuentas públicas exclusivamente con acceso de cliente. "
                    "No crea Staff ni enlaza expedientes existentes."
                ),
            ),
        ),
        migrations.RunPython(enable_client_registration, migrations.RunPython.noop),
    ]
