"""ES: Este módulo especifica regresiones ejecutables para el dominio de ventas.

EN: This module specifies executable regressions for the sales domain.

Contexto existente / Existing context:
Regression coverage for sales operations in the sales domain.
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.inventory.models import BranchStock, InventoryCategory, InventoryItem, StockMovement
from apps.inventory.services import record_stock_movement
from apps.sales.forms import SaleRecordForm
from apps.sales.models import SaleLine, SaleRecord
from apps.sales.services import confirm_sale, create_status_history, recalculate_sale_totals, reserve_sale
from apps.vehicles.models import CustomerVehicle, Vehicle, VehicleBrand, VehicleModel


@pytest.fixture
def sales_permissions():
    perms = {}
    for code in [
        "dashboard.view",
        "sales.quote",
        "sales.reserve",
        "sales.sell",
        "customers.view",
        "vehicles.view",
        "inventory.view",
    ]:
        perms[code] = PermissionCode.objects.create(module=code.split(".")[0], code=code, name=code)
    return perms


@pytest.fixture
def sales_manager(django_user_model, sales_permissions):
    user = django_user_model.objects.create_user(
        username="salesmanager", email="salesmanager@example.com", password="x"
    )
    role = Role.objects.create(code="gerente_comercial", name="Gerente comercial")
    role.permissions.add(*sales_permissions.values())
    UserRole.objects.create(user=user, role=role)
    return user


@pytest.fixture
def branch():
    company = Company.objects.create(legal_name="Ventas Demo S.A.", commercial_name="Ventas Demo", ruc="1790000000088")
    return Branch.objects.create(
        company=company, name="Sucursal Ventas", code="SALE-001", branch_type=Branch.BranchType.DEALERSHIP, city="Quito"
    )


@pytest.fixture
def customer(branch, sales_manager):
    return Customer.objects.create(
        first_name="Carlos",
        last_name="Mendoza",
        identification_number="0912340000",
        assigned_branch=branch,
        assigned_advisor=sales_manager,
    )


@pytest.fixture
def vehicle(branch):
    brand = VehicleBrand.objects.create(name="GMC")
    model = VehicleModel.objects.create(brand=brand, name="Canyon")
    return Vehicle.objects.create(
        brand=brand,
        model=model,
        branch=branch,
        year=2023,
        version="AT4X",
        vin="VINSALE0001",
        public_slug="gmc-canyon-sale",
        status=Vehicle.Status.AVAILABLE,
        price="65000.00",
    )


@pytest.fixture
def inventory_item(branch):
    category = InventoryCategory.objects.create(name="Accesorios", slug="accesorios-sales")
    item = InventoryItem.objects.create(
        category=category,
        name="Kit alfombras",
        sku="ACC-SALE-001",
        item_type=InventoryItem.ItemType.ACCESSORY,
        price="80.00",
    )
    record_stock_movement(
        actor=None,
        item=item,
        branch=branch,
        movement_type=StockMovement.MovementType.IN,
        quantity=Decimal("5"),
        reference="TEST-STOCK",
    )
    return item


@pytest.mark.django_db
def test_internal_sales_module_requires_login(client):
    response = client.get("/dashboard/sales/")
    assert response.status_code == 302
    assert "/accounts/login/" in response.headers["Location"]


@pytest.mark.django_db
def test_common_user_cannot_access_internal_sales_module(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="clientesales", email="clientesales@example.com", password="x"
    )
    client.force_login(user)
    response = client.get("/dashboard/sales/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_sale_advisor_queryset_excludes_customer_and_inventory_only_accounts(
    sales_manager,
    sales_permissions,
    branch,
    django_user_model,
):
    portal_permission, _ = PermissionCode.objects.get_or_create(
        code="portal.access", defaults={"module": "portal", "name": "Portal"}
    )
    client_role = Role.objects.create(code="cliente", name="Cliente", level=100)
    client_role.permissions.add(portal_permission)
    inventory_role = Role.objects.create(code="bodega", name="Bodega")
    inventory_role.permissions.add(sales_permissions["inventory.view"])
    external_client = django_user_model.objects.create_user(
        username="sale-external-client",
        email="sale-external-client@example.com",
        password="x",
    )
    inventory_worker = django_user_model.objects.create_user(
        username="sale-inventory-worker",
        email="sale-inventory-worker@example.com",
        password="x",
    )
    UserRole.objects.create(user=external_client, role=client_role)
    UserRole.objects.create(user=inventory_worker, role=inventory_role, branch=branch)

    advisor_ids = set(
        SaleRecordForm(user=sales_manager).fields["advisor"].queryset.values_list("pk", flat=True)
    )

    assert sales_manager.pk in advisor_ids
    assert external_client.pk not in advisor_ids
    assert inventory_worker.pk not in advisor_ids


@pytest.mark.django_db
def test_sales_manager_can_create_quote_from_view(client, sales_manager, branch, customer, vehicle):
    client.force_login(sales_manager)
    response = client.post(
        "/dashboard/sales/new/",
        {
            "kind": SaleRecord.Kind.QUOTE,
            "customer": customer.pk,
            "branch": branch.pk,
            "advisor": sales_manager.pk,
            "vehicle": vehicle.pk,
            "source": SaleRecord.Source.SHOWROOM,
            "vehicle_price": "65000.00",
            "vehicle_discount": "500.00",
            "tax_rate": "15.00",
            "valid_until": (timezone.localdate() + timedelta(days=7)).isoformat(),
            "notes": "Cotización de prueba",
            "internal_notes": "Seguimiento comercial",
        },
    )
    sale = SaleRecord.objects.get(customer=customer)
    assert response.status_code == 302
    assert response.headers["Location"] == f"/dashboard/sales/{sale.pk}/"
    assert sale.number.startswith("COT-")
    assert sale.status == SaleRecord.Status.QUOTED
    assert sale.total == Decimal("74175.00")


@pytest.mark.django_db
def test_quick_sale_creates_customer_dossier_without_web_account(client, sales_manager, branch):
    client.force_login(sales_manager)

    response = client.post(
        "/dashboard/sales/new/",
        {
            "kind": SaleRecord.Kind.SALE,
            "customer": "",
            "branch": branch.pk,
            "advisor": sales_manager.pk,
            "vehicle": "",
            "source": SaleRecord.Source.SHOWROOM,
            "vehicle_price": "0.00",
            "vehicle_discount": "0.00",
            "tax_rate": "15.00",
            "quick_customer_type": Customer.CustomerType.NATURAL,
            "quick_identification_type": Customer.IdentificationType.CEDULA,
            "quick_identification_number": "1710034065",
            "quick_first_name": "María Elena",
            "quick_last_name": "Villacís Torres",
            "quick_email": "maria.quick@example.com",
            "quick_phone": "0991112233",
        },
    )

    created_customer = Customer.objects.get(identification_number="1710034065")
    sale = SaleRecord.objects.get(customer=created_customer)
    assert response.status_code == 302
    assert created_customer.account_id is None
    assert created_customer.assigned_branch == branch
    assert sale.vehicle_id is None


@pytest.mark.django_db
def test_quick_sale_recovers_existing_customer_by_identification(client, sales_manager, branch):
    existing = Customer.objects.create(
        first_name="Cliente",
        last_name="Existente",
        identification_type=Customer.IdentificationType.CEDULA,
        identification_number="0912345675",
        assigned_branch=branch,
    )
    client.force_login(sales_manager)

    response = client.post(
        "/dashboard/sales/new/",
        {
            "kind": SaleRecord.Kind.QUOTE,
            "customer": "",
            "branch": branch.pk,
            "advisor": sales_manager.pk,
            "vehicle": "",
            "source": SaleRecord.Source.SHOWROOM,
            "vehicle_price": "0.00",
            "vehicle_discount": "0.00",
            "tax_rate": "15.00",
            "quick_customer_type": Customer.CustomerType.NATURAL,
            "quick_identification_type": Customer.IdentificationType.CEDULA,
            "quick_identification_number": "0912345675",
        },
    )

    assert response.status_code == 302
    assert Customer.objects.filter(identification_number="0912345675").count() == 1
    assert SaleRecord.objects.filter(customer=existing).count() == 1


@pytest.mark.django_db
def test_identity_lookup_endpoint_keeps_manual_fallback_when_unconfigured(client, sales_manager):
    client.force_login(sales_manager)

    response = client.post(
        "/dashboard/customers/identity-lookup/",
        {"identification_type": "cedula", "identification_number": "1710034065"},
    )

    assert response.status_code == 200
    assert response.json()["configured"] is False


@pytest.mark.django_db
def test_reserve_sale_updates_vehicle_and_reserved_stock(sales_manager, branch, customer, vehicle, inventory_item):
    sale = SaleRecord.objects.create(
        number="COT-TEST-0001",
        kind=SaleRecord.Kind.QUOTE,
        status=SaleRecord.Status.QUOTED,
        customer=customer,
        branch=branch,
        advisor=sales_manager,
        vehicle=vehicle,
        vehicle_price=vehicle.price,
    )
    create_status_history(sale=sale, new=sale.status, actor=sales_manager)
    line = SaleLine.objects.create(
        sale=sale,
        item=inventory_item,
        description=inventory_item.name,
        quantity=Decimal("2"),
        unit_price=inventory_item.price,
    )
    line.calculate_totals()
    line.save()
    recalculate_sale_totals(sale)

    reserve_sale(actor=sales_manager, sale=sale, reserved_until=timezone.now() + timedelta(days=2), note="Reserva test")

    vehicle.refresh_from_db()
    line.refresh_from_db()
    stock = BranchStock.objects.get(item=inventory_item, branch=branch)
    sale.refresh_from_db()
    assert sale.status == SaleRecord.Status.RESERVED
    assert vehicle.status == Vehicle.Status.RESERVED
    assert stock.reserved_quantity == Decimal("2.00")
    assert line.reserved_quantity == Decimal("2.00")


@pytest.mark.django_db
def test_confirm_sale_marks_vehicle_sold_and_deducts_stock(sales_manager, branch, customer, vehicle, inventory_item):
    sale = SaleRecord.objects.create(
        number="RES-TEST-0001",
        kind=SaleRecord.Kind.RESERVATION,
        status=SaleRecord.Status.QUOTED,
        customer=customer,
        branch=branch,
        advisor=sales_manager,
        vehicle=vehicle,
        vehicle_price=vehicle.price,
    )
    line = SaleLine.objects.create(
        sale=sale,
        item=inventory_item,
        description=inventory_item.name,
        quantity=Decimal("2"),
        unit_price=inventory_item.price,
    )
    line.calculate_totals()
    line.save()
    recalculate_sale_totals(sale)
    reserve_sale(
        actor=sales_manager, sale=sale, reserved_until=timezone.now() + timedelta(days=2), note="Reserva previa"
    )

    confirm_sale(actor=sales_manager, sale=sale, note="Venta test")

    vehicle.refresh_from_db()
    line.refresh_from_db()
    sale.refresh_from_db()
    stock = BranchStock.objects.get(item=inventory_item, branch=branch)
    assert sale.status == SaleRecord.Status.SOLD
    assert vehicle.status == Vehicle.Status.SOLD
    assert stock.quantity == Decimal("3.00")
    assert stock.reserved_quantity == Decimal("0.00")
    assert line.fulfilled_quantity == Decimal("2.00")


@pytest.mark.django_db
def test_confirm_sale_rejects_vehicle_with_active_owner(sales_manager, branch, customer, vehicle):
    other_customer = Customer.objects.create(first_name="Titular", assigned_branch=branch)
    CustomerVehicle.objects.create(customer=other_customer, vehicle=vehicle)
    sale = SaleRecord.objects.create(
        number="COT-OWNER-0001",
        kind=SaleRecord.Kind.QUOTE,
        status=SaleRecord.Status.QUOTED,
        customer=customer,
        branch=branch,
        vehicle=vehicle,
        vehicle_price=vehicle.price,
    )

    with pytest.raises(ValidationError, match="titular activo"):
        confirm_sale(actor=sales_manager, sale=sale)

    vehicle.refresh_from_db()
    sale.refresh_from_db()
    assert vehicle.status == Vehicle.Status.AVAILABLE
    assert sale.status == SaleRecord.Status.QUOTED


@pytest.mark.django_db
def test_sidebar_points_to_internal_sales(client, sales_manager):
    client.force_login(sales_manager)
    response = client.get("/dashboard/", follow=True)
    assert response.status_code == 200
    assert b"/dashboard/sales/" in response.content
    assert b"Ventas <span>Pr" not in response.content



def _manual_sale_payload(branch, sales_manager, **overrides):
    payload = {
        "kind": SaleRecord.Kind.QUOTE,
        "customer": "",
        "branch": branch.pk,
        "advisor": sales_manager.pk,
        "vehicle": "",
        "source": SaleRecord.Source.SHOWROOM,
        "vehicle_price": "0.00",
        "vehicle_discount": "0.00",
        "tax_rate": "15.00",
        "quick_customer_type": Customer.CustomerType.NATURAL,
        "quick_first_name": "Ana",
        "quick_last_name": "Directa",
        "quick_phone": "0991230000",
    }
    payload.update(overrides)
    return payload


@pytest.mark.django_db
def test_manual_customer_data_without_dossier_creates_sale_instead_of_500(client, sales_manager, branch):
    # ES: Regresión: el modelo exigía customer_name_snapshot antes de que el servicio lo rellenara (ValueError → 500).
    # EN: Regression: the model required customer_name_snapshot before the service filled it (ValueError -> 500).
    client.force_login(sales_manager)
    response = client.post("/dashboard/sales/new/", _manual_sale_payload(branch, sales_manager))

    sale = SaleRecord.objects.get(customer_name_snapshot="Ana Directa")
    assert response.status_code == 302
    assert sale.customer_id is None
    assert sale.customer_phone_snapshot == "0991230000"


@pytest.mark.django_db
def test_incomplete_manual_customer_data_shows_form_error(client, sales_manager, branch):
    client.force_login(sales_manager)
    response = client.post(
        "/dashboard/sales/new/", _manual_sale_payload(branch, sales_manager, quick_first_name="", quick_last_name="")
    )

    assert response.status_code == 200
    assert "quick_first_name" in response.context["form"].errors
    assert not SaleRecord.objects.exists()


@pytest.mark.django_db
def test_customer_from_another_branch_can_buy_without_reassignment(client, sales_manager, branch):
    other_branch = Branch.objects.create(
        company=branch.company, name="Sucursal Norte", code="SALE-002", branch_type=Branch.BranchType.DEALERSHIP, city="Quito"
    )
    foreign = Customer.objects.create(first_name="Cliente", last_name="Viajero", identification_number="0912345675", assigned_branch=other_branch)
    unassigned = Customer.objects.create(first_name="Cliente", last_name="Libre", identification_number="1710034065")
    client.force_login(sales_manager)

    for buyer in (foreign, unassigned):
        response = client.post("/dashboard/sales/new/", _manual_sale_payload(branch, sales_manager, customer=buyer.pk))
        assert response.status_code == 302
        assert SaleRecord.objects.filter(customer=buyer, branch=branch).exists()
    foreign.refresh_from_db()
    unassigned.refresh_from_db()
    assert foreign.assigned_branch == other_branch
    assert unassigned.assigned_branch is None
