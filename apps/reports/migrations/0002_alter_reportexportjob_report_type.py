"""ES: Aclara que el reporte financiero enumera documentos comerciales, no facturas tributarias.

EN: Clarifies that the financial report lists commercial documents, not tax invoices.
"""

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("reports", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="reportexportjob",
            name="report_type",
            field=models.CharField(
                choices=[
                    ("executive", "Resumen ejecutivo"),
                    ("sales", "Ventas por fecha"),
                    ("branches", "Ventas por sucursal"),
                    ("vehicles", "Vehículos por estado"),
                    ("inventory", "Inventario bajo"),
                    ("stock_movements", "Movimientos de stock"),
                    ("invoices", "Documentos comerciales emitidos"),
                    ("customers", "Clientes nuevos"),
                    ("activity", "Actividad de usuarios"),
                    ("products", "Productos más vendidos"),
                ],
                db_index=True,
                max_length=40,
            ),
        ),
    ]
