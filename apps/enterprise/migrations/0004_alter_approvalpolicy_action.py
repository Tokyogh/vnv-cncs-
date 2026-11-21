"""ES: Distingue la anulación comercial de una anulación tributaria.

EN: Distinguishes commercial-document cancellation from tax cancellation.
"""

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("enterprise", "0003_companypublicsettings_ga4"),
    ]

    operations = [
        migrations.AlterField(
            model_name="approvalpolicy",
            name="action",
            field=models.CharField(
                choices=[
                    ("price_change", "Cambio de precio de vehículo"),
                    ("discount", "Descuento comercial"),
                    ("sale_confirmation", "Confirmación de venta"),
                    ("invoice_void", "Anulación de documento comercial"),
                    ("stock_adjustment", "Ajuste de stock"),
                    ("permanent_delete", "Eliminación permanente"),
                    ("critical_status_change", "Cambio de estado crítico"),
                ],
                db_index=True,
                max_length=40,
            ),
        ),
    ]
