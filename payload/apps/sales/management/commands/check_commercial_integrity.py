from django.core.management.base import BaseCommand, CommandError
from django.db.models import Count

from apps.sales.models import SaleRecord


class Command(BaseCommand):
    help = "Valida precondiciones de integridad antes de activar las restricciones comerciales v1.1.0."

    def handle(self, *args, **options):
        invalid_reservations = list(
            SaleRecord.objects.filter(
                is_deleted=False,
                status=SaleRecord.Status.RESERVED,
                reserved_until__isnull=True,
            ).values_list("number", flat=True)[:20]
        )
        duplicate_units = list(
            SaleRecord.objects.filter(
                is_deleted=False,
                vehicle_id__isnull=False,
                status__in=[SaleRecord.Status.RESERVED, SaleRecord.Status.SOLD],
            )
            .values("vehicle_id")
            .annotate(total=Count("id"))
            .filter(total__gt=1)
            .values_list("vehicle_id", "total")[:20]
        )

        problems = []
        if invalid_reservations:
            problems.append("reservas sin vencimiento: " + ", ".join(invalid_reservations))
        if duplicate_units:
            problems.append(
                "unidades comprometidas por varias operaciones: "
                + ", ".join(
                    f"vehicle_id={vehicle_id} ({total})"
                    for vehicle_id, total in duplicate_units
                )
            )
        if problems:
            raise CommandError(
                "Integridad comercial no apta para migrar. "
                + " | ".join(problems)
                + ". Corrige los registros mediante un proceso auditado."
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Integridad comercial validada: no existen reservas sin vencimiento "
                "ni compromisos activos duplicados por unidad."
            )
        )
