"""ES: Genera datos sintéticos coherentes para demostraciones BI en VINOVA PRO.

EN: Generates coherent synthetic data for VINOVA PRO BI demonstrations.

Solo puede ejecutarse en un entorno DEMO/LAB local identificado y nunca modifica una base de producción.
It only runs in an explicitly identified local DEMO/LAB environment and never modifies a production database.
"""

from __future__ import annotations

import random
import uuid
from datetime import datetime, timedelta
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.accounts.scopes import commercial_users_queryset, has_commercial_assignment
from apps.analytics.models import VehicleInteraction
from apps.appointments.models import AppointmentRequest, AppointmentType
from apps.branches.models import Branch
from apps.customers.models import Customer
from apps.inventory.models import BranchStock, InventoryCategory, InventoryItem, StockMovement
from apps.inventory.services import record_stock_movement
from apps.leads.models import Lead
from apps.leads.services import refresh_lead_score
from apps.sales.models import SalePayment, SaleRecord
from apps.sales.services import create_sale_from_data, confirm_sale, recalculate_sale_totals
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel

MARKER = "R14-SYNTHETIC"
SCALE_TARGETS = {
    "tiny": {
        "customers": 4, "vehicles": 3, "leads": 5, "quotes": 3,
        "reservations": 2, "sales": 3, "payments": 2, "parts": 3,
        "movements": 6, "appointments": 2,
    },
    "small": {
        "customers": 100, "vehicles": 80, "leads": 150, "quotes": 70,
        "reservations": 30, "sales": 40, "payments": 60, "parts": 30,
        "movements": 200, "appointments": 50,
    },
    "medium": {
        "customers": 300, "vehicles": 400, "leads": 600, "quotes": 300,
        "reservations": 150, "sales": 200, "payments": 300, "parts": 150,
        "movements": 1000, "appointments": 250,
    },
    "full": {
        "customers": 1000, "vehicles": 800, "leads": 1500, "quotes": 700,
        "reservations": 300, "sales": 400, "payments": 600, "parts": 300,
        "movements": 2000, "appointments": 500,
    },
}
CEDULA_COEFFICIENTS = (2, 1, 2, 1, 2, 1, 2, 1, 2)
PROVINCES = (9, 17, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22, 23, 24)
CITIES = (
    ("Quito", "Pichincha"),
    ("Guayaquil", "Guayas"),
    ("Cuenca", "Azuay"),
    ("Manta", "Manabí"),
    ("Ambato", "Tungurahua"),
    ("Loja", "Loja"),
)
BRAND_MODELS = {
    "Toyota": (("Corolla", "Sedán"), ("RAV4", "SUV"), ("Hilux", "Pickup")),
    "Chevrolet": (("Onix", "Hatchback"), ("Tracker", "SUV"), ("Colorado", "Pickup")),
    "Ford": (("Focus", "Hatchback"), ("Escape", "SUV"), ("Ranger", "Pickup")),
    "Mazda": (("Mazda 3", "Hatchback"), ("CX-5", "SUV"), ("BT-50", "Pickup")),
    "Hyundai": (("Accent", "Sedán"), ("Tucson", "SUV"), ("H-100", "Utilitario")),
    "Kia": (("Rio", "Hatchback"), ("Sportage", "SUV"), ("Bongo", "Utilitario")),
    "Nissan": (("Sentra", "Sedán"), ("X-Trail", "SUV"), ("Frontier", "Pickup")),
    "Volkswagen": (("Golf", "Hatchback"), ("Tiguan", "SUV"), ("Amarok", "Pickup")),
}
PART_CATALOG = (
    ("Aceite sintético 5W-30", 14.50), ("Aceite mineral 20W-50", 9.80),
    ("Filtro de aceite", 8.40), ("Filtro de aire", 16.90),
    ("Filtro de combustible", 12.30), ("Filtro de cabina", 11.75),
    ("Pastillas de freno delanteras", 42.00), ("Pastillas de freno traseras", 37.50),
    ("Disco de freno ventilado", 55.00), ("Disco de freno sólido", 48.00),
    ("Batería 12V 60Ah", 89.00), ("Batería 12V 70Ah", 104.00),
    ("Correa de distribución", 63.00), ("Correa de accesorios", 29.00),
    ("Bujía de iridio", 18.00), ("Cable de bujías", 22.00),
    ("Amortiguador delantero", 76.00), ("Amortiguador trasero", 71.00),
    ("Rodamiento de rueda", 58.00), ("Neumático 195/65 R15", 92.00),
    ("Neumático 205/55 R16", 108.00), ("Llanta de aleación 16", 135.00),
    ("Espejo lateral", 47.00), ("Parabrisas templado", 210.00),
    ("Bomba de agua", 68.00), ("Radiador", 176.00),
    ("Termostato", 24.00), ("Sensor de oxígeno", 54.00),
    ("Sensor MAF", 79.00), ("Bobina de encendido", 61.00),
    ("Alternador", 245.00), ("Motor de arranque", 198.00),
    ("Kit de alfombras", 64.00), ("Kit de organizador de maletero", 39.00),
    ("Alarma OEM", 129.00), ("Cámara de retroceso", 98.00),
    ("Sensor de parqueo", 26.00), ("Farola LED", 143.00),
    ("Mantenimiento 10.000 km", 95.00), ("Mantenimiento 20.000 km", 145.00),
)
APPOINTMENT_TYPES = (
    ("syn-visita-demo", "Visita comercial", 30, False),
    ("syn-prueba-demo", "Prueba de manejo", 45, True),
    ("syn-entrega-demo", "Entrega de vehículo", 60, True),
    ("syn-taller-demo", "Atención de taller", 90, True),
)


class SyntheticIdentityFactory:
    """ES: Genera identidades ficticias deterministas sin dependencias de ejecución extra.

    EN: Generates deterministic fictional identities without extra runtime dependencies.
    """

    FIRST_NAMES = (
        "Andrea", "Carlos", "Daniela", "Esteban", "Fernanda", "Gabriel",
        "Isabel", "Javier", "Karina", "Luis", "María", "Nicolás",
        "Paola", "Ricardo", "Sofía", "Tomás", "Valentina", "Xavier",
    )
    LAST_NAMES = (
        "Alvarado", "Benítez", "Cárdenas", "Delgado", "Espinosa", "Flores",
        "Gómez", "Herrera", "Ibarra", "Jaramillo", "López", "Mendoza",
        "Navarro", "Ortiz", "Paredes", "Quintero", "Rivas", "Zambrano",
    )

    def __init__(self) -> None:
        self.rng = random.Random()

    def seed_instance(self, seed: int) -> None:
        self.rng.seed(seed)

    def first_name(self) -> str:
        return self.rng.choice(self.FIRST_NAMES)

    def last_name(self) -> str:
        return self.rng.choice(self.LAST_NAMES)

    def name(self) -> str:
        return f"{self.first_name()} {self.last_name()}"

    def numerify(self, pattern: str) -> str:
        return "".join(str(self.rng.randrange(10)) if char == "#" else char for char in pattern)


class Command(BaseCommand):
    """ES: Orquesta la siembra sintética con protección de entorno e idempotencia.

    EN: Orchestrates synthetic seeding with environment protection and idempotency.
    """

    help = "Pobla un DEMO/LAB local con datos sintéticos coherentes para BI."

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.rng = random.Random()
        self.faker = SyntheticIdentityFactory()
        self.batches: dict[type, list] = {}
        self.synthetic_counts: dict[str, int] = {}
        self._committed_vehicle_ids: set[int] = set()
        self._sale_stamps: dict[int, datetime] = {}

    def add_arguments(self, parser):
        parser.add_argument("--scale", choices=sorted(SCALE_TARGETS), default="medium")
        parser.add_argument("--seed", type=int, default=20261201)
        parser.add_argument("--months", type=int, default=18)
        parser.add_argument(
            "--allow-local-qa",
            action="store_true",
            help=(
                "Autoriza de forma explícita la inserción aditiva en PostgreSQL local-qa; "
                "no habilita staging ni producción."
            ),
        )
        parser.add_argument(
            "--confirm-demo-target",
            required=True,
            help="Nombre exacto de la base autorizada; debe coincidir con la conexión activa.",
        )

    def handle(self, *args, **options):
        """ES: Valida el entorno y ejecuta todas las siembras dentro de una transacción.

        EN: Validates the environment and runs all seeding inside one transaction.
        """

        self._validate_environment(
            options["confirm_demo_target"],
            allow_local_qa=options["allow_local_qa"],
        )
        self.rng.seed(options["seed"])
        self.faker.seed_instance(options["seed"])
        self.months = max(1, min(options["months"], 36))
        self._repair_anchor = timezone.localtime(timezone.now()).replace(
            hour=0,
            minute=0,
            second=0,
            microsecond=0,
        )
        targets = SCALE_TARGETS[options["scale"]]

        with transaction.atomic():
            branches = list(Branch.objects.filter(is_active=True).order_by("pk"))
            advisors = list(commercial_users_queryset().order_by("pk"))
            if not branches or not advisors:
                raise CommandError(
                    "Ejecuta primero seed_demo_organization y crea trabajadores con permisos comerciales."
                )

            customers = self._seed_customers(branches, advisors, targets["customers"])
            vehicles = self._seed_vehicles(branches, targets["vehicles"])
            self._seed_leads(branches, advisors, vehicles, customers, targets["leads"])
            items = self._seed_inventory(branches, targets["parts"], targets["movements"])
            self._seed_sales(
                branches, advisors, customers, vehicles, items,
                targets["quotes"], targets["reservations"], targets["sales"], targets["payments"],
            )
            self._seed_appointments(branches, advisors, customers, vehicles, targets["appointments"])
            self._backdate()

        self.stdout.write(self.style.SUCCESS("Datos sintéticos R14 listos:"))
        for label, count in self._counts().items():
            self.stdout.write(f"  {label}: {count}")

    def _validate_environment(self, confirmed_name: str, *, allow_local_qa: bool = False) -> None:
        """ES: Impide la ejecución fuera de DEMO/LAB o del PostgreSQL QA local confirmado.

        EN: Prevents execution outside DEMO/LAB or the confirmed local QA PostgreSQL database.
        """

        environment = str(getattr(settings, "VINOVA_ENVIRONMENT", "")).strip().lower()
        if environment not in {"demo", "lab", "local-qa"}:
            raise CommandError(
                f"Entorno '{environment}' no autorizado; se requiere DEMO, LAB o local-qa explícito."
            )
        if getattr(settings, "VINOVA_MODULE_SRI_ENABLED", False):
            raise CommandError("El generador exige VINOVA_MODULE_SRI_ENABLED=False.")

        db = connection.settings_dict
        name = str(db.get("NAME") or "")
        host = str(db.get("HOST") or "").strip().lower()
        if confirmed_name != name or not name:
            raise CommandError("El valor de --confirm-demo-target debe coincidir exactamente con el NAME de la base activa.")
        lowered = f"{name} {host}".lower()
        if any(token in lowered for token in ("prod", "production", "produccion", "live")):
            raise CommandError("La base activa parece productiva; siembra cancelada.")
        if environment == "local-qa":
            if not allow_local_qa:
                raise CommandError(
                    "local-qa exige la confirmación explícita --allow-local-qa; siembra cancelada."
                )
            if not settings.DEBUG:
                raise CommandError("local-qa exige DEBUG=True; siembra cancelada.")
            if connection.vendor != "postgresql":
                raise CommandError("local-qa sólo admite PostgreSQL; siembra cancelada.")
            if host not in {"db", "localhost", "127.0.0.1", "::1"}:
                raise CommandError("local-qa exige un host PostgreSQL local autorizado; siembra cancelada.")
        # ES: Las bases SQLite en memoria usadas por pytest son efímeras y no pueden ser productivas.
        # EN: In-memory SQLite databases used by pytest are ephemeral and cannot be production data.
        ephemeral_sqlite = ":memory:" in name.lower() or "memorydb" in name.lower()
        if db.get("ENGINE", "").endswith("sqlite3") and not any(
            token in name.lower() for token in ("demo", "test", "lab")
        ) and not ephemeral_sqlite:
            raise CommandError("La base SQLite no está identificada como DEMO/LAB; siembra cancelada.")

    def _stamp(self, instance, stamp=None) -> None:
        """ES: Asocia cada registro con una fecha distribuida en los últimos meses.

        EN: Assigns each record a date distributed across the recent months.
        """

        stamp = stamp or timezone.now() - timedelta(
            days=self.rng.randrange(0, self.months * 30),
            hours=self.rng.randrange(0, 24),
            minutes=self.rng.randrange(0, 60),
        )
        instance.created_at = stamp
        instance.updated_at = stamp
        self.batches.setdefault(type(instance), []).append(instance)
        return stamp

    def _backdate(self) -> None:
        """ES: Persiste las fechas sintéticas sin alterar los estados ya validados.

        EN: Persists synthetic dates without altering already validated states.
        """

        for model, instances in self.batches.items():
            fields = ["created_at", "updated_at"]
            if model is SaleRecord:
                fields.append("closed_at")
            if model is Lead:
                fields.append("closed_at")
            if model is SalePayment:
                fields.append("paid_at")
            model.objects.bulk_update(instances, fields, batch_size=400)

    def _money(self, value: int | float) -> Decimal:
        return Decimal(str(value)).quantize(Decimal("0.01"))

    def _cedula(self, index: int) -> str:
        """ES: Genera una cédula ecuatoriana válida y determinista para datos sintéticos.

        EN: Generates a deterministic, valid Ecuadorian identification for synthetic data.
        """

        province = PROVINCES[index % len(PROVINCES)]
        base = f"{province:02d}{index:07d}"[:9]
        total = 0
        for position, coefficient in enumerate(CEDULA_COEFFICIENTS):
            product = int(base[position]) * coefficient
            total += product - 9 if product >= 10 else product
        verifier = (10 - total % 10) % 10
        return f"{base}{verifier}"

    def _get_or_create_marked(
        self,
        model,
        key: dict,
        defaults: dict,
        marker_field: str,
        marker_value: str = MARKER,
    ):
        """ES: Reutiliza registros sintéticos y rechaza colisiones con datos reales.

        EN: Reuses synthetic records and rejects collisions with real data.
        """

        existing = model.objects.filter(**key).first()
        if existing is not None:
            if marker_value not in (getattr(existing, marker_field) or ""):
                raise CommandError(f"Identificador {key} pertenece a un registro no sintético; siembra cancelada.")
            return existing, False
        instance = model(**{**key, **defaults})
        instance.full_clean()
        instance.save()
        return instance, True

    def _advisor_for_branch(self, advisors, branch, index):
        candidates = [
            advisor
            for advisor in advisors
            if has_commercial_assignment(advisor, branch=branch)
        ]
        if not candidates:
            raise CommandError(
                f"No existe un asesor comercial activo para la sucursal {branch.name}."
            )
        return candidates[index % len(candidates)]

    def _seed_customers(self, branches, advisors, total):
        customers = []
        statuses = [Customer.Status.ACTIVE, Customer.Status.PROSPECT, Customer.Status.VIP, Customer.Status.INACTIVE]
        sources = ["Web", "Sala de ventas", "Referido", "WhatsApp", "Feria"]
        for index in range(total):
            first_name = self.faker.first_name()
            last_name = self.faker.last_name()
            city, province = CITIES[index % len(CITIES)]
            phone = self.faker.numerify("09########")
            assigned_branch = branches[index % len(branches)]
            assigned_advisor = self._advisor_for_branch(advisors, assigned_branch, index)
            key = {"identification_number": self._cedula(index + 1)}
            defaults = {
                "customer_type": Customer.CustomerType.NATURAL,
                "identification_type": Customer.IdentificationType.CEDULA,
                "first_name": first_name,
                "last_name": last_name,
                "email": f"sintetico.cliente{index + 1:04d}@example.test",
                "phone": phone,
                "whatsapp": phone,
                "city": city,
                "province": province,
                "preferred_contact_method": Customer.ContactMethod.WHATSAPP,
                "source": sources[index % len(sources)],
                "status": statuses[index % len(statuses)],
                "assigned_branch": assigned_branch,
                "assigned_advisor": assigned_advisor,
                "created_by": assigned_advisor,
                "internal_notes": f"{MARKER} · cliente sintético para BI",
            }
            customer, created = self._get_or_create_marked(Customer, key, defaults, "internal_notes")
            if created:
                self._stamp(customer)
            elif customer.assigned_advisor_id != defaults["assigned_advisor"].pk:
                # ES: Corrige sólo la asignación sintética, de forma determinista.
                # EN: Repairs only the synthetic assignment, deterministically.
                customer.assigned_advisor = defaults["assigned_advisor"]
                customer.save(update_fields=["assigned_advisor", "updated_at"])
            customers.append(customer)
        self.synthetic_counts["clientes"] = Customer.objects.filter(internal_notes__contains=MARKER).count()
        return customers

    def _seed_vehicles(self, branches, total):
        brands = []
        for brand_name in BRAND_MODELS:
            brand, _ = VehicleBrand.objects.get_or_create(
                name=brand_name, defaults={"is_active": True}
            )
            brands.append(brand)
        models = []
        for brand in brands:
            for model_name, segment in BRAND_MODELS[brand.name]:
                model, _ = VehicleModel.objects.get_or_create(
                    brand=brand, name=model_name, defaults={"segment": segment, "is_active": True}
                )
                models.append(model)

        vehicles = []
        for index in range(total):
            model = models[index % len(models)]
            branch = branches[index % len(branches)]
            key = {"internal_code": f"SYN-VHC-{index + 1:04d}"}
            defaults = {
                "brand": model.brand,
                "model": model,
                "branch": branch,
                "year": 2021 + index % 5,
                "version": f"Versión {index % 4 + 1}",
                "vin": f"SYNVIN{index + 1:012d}",
                "plate": f"SYN{index + 1:03d}",
                "color": ("Blanco", "Gris", "Negro", "Azul")[index % 4],
                "mileage": self.rng.randrange(0, 70000),
                "price": self._money(self.rng.randrange(14000, 62000)),
                "status": Vehicle.Status.AVAILABLE,
                "short_description": "Unidad disponible para información comercial y prueba de manejo.",
                "description": "Consulta equipamiento, disponibilidad y condiciones con un asesor de la sucursal.",
                "public_slug": slugify(f"sintetico-{model.brand.name}-{model.name}-{index + 1}"),
                "published_at": timezone.now(),
                "is_featured": index % 17 == 0,
            }
            vehicle, created = self._get_or_create_marked(
                Vehicle,
                key,
                defaults,
                "internal_code",
                marker_value="SYN-VHC-",
            )
            if created:
                self._stamp(vehicle)
            elif MARKER in vehicle.short_description or vehicle.description == "Unidad sintética creada para demostración local.":
                # ES: Retira el marcador técnico únicamente del copy público de unidades sintéticas ya creadas.
                # EN: Removes the technical marker only from public copy of existing synthetic vehicles.
                vehicle.short_description = defaults["short_description"]
                vehicle.description = defaults["description"]
                vehicle.save(update_fields=["short_description", "description", "updated_at"])
            vehicles.append(vehicle)
        self.synthetic_counts["vehiculos"] = Vehicle.objects.filter(internal_code__startswith="SYN-VHC-").count()
        return vehicles

    def _seed_leads(self, branches, advisors, vehicles, customers, total):
        statuses = [item[0] for item in Lead.Status.choices]
        request_types = [item[0] for item in Lead.RequestType.choices]
        sources = [item[0] for item in Lead.Source.choices]
        priorities = [item[0] for item in Lead.Priority.choices]
        for index in range(total):
            email = f"sintetico.lead{index + 1:05d}@example.test"
            key = {"email": email}
            city, province = CITIES[index % len(CITIES)]
            vehicle = vehicles[index % len(vehicles)] if vehicles else None
            branch = vehicle.branch if vehicle else branches[index % len(branches)]
            assigned_advisor = self._advisor_for_branch(advisors, branch, index)
            status = statuses[index % len(statuses)]
            lead = Lead.objects.filter(**key).first()
            if lead is not None and MARKER not in (lead.internal_notes or ""):
                raise CommandError(f"El correo {email} pertenece a un lead real; siembra cancelada.")
            if lead is None:
                lead = Lead(
                    full_name=self.faker.name(),
                    email=email,
                    phone=self.faker.numerify("09########"),
                    whatsapp=self.faker.numerify("09########"),
                    city=city,
                    province=province,
                    request_type=request_types[index % len(request_types)],
                    status=status,
                    priority=priorities[index % len(priorities)],
                    source=sources[index % len(sources)],
                    customer=customers[index % len(customers)] if index % 5 == 0 else None,
                    vehicle=vehicle,
                    branch=branch,
                    assigned_advisor=assigned_advisor,
                    interested_brand=vehicle.brand.name if vehicle else "",
                    interested_model=vehicle.model.name if vehicle else "",
                    budget_min=self._money(self.rng.randrange(12000, 25000)),
                    budget_max=self._money(self.rng.randrange(30000, 70000)),
                    message=f"{MARKER} · interés sintético para análisis BI",
                    internal_notes=f"{MARKER} · lead sintético para BI",
                    lost_reason="Sin coincidencia con el presupuesto" if status == Lead.Status.LOST else "",
                    consent_data_processing=True,
                    created_by=assigned_advisor,
                )
                stamp = self._stamp(lead)
                lead.consent_at = stamp
                if lead.status in {Lead.Status.WON, Lead.Status.LOST}:
                    lead.closed_at = min(timezone.now(), stamp + timedelta(days=3))
                refresh_lead_score(lead, save=False)
                lead.full_clean()
                lead.save()
                if vehicle:
                    VehicleInteraction.objects.create(
                        event_type=VehicleInteraction.EventType.LEAD_SUBMITTED,
                        vehicle=vehicle,
                        lead=lead,
                        branch=branch,
                        city=city,
                        province=province,
                        metadata={"source": MARKER},
                    )
            else:
                expected_advisor = assigned_advisor
                if lead.assigned_advisor_id != expected_advisor.pk:
                    lead.assigned_advisor = expected_advisor
                    lead.save(update_fields=["assigned_advisor", "updated_at"])
        self.synthetic_counts["leads"] = Lead.objects.filter(internal_notes__contains=MARKER).count()

    def _seed_inventory(self, branches, total_parts, total_movements):
        categories = {}
        for name in ("Aceites y lubricantes", "Filtros", "Repuestos", "Accesorios", "Servicios"):
            slug = slugify(name)
            category = InventoryCategory.objects.filter(slug=slug).first()
            if category is None:
                category = InventoryCategory(name=name, slug=slug, description=f"{MARKER} · categoría sintética", is_active=True)
                category.full_clean()
                category.save()
            categories[name] = category

        items = []
        category_names = list(categories)
        for index in range(total_parts):
            base_name, base_price = PART_CATALOG[index % len(PART_CATALOG)]
            name = f"{base_name} · línea {index // len(PART_CATALOG) + 1}"
            key = {"sku": f"SYN-PART-{index + 1:04d}"}
            defaults = {
                "name": name,
                "item_type": InventoryItem.ItemType.SERVICE if index % 11 == 10 else InventoryItem.ItemType.SPARE_PART,
                "category": categories[category_names[index % len(category_names)]],
                "unit": "servicio" if index % 11 == 10 else "unidad",
                "price": self._money(base_price * self.rng.uniform(0.9, 1.3)),
                "cost": self._money(base_price * self.rng.uniform(0.45, 0.7)),
                "status": InventoryItem.Status.ACTIVE,
                "track_stock": index % 11 != 10,
                "description": f"{MARKER} · repuesto sintético para BI",
            }
            item, created = self._get_or_create_marked(InventoryItem, key, defaults, "description")
            if created:
                self._stamp(item)
            items.append(item)
        self.synthetic_counts["repuestos"] = len(items)

        tracked = [item for item in items if item.track_stock]
        # ES: El objetivo es el total de movimientos sintéticos, no sólo los creados en esta ejecución.
        # EN: The target is the total synthetic movements, not only those created in this run.
        created_movements = StockMovement.objects.filter(reason__contains=MARKER).count()
        for item in tracked:
            for branch in branches[:2]:
                reference = f"SYN-R14-IN-{item.sku}-{branch.pk}"
                if StockMovement.objects.filter(reference=reference).exists():
                    continue
                movement = record_stock_movement(
                    actor=None,
                    item=item,
                    branch=branch,
                    movement_type=StockMovement.MovementType.IN,
                    quantity=Decimal(self.rng.randrange(20, 90)),
                    reference=reference,
                    reason=f"{MARKER} · carga inicial sintética",
                )
                self._stamp(movement)
                created_movements += 1

        index = 0
        while created_movements < total_movements and tracked:
            item = tracked[index % len(tracked)]
            branch = branches[index % len(branches)]
            reference = f"SYN-R14-MOV-{index + 1:05d}"
            index += 1
            if StockMovement.objects.filter(reference=reference).exists():
                continue
            stock = BranchStock.objects.filter(item=item, branch=branch).first()
            if stock is None:
                movement_type = StockMovement.MovementType.IN
                quantity = Decimal(self.rng.randrange(2, 15))
            elif stock.quantity - stock.reserved_quantity >= 5 and index % 3 == 0:
                movement_type = StockMovement.MovementType.OUT
                quantity = Decimal(self.rng.randrange(1, min(5, int(stock.quantity - stock.reserved_quantity)) + 1))
            elif index % 5 == 0:
                movement_type = StockMovement.MovementType.ADJUST
                quantity = Decimal(max(1, int(stock.quantity - stock.reserved_quantity)))
            else:
                movement_type = StockMovement.MovementType.IN
                quantity = Decimal(self.rng.randrange(2, 15))
            movement = record_stock_movement(
                actor=None,
                item=item,
                branch=branch,
                movement_type=movement_type,
                quantity=quantity,
                reference=reference,
                reason=f"{MARKER} · movimiento sintético de inventario",
            )
            self._stamp(movement)
            created_movements += 1
        self.synthetic_counts["movimientos_inventario"] = StockMovement.objects.filter(reason__contains=MARKER).count()
        return items

    def _create_operation(self, number_prefix, index, kind, customers, branches, advisors, vehicles):
        number = f"{number_prefix}-SYN-{index + 1:04d}"
        existing = SaleRecord.objects.filter(number=number).first()
        if existing is not None:
            if MARKER not in (existing.internal_notes or ""):
                raise CommandError(f"La operación {number} existe y no es sintética; siembra cancelada.")
            expected_advisor = self._advisor_for_branch(advisors, existing.branch, index)
            if existing.advisor_id != expected_advisor.pk:
                existing.advisor = expected_advisor
                existing.save(update_fields=["advisor", "updated_at"])
            if existing.vehicle_id is None and kind != SaleRecord.Kind.QUOTE:
                candidate = next(
                    (
                        vehicle for vehicle in vehicles
                        if vehicle.branch_id == existing.branch_id
                        and vehicle.status == Vehicle.Status.AVAILABLE
                        and vehicle.pk not in self._committed_vehicle_ids
                    ),
                    None,
                )
                if candidate is not None:
                    # ES: Repara sólo operaciones marcadas al ampliar una siembra previa con más unidades.
                    # EN: Repairs marked operations only when scaling a prior seed with more vehicles.
                    candidate.status = (
                        Vehicle.Status.RESERVED
                        if kind == SaleRecord.Kind.RESERVATION
                        else Vehicle.Status.SOLD
                    )
                    candidate.save(update_fields=["status", "updated_at"])
                    existing.vehicle = candidate
                    existing.save(update_fields=["vehicle", "updated_at"])
            if existing.vehicle_id and kind != SaleRecord.Kind.QUOTE:
                self._committed_vehicle_ids.add(existing.vehicle_id)
            if existing.status == SaleRecord.Status.SOLD:
                repaired_created_at = self._repair_anchor - timedelta(
                    days=((index // 2) * 17) % (self.months * 30),
                    hours=(index * 7) % 24,
                )
                if existing.created_at != repaired_created_at:
                    SaleRecord.objects.filter(pk=existing.pk).update(
                        created_at=repaired_created_at,
                        updated_at=repaired_created_at,
                    )
                    existing.created_at = repaired_created_at
                    existing.updated_at = repaired_created_at
                corrected_closed_at = min(timezone.now(), existing.created_at + timedelta(days=2))
                if existing.closed_at != corrected_closed_at:
                    existing.closed_at = corrected_closed_at
                    SaleRecord.objects.filter(pk=existing.pk).update(closed_at=corrected_closed_at)
                history_stamp = min(existing.created_at + timedelta(hours=1), corrected_closed_at)
                existing.status_history.update(
                    created_at=history_stamp,
                    updated_at=history_stamp,
                )
            self._sale_stamps[existing.pk] = existing.created_at
            return existing, False

        customer = customers[index % len(customers)]
        branch = customer.assigned_branch or branches[index % len(branches)]
        assigned_advisor = self._advisor_for_branch(advisors, branch, index)
        # ES: Las cotizaciones no comprometen unidades; reservas y ventas usan cada vehículo una sola vez.
        # EN: Quotes do not commit units; reservations and sales use each vehicle only once.
        candidates = [
            candidate for candidate in vehicles
            if candidate.branch_id == branch.pk
            and candidate.status == Vehicle.Status.AVAILABLE
            and (kind == SaleRecord.Kind.QUOTE or candidate.pk not in self._committed_vehicle_ids)
        ]
        vehicle = candidates[index % len(candidates)] if candidates else None
        price = vehicle.price if vehicle else self._money(self.rng.randrange(12000, 60000))
        stamp = (
            self._repair_anchor - timedelta(
                days=((index // 2) * 17) % (self.months * 30),
                hours=(index * 7) % 24,
            )
            if kind == SaleRecord.Kind.SALE
            else timezone.now() - timedelta(days=self.rng.randrange(0, self.months * 30))
        )
        sale = create_sale_from_data(
            actor=None,
            validated_data={
                "kind": kind,
                "customer": customer,
                "branch": branch,
                "advisor": assigned_advisor,
                "vehicle": vehicle,
                "source": [item[0] for item in SaleRecord.Source.choices][index % 7],
                "vehicle_price": price,
                "vehicle_discount": self._money(self.rng.randrange(0, 5) * 250),
                "valid_until": (stamp + timedelta(days=20)).date(),
                "reserved_until": timezone.now() + timedelta(days=7),
                "notes": f"{MARKER} · operación sintética para BI",
                "internal_notes": f"{MARKER} · operación sintética para BI",
            },
            history_note=f"{MARKER} · creación sintética",
        )
        sale.number = number
        sale.save(update_fields=["number", "updated_at"])
        if vehicle and kind != SaleRecord.Kind.QUOTE:
            self._committed_vehicle_ids.add(vehicle.pk)
        self._stamp(sale, stamp)
        self._sale_stamps[sale.pk] = stamp
        return sale, True

    def _seed_sales(self, branches, advisors, customers, vehicles, items, quote_total, reservation_total, sale_total, payment_total):
        tracked_items = [item for item in items if item.track_stock]
        for group, (prefix, kind, total) in enumerate(
            (
                ("COT", SaleRecord.Kind.QUOTE, quote_total),
                ("RES", SaleRecord.Kind.RESERVATION, reservation_total),
                ("VEN", SaleRecord.Kind.SALE, sale_total),
            )
        ):
            for index in range(total):
                sale, created = self._create_operation(
                    f"{prefix}{group}", index, kind, customers, branches, advisors, vehicles
                )
                if not created:
                    continue
                if tracked_items and index % 3 == 0:
                    quantity = Decimal(self.rng.randrange(1, 3))
                    stocked_items = []
                    for candidate in tracked_items:
                        stock = BranchStock.objects.filter(item=candidate, branch=sale.branch).first()
                        available = (stock.quantity if stock else Decimal("0")) - (
                            stock.reserved_quantity if stock else Decimal("0")
                        )
                        if available >= quantity:
                            stocked_items.append(candidate)
                    if stocked_items:
                        item = stocked_items[index % len(stocked_items)]
                        line = sale.lines.create(
                            item=item,
                            description=item.name,
                            quantity=quantity,
                            unit_price=item.price,
                            discount_amount=Decimal("0.00"),
                        )
                        line.calculate_totals()
                        line.save()
                if kind == SaleRecord.Kind.SALE:
                    synthetic_created_at = sale.created_at
                    confirm_sale(actor=None, sale=sale, note=f"{MARKER} · cierre sintético")
                    sale.refresh_from_db()
                    # ES: El servicio bloquea y recarga otra instancia; restauramos la fecha sintética en el lote.
                    # EN: The service locks and reloads another instance; restore the synthetic date in the batch.
                    sale.created_at = synthetic_created_at
                    sale.updated_at = synthetic_created_at
                    sale.closed_at = min(timezone.now(), synthetic_created_at + timedelta(days=2))
                history_stamp = sale.created_at + timedelta(hours=1)
                for history in sale.status_history.all():
                    self._stamp(history, min(history_stamp, sale.closed_at or history_stamp))
                recalculate_sale_totals(sale)

        sold_sales = list(
            SaleRecord.objects.filter(
                internal_notes__contains=MARKER,
                status=SaleRecord.Status.SOLD,
            ).order_by("pk")
        )
        created_payments = 0
        for index in range(payment_total):
            sale = sold_sales[index % len(sold_sales)] if sold_sales else None
            if sale is None:
                break
            reference = f"SYN-PAG-{index + 1:04d}"
            existing_payment = SalePayment.objects.filter(reference=reference).first()
            if existing_payment is not None:
                if MARKER not in (existing_payment.notes or ""):
                    raise CommandError(f"El pago {reference} no es sintético; siembra cancelada.")
                corrected_paid_at = self._sale_stamps.get(sale.pk, sale.created_at) + timedelta(days=1)
                if existing_payment.paid_at != corrected_paid_at:
                    existing_payment.paid_at = corrected_paid_at
                    existing_payment.created_at = corrected_paid_at
                    existing_payment.updated_at = corrected_paid_at
                    existing_payment.save(update_fields=["paid_at", "updated_at"])
                    SalePayment.objects.filter(pk=existing_payment.pk).update(
                        created_at=corrected_paid_at,
                        updated_at=corrected_paid_at,
                    )
                continue
            sale.refresh_from_db()
            if sale.balance_due <= 0:
                continue
            amount = min(
                sale.balance_due,
                (sale.total / Decimal(self.rng.choice((2, 3, 4)))).quantize(Decimal("0.01")),
            )
            payment = SalePayment(
                sale=sale,
                method=[item[0] for item in SalePayment.Method.choices][index % 7],
                status=SalePayment.Status.CONFIRMED,
                amount=amount,
                reference=reference,
                paid_at=self._sale_stamps.get(sale.pk, sale.created_at) + timedelta(days=1),
                notes=f"{MARKER} · pago interno sintético",
            )
            payment.full_clean()
            payment.save()
            self._stamp(payment, payment.paid_at)
            recalculate_sale_totals(sale)
            created_payments += 1
        self.synthetic_counts["cotizaciones"] = SaleRecord.objects.filter(number__startswith="COT", internal_notes__contains=MARKER).count()
        self.synthetic_counts["reservas"] = SaleRecord.objects.filter(number__startswith="RES", internal_notes__contains=MARKER).count()
        self.synthetic_counts["ventas_confirmadas"] = SaleRecord.objects.filter(number__startswith="VEN", internal_notes__contains=MARKER).count()
        self.synthetic_counts["pagos_internos"] = SalePayment.objects.filter(reference__startswith="SYN-PAG-").count()

    def _seed_appointments(self, branches, advisors, customers, vehicles, total):
        types = []
        for code, name, duration, requires_vehicle in APPOINTMENT_TYPES:
            appointment_type, _ = AppointmentType.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "description": f"{MARKER} · tipo sintético",
                    "duration_minutes": duration,
                    "default_capacity": 4,
                    "requires_vehicle": requires_vehicle,
                },
            )
            types.append(appointment_type)
        statuses = [item[0] for item in AppointmentRequest.Status.choices]
        sources = [item[0] for item in AppointmentRequest.Source.choices]
        for index in range(total):
            public_id = uuid.uuid5(uuid.NAMESPACE_URL, f"vinova-r14-appointment-{index + 1}")
            existing = AppointmentRequest.objects.filter(public_id=public_id).first()
            if existing is not None:
                if MARKER not in (existing.customer_notes or ""):
                    raise CommandError("Una cita con identificador sintético pertenece a datos reales; siembra cancelada.")
                continue
            customer = customers[index % len(customers)]
            branch = customer.assigned_branch or branches[index % len(branches)]
            appointment_type = types[index % len(types)]
            vehicle = None
            if appointment_type.requires_vehicle:
                vehicle = next(
                    (candidate for candidate in vehicles if candidate.branch_id == branch.pk),
                    None,
                )
            stamp = timezone.now() - timedelta(days=self.rng.randrange(0, self.months * 30))
            start = stamp + timedelta(days=self.rng.randrange(1, 20), hours=9 + index % 7)
            status = statuses[index % len(statuses)]
            request = AppointmentRequest(
                public_id=public_id,
                customer=customer,
                requested_by=advisors[index % len(advisors)],
                appointment_type=appointment_type,
                branch=branch,
                province=customer.province,
                city=customer.city,
                vehicle=vehicle,
                assigned_staff=advisors[index % len(advisors)],
                status=status,
                source=sources[index % len(sources)],
                preferred_start=start,
                preferred_end=start + timedelta(minutes=appointment_type.duration_minutes),
                customer_notes=f"{MARKER} · cita sintética para BI",
            )
            if status in {AppointmentRequest.Status.CONFIRMED, AppointmentRequest.Status.COMPLETED, AppointmentRequest.Status.NO_SHOW}:
                request.confirmed_start = start
                request.confirmed_end = start + timedelta(minutes=appointment_type.duration_minutes)
                request.confirmed_at = stamp
                request.confirmed_by = advisors[index % len(advisors)]
            if status in {AppointmentRequest.Status.COMPLETED, AppointmentRequest.Status.NO_SHOW, AppointmentRequest.Status.CANCELLED, AppointmentRequest.Status.REJECTED}:
                request.closed_at = start + timedelta(hours=2)
            self._stamp(request, stamp)
            request.full_clean()
            request.save()
        self.synthetic_counts["citas"] = AppointmentRequest.objects.filter(customer_notes__contains=MARKER).count()

    def _counts(self) -> dict[str, int]:
        """ES: Recalcula los conteos finales desde la base para que la salida sea idempotente.

        EN: Recalculates final counts from the database so output stays idempotent.
        """

        return {
            "clientes": Customer.objects.filter(internal_notes__contains=MARKER).count(),
            "vehiculos": Vehicle.objects.filter(internal_code__startswith="SYN-VHC-").count(),
            "leads": Lead.objects.filter(internal_notes__contains=MARKER).count(),
            "cotizaciones": SaleRecord.objects.filter(
                number__startswith="COT", internal_notes__contains=MARKER
            ).count(),
            "reservas": SaleRecord.objects.filter(
                number__startswith="RES", internal_notes__contains=MARKER
            ).count(),
            "ventas_confirmadas": SaleRecord.objects.filter(
                number__startswith="VEN", internal_notes__contains=MARKER, status=SaleRecord.Status.SOLD
            ).count(),
            "pagos_internos": SalePayment.objects.filter(reference__startswith="SYN-PAG-").count(),
            "repuestos": InventoryItem.objects.filter(description__contains=MARKER).count(),
            "movimientos_inventario": StockMovement.objects.filter(reason__contains=MARKER).count(),
            "citas": AppointmentRequest.objects.filter(customer_notes__contains=MARKER).count(),
            "interacciones_vehiculo": VehicleInteraction.objects.filter(metadata__source=MARKER).count(),
        }
