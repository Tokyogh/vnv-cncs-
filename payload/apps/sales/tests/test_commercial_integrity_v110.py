from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.inventory.models import InventoryCategory, InventoryItem, StockMovement
from apps.inventory.services import record_stock_movement
from apps.sales.forms import SalePaymentForm
from apps.sales.models import SaleLine, SaleRecord
from apps.sales.services import add_sale_payment, confirm_sale, recalculate_sale_totals, reserve_sale
from apps.sales.tasks import expire_overdue_sales
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel


def grant_sales_role(*, user, branch, codes=("sales.quote", "sales.reserve", "sales.sell")):
    permissions = []
    for code in codes:
        permission, _ = PermissionCode.objects.get_or_create(
            code=code,
            defaults={"module": "sales", "name": code},
        )
        permissions.append(permission)
    role = Role.objects.create(
        code=f"sales-{user.username}-{branch.code.lower()}",
        name=f"Ventas {branch.code}",
    )
    role.permissions.add(*permissions)
    UserRole.objects.create(user=user, role=role, branch=branch)


def build_branch(*, suffix: str) -> Branch:
    company = Company.objects.create(
        legal_name=f"Comercial {suffix} S.A.",
        commercial_name=f"Comercial {suffix}",
        ruc=f"1790000000{suffix.zfill(3)}",
    )
    return Branch.objects.create(
        company=company,
        name=f"Sucursal {suffix}",
        code=f"B-{suffix}",
        branch_type=Branch.BranchType.DEALERSHIP,
        city="Quito",
    )


def build_customer(*, branch: Branch, suffix: str) -> Customer:
    return Customer.objects.create(
        first_name="Cliente",
        last_name=suffix,
        identification_number=f"0912345{suffix.zfill(3)}",
        assigned_branch=branch,
    )


def build_vehicle(*, branch: Branch, suffix: str) -> Vehicle:
    brand, _ = VehicleBrand.objects.get_or_create(name="VINOVA TEST")
    model, _ = VehicleModel.objects.get_or_create(brand=brand, name="Integrity")
    return Vehicle.objects.create(
        brand=brand,
        model=model,
        branch=branch,
        year=2026,
        version=suffix,
        vin=f"VIN-INTEGRITY-{suffix}",
        public_slug=f"vinova-integrity-{suffix.lower()}",
        status=Vehicle.Status.AVAILABLE,
        price=Decimal("25000.00"),
    )


def build_quote(*, branch: Branch, customer: Customer, vehicle: Vehicle | None, number: str) -> SaleRecord:
    sale = SaleRecord.objects.create(
        number=number,
        kind=SaleRecord.Kind.QUOTE,
        status=SaleRecord.Status.QUOTED,
        customer=customer,
        branch=branch,
        vehicle=vehicle,
        vehicle_price=vehicle.price if vehicle else Decimal("0.00"),
        valid_until=timezone.localdate() + timedelta(days=7),
    )
    recalculate_sale_totals(sale)
    return sale


@pytest.mark.django_db
def test_second_operation_cannot_reserve_same_vehicle(django_user_model):
    branch = build_branch(suffix="101")
    user = django_user_model.objects.create_user(
        username="reserve101",
        email="reserve101@example.com",
        password="x",
    )
    grant_sales_role(user=user, branch=branch)
    customer = build_customer(branch=branch, suffix="101")
    vehicle = build_vehicle(branch=branch, suffix="101")
    first = build_quote(branch=branch, customer=customer, vehicle=vehicle, number="COT-LOCK-001")
    second = build_quote(branch=branch, customer=customer, vehicle=vehicle, number="COT-LOCK-002")

    reserve_sale(
        actor=user,
        sale=first,
        reserved_until=timezone.now() + timedelta(days=1),
        note="Primera reserva",
    )

    with pytest.raises(ValidationError, match="ya está comprometida"):
        reserve_sale(
            actor=user,
            sale=second,
            reserved_until=timezone.now() + timedelta(days=1),
            note="Reserva duplicada",
        )

    second.refresh_from_db()
    vehicle.refresh_from_db()
    assert second.status == SaleRecord.Status.QUOTED
    assert vehicle.status == Vehicle.Status.RESERVED


@pytest.mark.django_db
def test_database_constraint_rejects_two_active_commitments_for_one_vehicle():
    branch = build_branch(suffix="102")
    customer = build_customer(branch=branch, suffix="102")
    vehicle = build_vehicle(branch=branch, suffix="102")
    SaleRecord.objects.create(
        number="RES-DB-001",
        kind=SaleRecord.Kind.RESERVATION,
        status=SaleRecord.Status.RESERVED,
        customer=customer,
        branch=branch,
        vehicle=vehicle,
        reserved_until=timezone.now() + timedelta(days=1),
    )

    with pytest.raises(IntegrityError), transaction.atomic():
        SaleRecord.objects.create(
            number="VEN-DB-002",
            kind=SaleRecord.Kind.SALE,
            status=SaleRecord.Status.SOLD,
            customer=customer,
            branch=branch,
            vehicle=vehicle,
        )


@pytest.mark.django_db
def test_reservation_requires_future_expiry(django_user_model):
    branch = build_branch(suffix="103")
    user = django_user_model.objects.create_user(
        username="reserve103",
        email="reserve103@example.com",
        password="x",
    )
    grant_sales_role(user=user, branch=branch)
    customer = build_customer(branch=branch, suffix="103")
    vehicle = build_vehicle(branch=branch, suffix="103")
    sale = build_quote(branch=branch, customer=customer, vehicle=vehicle, number="COT-EXP-001")

    with pytest.raises(ValidationError, match="fecha de vencimiento"):
        reserve_sale(actor=user, sale=sale, reserved_until=None)
    with pytest.raises(ValidationError, match="fecha futura"):
        reserve_sale(actor=user, sale=sale, reserved_until=timezone.now() - timedelta(minutes=1))


@pytest.mark.django_db
def test_expiry_task_releases_vehicle_and_closes_reservation():
    branch = build_branch(suffix="104")
    customer = build_customer(branch=branch, suffix="104")
    vehicle = build_vehicle(branch=branch, suffix="104")
    vehicle.status = Vehicle.Status.RESERVED
    vehicle.save(update_fields=["status", "updated_at"])
    sale = SaleRecord.objects.create(
        number="RES-EXPIRED-001",
        kind=SaleRecord.Kind.RESERVATION,
        status=SaleRecord.Status.RESERVED,
        customer=customer,
        branch=branch,
        vehicle=vehicle,
        reserved_until=timezone.now() - timedelta(minutes=5),
    )

    result = expire_overdue_sales(batch_size=20)

    sale.refresh_from_db()
    vehicle.refresh_from_db()
    assert result["expired"] == 1
    assert sale.status == SaleRecord.Status.EXPIRED
    assert vehicle.status == Vehicle.Status.AVAILABLE
    assert sale.status_history.filter(new_status=SaleRecord.Status.EXPIRED).exists()


@pytest.mark.django_db
def test_branch_scoping_applies_to_html_and_api(client, django_user_model):
    branch_a = build_branch(suffix="105")
    branch_b = build_branch(suffix="106")
    user = django_user_model.objects.create_user(
        username="scoped105",
        email="scoped105@example.com",
        password="x",
    )
    grant_sales_role(user=user, branch=branch_a, codes=("sales.quote",))
    sale_a = build_quote(
        branch=branch_a,
        customer=build_customer(branch=branch_a, suffix="105"),
        vehicle=None,
        number="COT-SCOPE-A",
    )
    sale_b = build_quote(
        branch=branch_b,
        customer=build_customer(branch=branch_b, suffix="106"),
        vehicle=None,
        number="COT-SCOPE-B",
    )
    client.force_login(user)

    html = client.get("/dashboard/sales/")
    assert html.status_code == 200
    assert sale_a.number.encode() in html.content
    assert sale_b.number.encode() not in html.content
    assert client.get(f"/dashboard/sales/{sale_b.pk}/").status_code == 404

    api = client.get("/api/sales/")
    assert api.status_code == 200
    payload = api.json()
    rows = payload.get("results", payload) if isinstance(payload, dict) else payload
    numbers = {row["number"] for row in rows}
    assert sale_a.number in numbers
    assert sale_b.number not in numbers
    assert client.get(f"/api/sales/{sale_b.pk}/").status_code == 404


@pytest.mark.django_db
def test_sales_api_disables_direct_update_and_delete(client, django_user_model):
    branch = build_branch(suffix="107")
    user = django_user_model.objects.create_user(
        username="api107",
        email="api107@example.com",
        password="x",
    )
    grant_sales_role(user=user, branch=branch)
    sale = build_quote(
        branch=branch,
        customer=build_customer(branch=branch, suffix="107"),
        vehicle=None,
        number="COT-API-LOCK",
    )
    client.force_login(user)

    assert client.patch(
        f"/api/sales/{sale.pk}/",
        data={"notes": "Bypass"},
        content_type="application/json",
    ).status_code == 405
    assert client.delete(f"/api/sales/{sale.pk}/").status_code == 405


@pytest.mark.django_db
def test_confirmed_payment_cannot_exceed_sale_balance(django_user_model):
    branch = build_branch(suffix="108")
    user = django_user_model.objects.create_user(
        username="payment108",
        email="payment108@example.com",
        password="x",
    )
    grant_sales_role(user=user, branch=branch)
    sale = build_quote(
        branch=branch,
        customer=build_customer(branch=branch, suffix="108"),
        vehicle=build_vehicle(branch=branch, suffix="108"),
        number="COT-PAYMENT-LOCK",
    )
    form = SalePaymentForm(
        data={
            "method": "transfer",
            "status": "confirmed",
            "amount": str(sale.balance_due + Decimal("0.01")),
            "reference": "TEST-OVERPAYMENT",
            "paid_at": timezone.localtime().strftime("%Y-%m-%dT%H:%M"),
            "notes": "Debe rechazarse",
        }
    )
    assert form.is_valid(), form.errors

    with pytest.raises(ValidationError, match="supera el saldo"):
        add_sale_payment(actor=user, sale=sale, form=form)


@pytest.mark.django_db
def test_confirm_sale_respects_stock_reserved_by_other_operations(django_user_model):
    branch = build_branch(suffix="109")
    user = django_user_model.objects.create_user(
        username="stock109",
        email="stock109@example.com",
        password="x",
    )
    grant_sales_role(user=user, branch=branch)
    customer = build_customer(branch=branch, suffix="109")
    category = InventoryCategory.objects.create(name="Accesorios 109", slug="accessories-109")
    item = InventoryItem.objects.create(
        category=category,
        name="Kit 109",
        sku="KIT-109",
        item_type=InventoryItem.ItemType.ACCESSORY,
        price=Decimal("10.00"),
    )
    record_stock_movement(
        actor=user,
        item=item,
        branch=branch,
        movement_type=StockMovement.MovementType.IN,
        quantity=Decimal("5.00"),
        reference="TEST-STOCK-109",
    )

    first = build_quote(branch=branch, customer=customer, vehicle=None, number="COT-STOCK-109-A")
    first_line = SaleLine.objects.create(
        sale=first,
        item=item,
        description=item.name,
        quantity=Decimal("4.00"),
        unit_price=item.price,
    )
    first_line.calculate_totals()
    first_line.save()
    recalculate_sale_totals(first)
    reserve_sale(
        actor=user,
        sale=first,
        reserved_until=timezone.now() + timedelta(days=1),
    )

    second = build_quote(branch=branch, customer=customer, vehicle=None, number="COT-STOCK-109-B")
    second_line = SaleLine.objects.create(
        sale=second,
        item=item,
        description=item.name,
        quantity=Decimal("2.00"),
        unit_price=item.price,
    )
    second_line.calculate_totals()
    second_line.save()
    recalculate_sale_totals(second)

    with pytest.raises(ValidationError, match="Stock insuficiente"):
        confirm_sale(actor=user, sale=second)

@pytest.mark.django_db
def test_expired_or_future_role_assignments_do_not_grant_sales_access(django_user_model):
    branch = build_branch(suffix="110")
    permission = PermissionCode.objects.create(
        code="sales.quote",
        module="sales",
        name="Cotizar",
    )
    role = Role.objects.create(code="timed-sales-110", name="Rol temporal 110")
    role.permissions.add(permission)
    expired_user = django_user_model.objects.create_user(
        username="expired110",
        email="expired110@example.com",
        password="x",
    )
    future_user = django_user_model.objects.create_user(
        username="future110",
        email="future110@example.com",
        password="x",
    )
    UserRole.objects.create(
        user=expired_user,
        role=role,
        branch=branch,
        expires_at=timezone.now() - timedelta(seconds=1),
    )
    UserRole.objects.create(
        user=future_user,
        role=role,
        branch=branch,
        starts_at=timezone.now() + timedelta(hours=1),
    )

    assert not expired_user.has_perm_code("sales.quote", branch=branch)
    assert not future_user.has_perm_code("sales.quote", branch=branch)

@pytest.mark.django_db
def test_central_sale_creation_rejects_cross_branch_customer(django_user_model):
    from apps.sales.services import create_sale_from_data

    branch_a = build_branch(suffix="111")
    branch_b = build_branch(suffix="112")
    user = django_user_model.objects.create_user(
        username="scope111",
        email="scope111@example.com",
        password="x",
    )
    grant_sales_role(user=user, branch=branch_a, codes=("sales.quote",))
    customer = build_customer(branch=branch_b, suffix="112")

    with pytest.raises(ValidationError, match="cliente está asignado a otra sucursal"):
        create_sale_from_data(
            actor=user,
            validated_data={
                "kind": SaleRecord.Kind.QUOTE,
                "customer": customer,
                "branch": branch_a,
                "valid_until": timezone.localdate() + timedelta(days=7),
            },
        )

@pytest.mark.django_db
def test_commercial_integrity_management_command_passes_on_clean_data():
    from django.core.management import call_command

    branch = build_branch(suffix="113")
    customer = build_customer(branch=branch, suffix="113")
    vehicle = build_vehicle(branch=branch, suffix="113")
    build_quote(
        branch=branch,
        customer=customer,
        vehicle=vehicle,
        number="COT-CHECK-113",
    )

    call_command("check_commercial_integrity", verbosity=0)
