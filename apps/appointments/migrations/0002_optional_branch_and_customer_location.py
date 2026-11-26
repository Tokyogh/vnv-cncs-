"""ES: Separa residencia y sede, permitiendo solicitudes aún no asignadas.

EN: Separates residence and venue while allowing unassigned requests.
"""

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("appointments", "0001_initial"),
        ("branches", "0003_branch_public_directory_fields"),
    ]

    operations = [
        migrations.AlterField(
            model_name="appointmentrequest",
            name="branch",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="appointment_requests",
                to="branches.branch",
            ),
        ),
        migrations.AddField(
            model_name="appointmentrequest",
            name="province",
            field=models.CharField(blank=True, db_index=True, max_length=90),
        ),
        migrations.AddField(
            model_name="appointmentrequest",
            name="city",
            field=models.CharField(blank=True, db_index=True, max_length=90),
        ),
    ]
