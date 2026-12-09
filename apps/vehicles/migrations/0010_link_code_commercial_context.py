"""ES: Vincula la entrega digital con su venta o excepción autorizada.

EN: Links digital delivery codes to their sale or authorized exception.
"""

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("customers", "0004_customeridentityverification"),
        ("sales", "0002_commercial_integrity_v110"),
        ("vehicles", "0009_vehicle_image_variants"),
    ]

    operations = [
        migrations.AddField(
            model_name="vehiclelinkcode",
            name="exception_reason",
            field=models.CharField(
                blank=True,
                help_text="Justificación obligatoria si no existe venta confirmada o el destinatario no es el comprador.",
                max_length=220,
            ),
        ),
        migrations.AddField(
            model_name="vehiclelinkcode",
            name="intended_customer",
            field=models.ForeignKey(
                blank=True,
                help_text="Comprador o destinatario autorizado que puede canjear el código.",
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="authorized_vehicle_link_codes",
                to="customers.customer",
            ),
        ),
        migrations.AddField(
            model_name="vehiclelinkcode",
            name="sale",
            field=models.ForeignKey(
                blank=True,
                help_text="Venta confirmada que autoriza la entrega digital, cuando existe.",
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="vehicle_link_codes",
                to="sales.salerecord",
            ),
        ),
    ]
