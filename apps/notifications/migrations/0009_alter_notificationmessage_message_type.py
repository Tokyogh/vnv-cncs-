"""ES: Nombra las notificaciones comerciales sin atribuirles carácter tributario.

EN: Names commercial notifications without implying tax-document status.
"""

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("notifications", "0008_notificationtemplate_whatsapp_contract"),
    ]

    operations = [
        migrations.AlterField(
            model_name="notificationmessage",
            name="message_type",
            field=models.CharField(
                choices=[
                    ("message", "Mensaje"),
                    ("alert", "Alerta"),
                    ("invoice", "Documento comercial"),
                    ("document", "Documento"),
                    ("maintenance", "Mantenimiento"),
                    ("system", "Sistema"),
                ],
                db_index=True,
                default="message",
                max_length=30,
            ),
        ),
    ]
