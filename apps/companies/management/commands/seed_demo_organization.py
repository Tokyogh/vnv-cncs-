from django.core.management.base import BaseCommand
from django.db import transaction

from apps.branches.models import Branch
from apps.companies.models import Company


class Command(BaseCommand):
    help = "Crea una empresa y sucursales demo para probar Vinova Pro localmente."

    @transaction.atomic
    def handle(self, *args, **options):
        company, _ = Company.objects.update_or_create(
            ruc="1799999999001",
            defaults={
                "legal_name": "Vinova Demo Motors S.A.",
                "commercial_name": "Vinova Demo Motors",
                "email": "contacto@vinova.local",
                "phone": "+593 2 000 0000",
                "address": "Dirección demo para desarrollo local",
                "primary_color": "#123b63",
                "secondary_color": "#eef3f8",
                "is_active": True,
            },
        )
        branches = [
            {
                "code": "QUITO-NORTE",
                "name": "Concesionaria Quito Norte",
                "branch_type": Branch.BranchType.DEALERSHIP,
                "city": "Quito",
                "address": "Av. principal demo, Quito",
                "phone": "+593 2 111 1111",
                "email": "quito@vinova.local",
                "is_public": True,
                "is_active": True,
            },
            {
                "code": "GYE-CENTRO",
                "name": "Centro de atención Guayaquil",
                "branch_type": Branch.BranchType.SERVICE_CENTER,
                "city": "Guayaquil",
                "address": "Av. demo centro, Guayaquil",
                "phone": "+593 4 222 2222",
                "email": "guayaquil@vinova.local",
                "is_public": True,
                "is_active": True,
            },
            {
                "code": "BODEGA-CENTRAL",
                "name": "Bodega Central",
                "branch_type": Branch.BranchType.WAREHOUSE,
                "city": "Quito",
                "address": "Zona logística demo",
                "phone": "+593 2 333 3333",
                "email": "bodega@vinova.local",
                "is_public": False,
                "is_active": True,
            },
        ]
        for data in branches:
            Branch.objects.update_or_create(company=company, code=data["code"], defaults=data)
        self.stdout.write(self.style.SUCCESS("Empresa y sucursales demo creadas."))
