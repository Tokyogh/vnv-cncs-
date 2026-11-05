"""ES: Añade referencias no secretas a plantillas aprobadas de WhatsApp.

EN: Adds non-secret references to approved WhatsApp templates.
"""

import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("notifications", "0007_notificationdelivery_unique_notification_provider_message")]

    operations = [
        migrations.AddField(
            model_name="notificationtemplate",
            name="whatsapp_language_code",
            field=models.CharField(
                blank=True,
                default="es",
                help_text="Código de idioma aprobado por el proveedor, por ejemplo es o es_MX.",
                max_length=16,
                validators=[
                    django.core.validators.RegexValidator(
                        message="Use un código de idioma como es o es_MX.",
                        regex="^[a-z]{2,3}(?:_[A-Z]{2})?$",
                    )
                ],
            ),
        ),
        migrations.AddField(
            model_name="notificationtemplate",
            name="whatsapp_template_name",
            field=models.CharField(
                blank=True,
                help_text="Nombre exacto de la plantilla aprobada por WhatsApp Business; no es el nombre interno.",
                max_length=512,
                validators=[
                    django.core.validators.RegexValidator(
                        message="Use únicamente el nombre aprobado en minúsculas, números y guiones bajos.",
                        regex="^[a-z0-9_]+$",
                    )
                ],
            ),
        ),
    ]
