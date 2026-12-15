from decimal import Decimal

from django.db import migrations, models


def reject_fractional_inventory(apps, schema_editor):
    BranchStock = apps.get_model("inventory", "BranchStock")
    StockMovement = apps.get_model("inventory", "StockMovement")
    SaleLine = apps.get_model("sales", "SaleLine")
    problems = []

    def inspect(queryset, label, fields):
        for row in queryset.values("pk", *fields).iterator(chunk_size=500):
            invalid = []
            for name in fields:
                if row[name] is None:
                    continue
                value = Decimal(row[name])
                reasons = []
                if not value.is_finite():
                    reasons.append("no finita")
                else:
                    if value < 0:
                        reasons.append("negativa")
                    if value != value.to_integral_value():
                        reasons.append("fraccionaria")
                if reasons:
                    invalid.append(f"{name}={'/'.join(reasons)}")
            if invalid:
                problems.append(f"{label} id={row['pk']} ({', '.join(invalid)})")
                if len(problems) >= 20:
                    return

    inspect(BranchStock.objects.all(), "stock", ("quantity", "reserved_quantity", "minimum_stock"))
    if len(problems) < 20:
        inspect(
            StockMovement.objects.all(),
            "movimiento",
            ("quantity", "previous_quantity", "new_quantity", "destination_previous_quantity", "destination_new_quantity"),
        )
    if len(problems) < 20:
        inspect(
            SaleLine.objects.filter(item__track_stock=True),
            "línea comercial con stock",
            ("quantity", "reserved_quantity", "fulfilled_quantity"),
        )
    if problems:
        raise RuntimeError(
            "Migración detenida: existen cantidades negativas, fraccionarias o no finitas que requieren revisión manual; no se redondearon ni eliminaron datos. "
            + " | ".join(problems)
        )


class Migration(migrations.Migration):
    dependencies = [
        ("inventory", "0002_stock_reserved_lte_quantity"),
        ("sales", "0003_direct_customer_snapshots"),
    ]

    operations = [
        migrations.RunPython(reject_fractional_inventory, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="inventoryitem",
            name="sku",
            field=models.CharField(blank=True, db_index=True, max_length=60, unique=True),
        ),
        migrations.AlterField(model_name="branchstock", name="quantity", field=models.PositiveBigIntegerField(default=0)),
        migrations.AlterField(model_name="branchstock", name="reserved_quantity", field=models.PositiveBigIntegerField(default=0)),
        migrations.AlterField(model_name="branchstock", name="minimum_stock", field=models.PositiveBigIntegerField(default=0)),
        migrations.AlterField(model_name="stockmovement", name="quantity", field=models.PositiveBigIntegerField()),
        migrations.AlterField(model_name="stockmovement", name="previous_quantity", field=models.PositiveBigIntegerField(default=0)),
        migrations.AlterField(model_name="stockmovement", name="new_quantity", field=models.PositiveBigIntegerField(default=0)),
        migrations.AlterField(model_name="stockmovement", name="destination_previous_quantity", field=models.PositiveBigIntegerField(blank=True, null=True)),
        migrations.AlterField(model_name="stockmovement", name="destination_new_quantity", field=models.PositiveBigIntegerField(blank=True, null=True)),
        migrations.AlterField(
            model_name="stockmovement",
            name="reference",
            field=models.CharField(
                blank=True,
                db_index=True,
                help_text="Documento opcional para conciliación: factura, orden, guía, transferencia o ajuste.",
                max_length=140,
            ),
        ),
    ]
