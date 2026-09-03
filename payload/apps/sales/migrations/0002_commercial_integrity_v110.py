from django.db import migrations, models
from django.db.models import Count, Q


def validate_existing_commercial_integrity(apps, schema_editor):
    SaleRecord = apps.get_model("sales", "SaleRecord")

    invalid_reservations = list(
        SaleRecord.objects.filter(
            is_deleted=False,
            status="reserved",
            reserved_until__isnull=True,
        ).values_list("number", flat=True)[:20]
    )
    duplicate_units = list(
        SaleRecord.objects.filter(
            is_deleted=False,
            vehicle_id__isnull=False,
            status__in=["reserved", "sold"],
        )
        .values("vehicle_id")
        .annotate(total=Count("id"))
        .filter(total__gt=1)
        .values_list("vehicle_id", "total")[:20]
    )

    problems = []
    if invalid_reservations:
        problems.append(
            "reservas sin vencimiento: " + ", ".join(invalid_reservations)
        )
    if duplicate_units:
        problems.append(
            "unidades comprometidas por varias operaciones: "
            + ", ".join(f"vehicle_id={vehicle_id} ({total})" for vehicle_id, total in duplicate_units)
        )
    if problems:
        raise RuntimeError(
            "La migración de integridad comercial se detuvo para no ocultar datos inconsistentes. "
            + " | ".join(problems)
            + ". Corrige estos registros de forma auditada y vuelve a ejecutar migrate."
        )


class Migration(migrations.Migration):
    dependencies = [("sales", "0001_initial")]

    operations = [
        migrations.RunPython(validate_existing_commercial_integrity, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="salerecord",
            constraint=models.UniqueConstraint(
                fields=("vehicle",),
                condition=Q(
                    vehicle__isnull=False,
                    is_deleted=False,
                    status__in=["reserved", "sold"],
                ),
                name="unique_active_vehicle_commitment",
            ),
        ),
        migrations.AddConstraint(
            model_name="salerecord",
            constraint=models.CheckConstraint(
                condition=~Q(status="reserved") | Q(reserved_until__isnull=False),
                name="reserved_sale_requires_expiry",
            ),
        ),
    ]
