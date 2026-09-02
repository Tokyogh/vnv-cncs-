from datetime import timedelta
from decimal import Decimal
from io import StringIO

import pytest
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.inventory.models import BranchStock, InventoryCategory, InventoryItem
from apps.sales.forms import SalePaymentForm
from apps.sales.models import SaleLine, SalePayment, SaleRecord
from apps.sales.services import add_sale_payment, confirm_sale, reserve_sale
from apps.sales.tasks import expire_overdue_sales
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel


def commercial_context(django_user_model):
    company = Company.objects.create(legal_name="Integridad S.A.", commercial_name="Integridad", ruc="1799999999001")
    branches = [Branch.objects.create(company=company, name=f"Sucursal {i}", code=f"INT-{i}", city="Quito") for i in (1, 2)]
    permissions = [PermissionCode.objects.create(module="sales", code=code, name=code) for code in ("sales.quote", "sales.reserve", "sales.sell")]
    role = Role.objects.create(code="integridad_comercial", name="Integridad comercial")
    role.permissions.add(*permissions)
    user = django_user_model.objects.create_user(username="integridad", email="integridad@example.com", password="x")
    UserRole.objects.create(user=user, role=role, branch=branches[0])
    customer = Customer.objects.create(first_name="Cliente", identification_number="0999000001", assigned_branch=branches[0])
    brand = VehicleBrand.objects.create(name="Marca Integridad")
    model = VehicleModel.objects.create(brand=brand, name="Modelo Integridad")
    vehicle = Vehicle.objects.create(brand=brand, model=model, branch=branches[0], year=2026, vin="VIN-INTEGRIDAD-1", public_slug="vin-integridad-1", price="100.00")
    return user, branches, customer, vehicle, role


def quote(*, number, customer, branch, vehicle=None, total=Decimal("115.00")):
    return SaleRecord.objects.create(number=number, kind=SaleRecord.Kind.QUOTE, status=SaleRecord.Status.QUOTED, customer=customer, branch=branch, vehicle=vehicle, vehicle_price=Decimal("100.00"), total=total, balance_due=total)


@pytest.mark.django_db
def test_double_reservation_and_sale_are_rejected(django_user_model):
    user, branches, customer, vehicle, _ = commercial_context(django_user_model)
    first = quote(number="COT-I-1", customer=customer, branch=branches[0], vehicle=vehicle)
    second = quote(number="COT-I-2", customer=customer, branch=branches[0], vehicle=vehicle)
    reserve_sale(actor=user, sale=first, reserved_until=timezone.now() + timedelta(hours=1))
    with pytest.raises(ValidationError):
        reserve_sale(actor=user, sale=second, reserved_until=timezone.now() + timedelta(hours=1))
    with pytest.raises(ValidationError):
        confirm_sale(actor=user, sale=second)


@pytest.mark.django_db
def test_reservation_requires_future_expiry(django_user_model):
    user, branches, customer, vehicle, _ = commercial_context(django_user_model)
    sale = quote(number="COT-I-3", customer=customer, branch=branches[0], vehicle=vehicle)
    with pytest.raises(ValidationError):
        reserve_sale(actor=user, sale=sale, reserved_until=None)
    with pytest.raises(ValidationError):
        reserve_sale(actor=user, sale=sale, reserved_until=timezone.now() - timedelta(seconds=1))


@pytest.mark.django_db(transaction=True)
def test_database_constraint_serializes_competing_commitments(django_user_model):
    _, branches, customer, vehicle, _ = commercial_context(django_user_model)
    quote(number="RES-I-1", customer=customer, branch=branches[0], vehicle=vehicle)
    SaleRecord.objects.filter(number="RES-I-1").update(status=SaleRecord.Status.RESERVED, reserved_until=timezone.now() + timedelta(hours=1))
    with pytest.raises(IntegrityError), transaction.atomic():
        SaleRecord.objects.create(number="VEN-I-2", kind=SaleRecord.Kind.SALE, status=SaleRecord.Status.SOLD, customer=customer, branch=branches[0], vehicle=vehicle)


@pytest.mark.django_db
def test_expiry_task_is_idempotent_and_releases_vehicle(django_user_model):
    user, branches, customer, vehicle, _ = commercial_context(django_user_model)
    sale = quote(number="RES-I-3", customer=customer, branch=branches[0], vehicle=vehicle)
    reserve_sale(actor=user, sale=sale, reserved_until=timezone.now() + timedelta(hours=1))
    SaleRecord.objects.filter(pk=sale.pk).update(reserved_until=timezone.now() - timedelta(seconds=1))
    assert expire_overdue_sales()["expired"] == 1
    assert expire_overdue_sales()["expired"] == 0
    sale.refresh_from_db(); vehicle.refresh_from_db()
    assert sale.status == SaleRecord.Status.EXPIRED
    assert vehicle.status == Vehicle.Status.AVAILABLE


@pytest.mark.django_db
def test_expiry_releases_reserved_inventory_once(django_user_model):
    user, branches, customer, vehicle, _ = commercial_context(django_user_model)
    category = InventoryCategory.objects.create(name="Integridad", slug="integridad")
    item = InventoryItem.objects.create(category=category, name="Repuesto", sku="INT-STOCK", price="10.00")
    stock = BranchStock.objects.create(item=item, branch=branches[0], quantity=Decimal("5.00"))
    sale = quote(number="RES-STOCK-1", customer=customer, branch=branches[0], vehicle=vehicle)
    SaleLine.objects.create(sale=sale, item=item, description=item.name, quantity=Decimal("2.00"), unit_price=item.price, line_subtotal=Decimal("20.00"), line_total=Decimal("20.00"))
    reserve_sale(actor=user, sale=sale, reserved_until=timezone.now() + timedelta(hours=1))
    SaleRecord.objects.filter(pk=sale.pk).update(reserved_until=timezone.now() - timedelta(seconds=1))
    expire_overdue_sales(); expire_overdue_sales()
    stock.refresh_from_db()
    assert stock.quantity == Decimal("5.00")
    assert stock.reserved_quantity == Decimal("0.00")


@pytest.mark.django_db
def test_confirmed_payment_cannot_overpay(django_user_model):
    user, branches, customer, _, _ = commercial_context(django_user_model)
    sale = quote(number="COT-PAY-1", customer=customer, branch=branches[0], total=Decimal("115.00"))
    form = SalePaymentForm(data={"method": SalePayment.Method.CASH, "status": SalePayment.Status.CONFIRMED, "amount": "116.00", "paid_at": timezone.now().strftime("%Y-%m-%dT%H:%M")})
    assert form.is_valid(), form.errors
    with pytest.raises(ValidationError):
        add_sale_payment(actor=user, sale=sale, form=form)
    assert not sale.payments.exists()


@pytest.mark.django_db
def test_competing_confirmed_payments_are_serialized(django_user_model):
    user, branches, customer, _, _ = commercial_context(django_user_model)
    sale = quote(number="COT-PAY-2", customer=customer, branch=branches[0], total=Decimal("115.00"))
    forms = [SalePaymentForm(data={"method": "cash", "status": "confirmed", "amount": "70.00", "paid_at": timezone.now().strftime("%Y-%m-%dT%H:%M")}) for _ in range(2)]
    assert all(form.is_valid() for form in forms)
    add_sale_payment(actor=user, sale=sale, form=forms[0])
    with pytest.raises(ValidationError):
        add_sale_payment(actor=user, sale=sale, form=forms[1])
    assert sale.payments.filter(status=SalePayment.Status.CONFIRMED).count() == 1


@pytest.mark.django_db
def test_branch_scope_applies_to_html_api_and_direct_mutations_are_disabled(client, django_user_model):
    user, branches, customer, _, _ = commercial_context(django_user_model)
    own = quote(number="COT-SCOPE-1", customer=customer, branch=branches[0])
    other_customer = Customer.objects.create(first_name="Otro", identification_number="0999000002", assigned_branch=branches[1])
    other = quote(number="COT-SCOPE-2", customer=other_customer, branch=branches[1])
    client.force_login(user)
    html = client.get("/dashboard/sales/")
    assert own.number.encode() in html.content and other.number.encode() not in html.content
    api = client.get("/api/v1/sales/")
    assert own.number in str(api.data) and other.number not in str(api.data)
    assert client.patch(f"/api/v1/sales/{own.pk}/", {"notes": "bypass"}, content_type="application/json").status_code == 405
    assert client.put(f"/api/v1/sales/{own.pk}/", {"notes": "bypass"}, content_type="application/json").status_code == 405
    assert client.delete(f"/api/v1/sales/{own.pk}/").status_code == 405


@pytest.mark.django_db
def test_future_and_expired_roles_do_not_grant_permissions(django_user_model):
    user, branches, _, _, role = commercial_context(django_user_model)
    assignment = UserRole.objects.get(user=user, role=role)
    assignment.starts_at = timezone.now() + timedelta(days=1); assignment.save()
    assert not user.has_perm_code("sales.quote", branch=branches[0])
    assignment.starts_at = None; assignment.expires_at = timezone.now() - timedelta(seconds=1); assignment.save()
    assert not user.has_perm_code("sales.quote", branch=branches[0])


@pytest.mark.django_db
def test_commercial_integrity_command_is_read_only_on_clean_data():
    output = StringIO()
    call_command("check_commercial_integrity", stdout=output)
    assert "validada" in output.getvalue().lower()
