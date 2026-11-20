"""ES: Migra originales heredados a privado y genera derivados acotados.

EN: Migrates legacy originals to private storage and builds bounded variants.
"""

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.vehicles.images import ensure_public_vehicle_image, withdraw_public_vehicle_image
from apps.vehicles.models import VehicleResource


class Command(BaseCommand):
    """ES: Audita y migra imágenes heredadas sin publicar originales.

    EN: Audits and migrates legacy images without publishing originals.
    """

    help = "Audita o migra imágenes vehiculares heredadas; el modo predeterminado no escribe."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true", help="Aplica la migración después del respaldo operativo.")
        parser.add_argument("--fail-on-error", action="store_true", help="Devuelve error si algún archivo no se decodifica.")

    def handle(self, *args, **options):
        """ES: Ejecuta dry-run o migración transaccional con cuarentena segura.

        EN: Runs a dry-run or transactional migration with safe quarantine.
        """

        queryset = VehicleResource.objects.filter(
            resource_type=VehicleResource.ResourceType.IMAGE,
            original_file="",
        ).exclude(file="").order_by("pk")
        total = queryset.count()
        if not options["apply"]:
            self.stdout.write(f"DRY-RUN: {total} originales públicos heredados requieren revisión.")
            self.stdout.write("Ejecute con --apply sólo después de verificar respaldo y almacenamiento privado.")
            return

        migrated = 0
        failed = 0
        quarantined = 0
        for resource in queryset.iterator(chunk_size=100):
            try:
                with transaction.atomic():
                    has_public_reference = resource.vehicle_media.filter(
                        is_public=True,
                        vehicle__is_deleted=False,
                        vehicle__status="available",
                        vehicle__published_at__isnull=False,
                    ).exists() or resource.vehicle_part_images.filter(
                        vehicle__is_deleted=False,
                        vehicle__status="available",
                        vehicle__published_at__isnull=False,
                    ).exists()
                    if has_public_reference:
                        ensure_public_vehicle_image(resource)
                    else:
                        withdraw_public_vehicle_image(resource)
                migrated += 1
            except Exception as exc:  # noqa: BLE001 - el resumen no expone rutas ni contenido
                failed += 1
                orphan_private_name = resource.original_file.name if resource.original_file else ""
                private_storage = resource.original_file.storage
                with transaction.atomic():
                    resource.refresh_from_db()
                    withdraw_public_vehicle_image(resource, force=True)
                    if orphan_private_name and orphan_private_name != resource.original_file.name:
                        transaction.on_commit(
                            lambda name=orphan_private_name, storage=private_storage: storage.delete(name)
                        )
                quarantined += 1
                self.stderr.write(f"Recurso {resource.pk}: {exc.__class__.__name__}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Migrados: {migrated}; en cuarentena: {quarantined}; fallidos: {failed}; total: {total}."
            )
        )
        if failed and options["fail_on_error"]:
            raise CommandError("La migración terminó con imágenes que requieren remediación manual.")
