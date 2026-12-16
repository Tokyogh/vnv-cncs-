import logging
from decimal import ROUND_CEILING, Decimal

from django.db import migrations, models

logger = logging.getLogger("apps.inventory.migrations")


def round_up_fractional_minimum_stock(BranchStock):
    """ES: Redondea hacia arriba solo el stock mínimo fraccionario (7,50 → 8) y lo deja en el log.

    EN: Rounds up only fractional minimum stock (7.50 → 8) and records it in the log.
    El stock mínimo es un umbral de alerta, no un conteo físico: redondear hacia arriba conserva la alerta.
    Minimum stock is an alert threshold, not a physical count: rounding up keeps the alert.
    """

    adjusted = 0
    for row in BranchStock.objects.values("pk", "minimum_stock").iterator(chunk_size=500):
        value = row["minimum_stock"]
        if value is None:
            continue
        value = Decimal(value)
        if not value.is_finite() or value < 0 or value == value.to_integral_value():
            continue  # ES: Negativos y no finitos siguen bloqueando. EN: Negative/non-finite still block.
        rounded = value.to_integral_value(rounding=ROUND_CEILING)
        BranchStock.objects.filter(pk=row["pk"]).update(minimum_stock=rounded)
        adjusted += 1
        logger.warning(
            "inventory.0003: stock mínimo fraccionario redondeado hacia arriba en stock id=%s: %s -> %s",
            row["pk"],
            value,
            rounded,
        )
    if adjusted:
        logger.warning("inventory.0003: %s stock(s) mínimo(s) fraccionario(s) redondeado(s) hacia arriba.", adjusted)


def reject_fractional_inventory(apps, schema_editor):
    BranchStock = apps.get_model("inventory", "BranchStock")
    StockMovement = apps.get_model("inventory", "StockMovement")
    SaleLine = apps.get_model("sales", "SaleLine")
    round_up_fractional_minimum_stock(BranchStock)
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
