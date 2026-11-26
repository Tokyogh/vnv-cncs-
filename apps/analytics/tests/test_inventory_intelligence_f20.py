"""ES: Regresiones F20 de antigüedad, rotación y margen de inventario.

EN: F20 regression coverage for inventory aging, rotation, and margin.
"""

from decimal import Decimal

import pytest
from django.utils import timezone

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.analytics.market_prices import fetch_market_price
from apps.analytics.selectors import inventory_intelligence_data
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.inventory.models import BranchStock, InventoryItem, StockMovement
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel


@pytest.fixture
def intelligence_context(django_user_model):
    company = Company.objects.create(legal_name="Analytics F20 SA", commercial_name="Analytics F20", ruc="1795556667001")
    branch_a = Branch.objects.create(company=company, name="Analítica A", code="ANA-A", city="Quito")
    branch_b = Branch.objects.create(company=company, name="Analítica B", code="ANA-B", city="Cuenca")
    permission, _ = PermissionCode.objects.get_or_create(
        module="analytics", code="analytics.view", defaults={"name": "Ver analítica"}
    )
    role = Role.objects.create(code="analytics-f20", name="Analítica F20")
    role.permissions.add(permission)
    user = django_user_model.objects.create_user(username="analytics-f20", email="analytics-f20@example.com", password="x")
    UserRole.objects.create(user=user, role=role, branch=branch_a)

    item = InventoryItem.objects.create(
        name="Filtro con coste",
        sku="F20-COST",
        price=Decimal("15.00"),
        cost=Decimal("10.00"),
    )
    missing_cost = InventoryItem.objects.create(name="Repuesto sin coste", sku="F20-NOCOST", price=Decimal("20.00"))
    BranchStock.objects.create(item=item, branch=branch_a, quantity=Decimal("4.00"))
    BranchStock.objects.create(item=item, branch=branch_b, quantity=Decimal("100.00"))
    BranchStock.objects.create(item=missing_cost, branch=branch_a, quantity=Decimal("1.00"))
    StockMovement.objects.create(
        item=item,
        branch=branch_a,
        movement_type=StockMovement.MovementType.SALE,
        status=StockMovement.Status.CONFIRMED,
        quantity=Decimal("2.00"),
        confirmed_at=timezone.now(),
    )
    StockMovement.objects.create(
        item=item,
        branch=branch_b,
        movement_type=StockMovement.MovementType.SALE,
        status=StockMovement.Status.CONFIRMED,
        quantity=Decimal("50.00"),
        confirmed_at=timezone.now(),
    )
    StockMovement.objects.create(
        item=item,
        branch=branch_a,
        movement_type=StockMovement.MovementType.IN,
        quantity=Decimal("3.00"),
        confirmed_at=timezone.now(),
    )
    StockMovement.objects.create(
        item=item,
        branch=branch_a,
        movement_type=StockMovement.MovementType.OUT,
        quantity=Decimal("1.00"),
        confirmed_at=timezone.now(),
    )
    StockMovement.objects.create(
        item=item,
        branch=branch_a,
        movement_type=StockMovement.MovementType.SALE,
        status=StockMovement.Status.VOID,
        quantity=Decimal("99.00"),
        confirmed_at=timezone.now(),
    )
    StockMovement.objects.create(
        item=item,
        branch=branch_a,
        destination_branch=branch_b,
        movement_type=StockMovement.MovementType.TRANSFER,
        quantity=Decimal("1.00"),
        confirmed_at=timezone.now(),
    )
    StockMovement.objects.create(
        item=item,
        branch=branch_b,
        destination_branch=branch_a,
        movement_type=StockMovement.MovementType.TRANSFER,
        quantity=Decimal("2.00"),
        confirmed_at=timezone.now(),
    )
    brand = VehicleBrand.objects.create(name="Marca analítica")
    model = VehicleModel.objects.create(brand=brand, name="Modelo analítica")
    vehicle_a = Vehicle.objects.create(
        brand=brand,
        model=model,
        branch=branch_a,
        year=2026,
        public_slug="analytics-a",
        price=Decimal("25000.00"),
    )
    vehicle_b = Vehicle.objects.create(
        brand=brand,
        model=model,
        branch=branch_b,
        year=2026,
        public_slug="analytics-b",
        price=Decimal("30000.00"),
    )
    Vehicle.objects.filter(pk=vehicle_a.pk).update(created_at=timezone.now() - timezone.timedelta(days=120))
    Vehicle.objects.filter(pk=vehicle_b.pk).update(created_at=timezone.now() - timezone.timedelta(days=200))
    vehicle_a.refresh_from_db()
    return user, branch_a, branch_b, item, vehicle_a


@pytest.mark.django_db
def test_inventory_metrics_are_branch_scoped_and_use_recorded_cost(intelligence_context):
    user, branch_a, _branch_b, item, vehicle = intelligence_context
    today = timezone.localdate()
    data = inventory_intelligence_data(
        user,
        {"start_date": today.replace(day=1), "end_date": today, "low_rotation_days": 90},
    )
    assert data["vehicle_inventory"]["available"] == 1
    assert data["vehicle_inventory"]["low_rotation"] == 1
    assert data["vehicle_inventory"]["rows"][0]["vehicle_id"] == vehicle.pk
    assert data["vehicle_inventory"]["cost_available"] is False
    profitability = data["inventory_profitability"]
    assert profitability["missing_cost"] == 1
    assert profitability["potential_margin_total"] == Decimal("20.00")
    row = profitability["rows"][0]
    assert row["item_id"] == item.pk
    assert row["quantity"] == Decimal("4.00")
    assert row["outgoing_units"] == Decimal("3.00")
    assert row["demand_ratio"] == Decimal("0.75")
    assert row["potential_margin"] == Decimal("20.00")
    assert data["stock_flow"] == {
        "inbound": Decimal("5.00"),
        "outbound": Decimal("4.00"),
        "net_without_adjustments": Decimal("1.00"),
        "transfers_in": Decimal("2.00"),
        "transfers_out": Decimal("1.00"),
        "adjustments": 0,
        "basis": "Movimientos confirmados por fecha efectiva; el neto excluye ajustes porque registran un stock final, no una cantidad incremental.",
    }


@pytest.mark.django_db
def test_low_rotation_is_not_classified_without_explicit_threshold(intelligence_context):
    user, _branch_a, _branch_b, _item, _vehicle = intelligence_context
    data = inventory_intelligence_data(user, {})
    assert data["vehicle_inventory"]["threshold_days"] is None
    assert data["vehicle_inventory"]["low_rotation"] is None


@pytest.mark.django_db
def test_disabled_market_provider_performs_no_external_lookup(intelligence_context):
    _user, _branch_a, _branch_b, _item, vehicle = intelligence_context
    result = fetch_market_price(vehicle=vehicle)
    assert result.available is False
    assert result.provider == "disabled"
    assert result.error_code == "provider_disabled"
