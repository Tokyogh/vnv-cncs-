"""ES: Implementa el comando administrativo «check commercial integrity» para ventas.

EN: Implements the «check commercial integrity» management command for sales.

Contexto existente / Existing context:
Django management command for check commercial integrity.
"""

from django.core.management.base import BaseCommand, CommandError
from django.db.models import Count

from apps.sales.models import SaleRecord
from apps.vehicles.models import CustomerVehicle, Vehicle, VehicleLinkCode


class Command(BaseCommand):
    help = "Valida precondiciones de integridad comercial sin modificar datos."

    def handle(self, *args, **options):
        missing_expiry = list(SaleRecord.objects.filter(
            is_deleted=False, status=SaleRecord.Status.RESERVED, reserved_until__isnull=True,
        ).values_list("number", flat=True)[:20])
        duplicates = list(SaleRecord.objects.filter(
            is_deleted=False, vehicle_id__isnull=False,
            status__in=[SaleRecord.Status.RESERVED, SaleRecord.Status.SOLD],
        ).values("vehicle_id").annotate(total=Count("id")).filter(total__gt=1).values_list("vehicle_id", "total")[:20])
        sold_sale_wrong_vehicle_status = list(
            SaleRecord.objects.filter(
                is_deleted=False,
                status=SaleRecord.Status.SOLD,
                vehicle__isnull=False,
            )
            .exclude(vehicle__status=Vehicle.Status.SOLD)
            .values_list("number", flat=True)[:20]
        )
        sold_vehicle_without_sale = list(
            Vehicle.objects.filter(is_deleted=False, status=Vehicle.Status.SOLD)
            .exclude(sales__is_deleted=False, sales__status=SaleRecord.Status.SOLD)
            .values_list("internal_code", flat=True)[:20]
        )
        owner_mismatches = []
        active_owners = CustomerVehicle.objects.filter(
            is_active=True,
            role_type=CustomerVehicle.RoleType.OWNER,
        ).select_related("vehicle")[:100]
        for owner in active_owners:
            sold_sale = (
                SaleRecord.objects.filter(
                    vehicle=owner.vehicle,
                    is_deleted=False,
                    status=SaleRecord.Status.SOLD,
                )
                .only("customer_id")
                .first()
            )
            if sold_sale and sold_sale.customer_id != owner.customer_id:
                owner_mismatches.append(owner.vehicle.internal_code)
                if len(owner_mismatches) == 20:
                    break
        problems = []
        if missing_expiry:
            problems.append("reservas sin vencimiento: " + ", ".join(missing_expiry))
        if duplicates:
            problems.append("unidades duplicadas: " + ", ".join(f"vehicle_id={pk} ({total})" for pk, total in duplicates))
        if sold_sale_wrong_vehicle_status:
            problems.append(
                "ventas confirmadas con vehículo no vendido: " + ", ".join(sold_sale_wrong_vehicle_status)
            )
        if sold_vehicle_without_sale:
            problems.append(
                "vehículos vendidos sin venta confirmada: " + ", ".join(sold_vehicle_without_sale)
            )
        if owner_mismatches:
            problems.append(
                "titular distinto del comprador confirmado: " + ", ".join(owner_mismatches)
            )
        if problems:
            raise CommandError("Integridad comercial no apta para migrar. " + " | ".join(problems))
        legacy_codes = VehicleLinkCode.objects.filter(
            intended_customer__isnull=True,
        ).count()
        if legacy_codes:
            self.stdout.write(
                self.style.WARNING(
                    f"Se detectaron {legacy_codes} códigos históricos sin destinatario; deben reemplazarse antes del canje."
                )
            )
        self.stdout.write(self.style.SUCCESS("Integridad comercial validada."))
