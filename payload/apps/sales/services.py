from __future__ import annotations

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Sum
from django.utils import timezone

from apps.audit.services import audit_log
from apps.inventory.models import BranchStock, StockMovement
from apps.sales.models import SaleLine, SalePayment, SaleRecord, SaleStatusHistory
from apps.vehicles.models import Vehicle


SALES_PERMISSION_CODES = ("sales.quote", "sales.reserve", "sales.sell")


def _money(value) -> Decimal:
    return Decimal(value or 0).quantize(Decimal("0.01"))


def _sale_snapshot(sale: SaleRecord) -> dict:
    return {
        "number": sale.number,
        "kind": sale.kind,
        "status": sale.status,
        "customer": sale.customer_id,
        "branch": sale.branch_id,
        "advisor": sale.advisor_id,
        "vehicle": sale.vehicle_id,
        "vehicle_price": str(sale.vehicle_price),
        "total": str(sale.total),
        "amount_paid": str(sale.amount_paid),
        "balance_due": str(sale.balance_due),
        "valid_until": sale.valid_until.isoformat() if sale.valid_until else "",
        "reserved_until": sale.reserved_until.isoformat() if sale.reserved_until else "",
    }


def _line_snapshot(line: SaleLine) -> dict:
    return {
        "sale": line.sale_id,
        "item": line.item_id,
        "description": line.description,
        "quantity": str(line.quantity),
        "unit_price": str(line.unit_price),
        "discount_amount": str(line.discount_amount),
        "line_total": str(line.line_total),
        "reserved_quantity": str(line.reserved_quantity),
        "fulfilled_quantity": str(line.fulfilled_quantity),
    }


def _authenticated_actor(actor):
    return actor if getattr(actor, "is_authenticated", False) else None


def _require_branch_permission(*, actor, code: str, branch) -> None:
    if actor is None:
        return
    if not getattr(actor, "is_authenticated", False) or not actor.has_perm_code(code, branch=branch):
        raise ValidationError("No tienes permiso para ejecutar esta operación en la sucursal seleccionada.")


def _require_any_branch_permission(*, actor, codes: tuple[str, ...], branch) -> None:
    if actor is None:
        return
    if not getattr(actor, "is_authenticated", False) or not any(actor.has_perm_code(code, branch=branch) for code in codes):
        raise ValidationError("No tienes permiso para ejecutar esta operación en la sucursal seleccionada.")


def generate_sale_number(kind: str) -> str:
    """Build a readable candidate number.

    ``number`` remains protected by a database unique constraint. Creation uses
    savepoints and retries so concurrent workers cannot lose an operation merely
    because both observed the same daily count.
    """

    prefix_map = {
        SaleRecord.Kind.QUOTE: "COT",
        SaleRecord.Kind.RESERVATION: "RES",
        SaleRecord.Kind.SALE: "VEN",
    }
    prefix = prefix_map.get(kind, "COM")
    today = timezone.localdate()
    base = f"{prefix}-{today:%Y%m%d}"
    count = SaleRecord.objects.filter(number__startswith=base).count() + 1
    candidate = f"{base}-{count:04d}"
    while SaleRecord.objects.filter(number=candidate).exists():
        count += 1
        candidate = f"{base}-{count:04d}"
    return candidate


def _save_new_sale_with_number(sale: SaleRecord, *, attempts: int = 8) -> SaleRecord:
    for _ in range(attempts):
        sale.number = generate_sale_number(sale.kind)
        try:
            with transaction.atomic():
                sale.save(force_insert=True)
            return sale
        except IntegrityError:
            collision = SaleRecord.objects.filter(number=sale.number).exists()
            sale.pk = None
            sale._state.adding = True
            if not collision:
                raise
    raise ValidationError("No fue posible asignar un número comercial único. Intenta nuevamente.")




def _validate_commercial_scope(*, sale: SaleRecord) -> None:
    """Validate object relationships independently from the UI/API path."""

    if sale.customer_id and sale.customer.assigned_branch_id not in (None, sale.branch_id):
        raise ValidationError("El cliente está asignado a otra sucursal.")
    if sale.advisor_id and not any(
        sale.advisor.has_perm_code(code, branch=sale.branch) for code in SALES_PERMISSION_CODES
    ):
        raise ValidationError("El asesor no tiene un rol comercial activo en esta sucursal.")
    if sale.vehicle_id:
        _validate_vehicle_branch(sale=sale, vehicle=sale.vehicle)
        if sale.vehicle.status != Vehicle.Status.AVAILABLE:
            raise ValidationError("El vehículo no está disponible para iniciar esta operación.")


def _initial_status_for_kind(kind: str) -> str:
    # Una reserva creada desde formulario inicia como cotización y después pasa
    # por reserve_sale(), para ejecutar las mismas validaciones de vehículo y stock.
    if kind == SaleRecord.Kind.SALE:
        return SaleRecord.Status.APPROVED
    return SaleRecord.Status.QUOTED


def create_status_history(
    *,
    sale: SaleRecord,
    previous: str = "",
    new: str,
    actor=None,
    note: str = "",
    metadata: dict | None = None,
):
    return SaleStatusHistory.objects.create(
        sale=sale,
        previous_status=previous or "",
        new_status=new,
        changed_by=_authenticated_actor(actor),
        note=note,
        metadata=metadata or {},
    )


@transaction.atomic
def recalculate_sale_totals(sale: SaleRecord) -> SaleRecord:
    lines = sale.lines.all()
    for line in lines:
        line.calculate_totals()
        line.save(update_fields=["line_subtotal", "line_total", "updated_at"])
    line_subtotal = sale.lines.aggregate(total=Sum("line_subtotal"))["total"] or Decimal("0.00")
    line_total = sale.lines.aggregate(total=Sum("line_total"))["total"] or Decimal("0.00")
    vehicle_net = max(_money(sale.vehicle_price) - _money(sale.vehicle_discount), Decimal("0.00"))
    sale.line_subtotal = _money(line_subtotal)
    sale.discount_total = _money(sale.vehicle_discount) + max(
        _money(line_subtotal) - _money(line_total), Decimal("0.00")
    )
    sale.subtotal = _money(vehicle_net + _money(line_total))
    sale.tax_total = _money(sale.subtotal * (_money(sale.tax_rate) / Decimal("100")))
    sale.total = _money(sale.subtotal + sale.tax_total)
    sale.amount_paid = _money(
        sale.payments.filter(status=SalePayment.Status.CONFIRMED).aggregate(total=Sum("amount"))["total"]
        or Decimal("0.00")
    )
    sale.balance_due = max(_money(sale.total) - _money(sale.amount_paid), Decimal("0.00"))
    sale.save(
        update_fields=[
            "line_subtotal",
            "discount_total",
            "subtotal",
            "tax_total",
            "total",
            "amount_paid",
            "balance_due",
            "updated_at",
        ]
    )
    return sale


@transaction.atomic
def create_sale_from_data(*, actor, validated_data: dict, history_note: str = "Operación creada") -> SaleRecord:
    sale = SaleRecord(**validated_data)
    sale.status = _initial_status_for_kind(sale.kind)
    sale.created_by = _authenticated_actor(actor)
    if sale.advisor_id is None and _authenticated_actor(actor):
        sale.advisor = actor
    if sale.vehicle and not sale.vehicle_price:
        sale.vehicle_price = sale.vehicle.price or Decimal("0.00")

    _require_branch_permission(actor=actor, code="sales.quote", branch=sale.branch)
    _validate_commercial_scope(sale=sale)
    if sale.kind == SaleRecord.Kind.RESERVATION:
        _require_branch_permission(actor=actor, code="sales.reserve", branch=sale.branch)
    elif sale.kind == SaleRecord.Kind.SALE:
        _require_branch_permission(actor=actor, code="sales.sell", branch=sale.branch)

    sale.full_clean(exclude=["number"])
    _save_new_sale_with_number(sale)
    create_status_history(sale=sale, new=sale.status, actor=actor, note=history_note)
    recalculate_sale_totals(sale)
    audit_log(user=actor, action="sales.create", target=sale, after=_sale_snapshot(sale), branch=sale.branch)
    if sale.kind == SaleRecord.Kind.RESERVATION:
        sale = reserve_sale(
            actor=actor,
            sale=sale,
            reserved_until=sale.reserved_until,
            note="Reserva creada desde formulario",
        )
    return sale


@transaction.atomic
def create_sale(*, actor, form) -> SaleRecord:
    sale = form.save(commit=False)
    data = {
        field.name: getattr(sale, field.name)
        for field in SaleRecord._meta.concrete_fields
        if field.name
        not in {
            "id",
            "number",
            "status",
            "created_by",
            "created_at",
            "updated_at",
            "is_deleted",
            "deleted_at",
            "line_subtotal",
            "discount_total",
            "subtotal",
            "tax_total",
            "total",
            "amount_paid",
            "balance_due",
            "closed_at",
        }
    }
    return create_sale_from_data(actor=actor, validated_data=data)


@transaction.atomic
def update_sale(*, actor, sale: SaleRecord, form) -> SaleRecord:
    locked = SaleRecord.objects.select_for_update().select_related("branch").get(pk=sale.pk)
    if locked.is_closed:
        raise ValidationError("No se puede editar una operación cerrada.")
    if locked.status == SaleRecord.Status.RESERVED:
        raise ValidationError("Una reserva activa no puede editarse; primero debe cancelarse o liberarse de forma auditada.")
    _require_branch_permission(actor=actor, code="sales.quote", branch=locked.branch)
    before = _sale_snapshot(locked)

    candidate = form.save(commit=False)
    _require_branch_permission(actor=actor, code="sales.quote", branch=candidate.branch)
    if candidate.vehicle and not candidate.vehicle_price:
        candidate.vehicle_price = candidate.vehicle.price or Decimal("0.00")
    candidate.full_clean()
    candidate.save()
    recalculate_sale_totals(candidate)
    audit_log(
        user=actor,
        action="sales.update",
        target=candidate,
        before=before,
        after=_sale_snapshot(candidate),
        branch=candidate.branch,
    )
    return candidate


@transaction.atomic
def add_sale_line(*, actor, sale: SaleRecord, form) -> SaleLine:
    sale = SaleRecord.objects.select_for_update().select_related("branch").get(pk=sale.pk)
    _require_branch_permission(actor=actor, code="sales.quote", branch=sale.branch)
    if sale.is_closed:
        raise ValidationError("No se pueden agregar líneas a una operación cerrada.")
    if sale.status == SaleRecord.Status.RESERVED:
        raise ValidationError("Libera o modifica la reserva antes de agregar nuevas líneas.")
    line = form.save(commit=False)
    line.sale = sale
    if line.item and not line.description:
        line.description = line.item.name
    if line.item and not line.unit_price:
        line.unit_price = line.item.price
    line.calculate_totals()
    line.full_clean()
    line.save()
    recalculate_sale_totals(sale)
    audit_log(
        user=actor,
        action="sales.line_add",
        target=sale,
        after=_line_snapshot(line),
        branch=sale.branch,
    )
    return line


@transaction.atomic
def add_sale_payment(*, actor, sale: SaleRecord, form) -> SalePayment:
    sale = SaleRecord.objects.select_for_update().select_related("branch").get(pk=sale.pk)
    _require_branch_permission(actor=actor, code="sales.sell", branch=sale.branch)
    if sale.status in {SaleRecord.Status.CANCELLED, SaleRecord.Status.VOID, SaleRecord.Status.EXPIRED}:
        raise ValidationError("No se pueden registrar pagos en una operación cancelada, anulada o expirada.")
    payment = form.save(commit=False)
    payment.sale = sale
    payment.received_by = _authenticated_actor(actor)
    payment.full_clean()
    if payment.status == SalePayment.Status.CONFIRMED:
        recalculate_sale_totals(sale)
        if sale.total <= 0:
            raise ValidationError("No se puede confirmar un pago en una operación sin total calculado.")
        if _money(payment.amount) > _money(sale.balance_due):
            raise ValidationError("El pago confirmado supera el saldo pendiente de la operación.")
    payment.save()
    recalculate_sale_totals(sale)
    audit_log(
        user=actor,
        action="sales.payment_add",
        target=sale,
        after={"amount": str(payment.amount), "method": payment.method, "status": payment.status},
        branch=sale.branch,
    )
    return payment


def _stock_record_for_update(*, item, branch):
    record = BranchStock.objects.select_for_update().filter(item=item, branch=branch).first()
    if record:
        return record
    try:
        with transaction.atomic():
            return BranchStock.objects.create(item=item, branch=branch)
    except IntegrityError:
        return BranchStock.objects.select_for_update().get(item=item, branch=branch)


def _locked_sale(sale: SaleRecord) -> SaleRecord:
    return (
        SaleRecord.objects.select_for_update()
        .select_related("branch", "vehicle", "vehicle__branch")
        .get(pk=sale.pk, is_deleted=False)
    )


def _vehicle_conflict(*, sale: SaleRecord, vehicle: Vehicle) -> SaleRecord | None:
    return (
        SaleRecord.objects.select_for_update()
        .filter(
            vehicle=vehicle,
            is_deleted=False,
            status__in=[SaleRecord.Status.RESERVED, SaleRecord.Status.SOLD],
        )
        .exclude(pk=sale.pk)
        .order_by("created_at")
        .first()
    )


def _validate_vehicle_branch(*, sale: SaleRecord, vehicle: Vehicle) -> None:
    if vehicle.branch_id and vehicle.branch_id != sale.branch_id:
        raise ValidationError("El vehículo pertenece a otra sucursal.")


@transaction.atomic
def reserve_sale(*, actor, sale: SaleRecord, reserved_until=None, note: str = "") -> SaleRecord:
    sale = _locked_sale(sale)
    _require_branch_permission(actor=actor, code="sales.reserve", branch=sale.branch)
    if not sale.can_be_reserved:
        raise ValidationError("Esta operación no puede pasar a reserva desde su estado actual.")
    if not reserved_until:
        raise ValidationError("Toda reserva debe tener una fecha de vencimiento.")
    if reserved_until <= timezone.now():
        raise ValidationError("La reserva debe vencer en una fecha futura.")
    if sale.valid_until and sale.valid_until < timezone.localdate():
        raise ValidationError("La cotización venció y no puede reservarse sin una nueva vigencia.")

    if sale.vehicle_id:
        vehicle = Vehicle.objects.select_for_update().get(pk=sale.vehicle_id, is_deleted=False)
        _validate_vehicle_branch(sale=sale, vehicle=vehicle)
        conflict = _vehicle_conflict(sale=sale, vehicle=vehicle)
        if conflict:
            raise ValidationError(f"La unidad ya está comprometida por la operación {conflict.number}.")
        if vehicle.status != Vehicle.Status.AVAILABLE:
            raise ValidationError("El vehículo no está disponible para reserva.")
        vehicle.status = Vehicle.Status.RESERVED
        vehicle.save(update_fields=["status", "updated_at"])

    for line in sale.lines.select_for_update().select_related("item"):
        if not line.item or not line.item.track_stock:
            continue
        stock = _stock_record_for_update(item=line.item, branch=sale.branch)
        available = stock.quantity - stock.reserved_quantity
        to_reserve = line.quantity - line.reserved_quantity
        if to_reserve <= 0:
            continue
        if available < to_reserve:
            raise ValidationError(f"Stock insuficiente para reservar {line.item.sku} en {sale.branch.name}.")
        stock.reserved_quantity += to_reserve
        stock.save(update_fields=["reserved_quantity", "updated_at"])
        line.reserved_quantity += to_reserve
        line.save(update_fields=["reserved_quantity", "updated_at"])
        StockMovement.objects.create(
            item=line.item,
            branch=sale.branch,
            movement_type=StockMovement.MovementType.RESERVE,
            quantity=to_reserve,
            previous_quantity=stock.quantity,
            new_quantity=stock.quantity,
            reference=sale.number,
            reason=note or "Reserva comercial",
            created_by=_authenticated_actor(actor),
            confirmed_at=timezone.now(),
        )

    previous = sale.status
    sale.kind = SaleRecord.Kind.RESERVATION
    sale.status = SaleRecord.Status.RESERVED
    sale.reserved_until = reserved_until
    sale.full_clean()
    try:
        # Use a savepoint so a concurrent unique-constraint collision can be
        # translated without leaving the surrounding transaction unusable.
        with transaction.atomic():
            sale.save(update_fields=["kind", "status", "reserved_until", "updated_at"])
    except IntegrityError as exc:
        raise ValidationError("La unidad fue comprometida por otra operación concurrente.") from exc
    create_status_history(sale=sale, previous=previous, new=sale.status, actor=actor, note=note)
    audit_log(
        user=actor,
        action="sales.reserve",
        target=sale,
        before={"status": previous},
        after=_sale_snapshot(sale),
        branch=sale.branch,
    )
    return sale


@transaction.atomic
def release_sale_reservations(*, actor, sale: SaleRecord, note: str = "") -> None:
    sale = _locked_sale(sale)
    if actor is not None:
        _require_any_branch_permission(
            actor=actor,
            codes=("sales.reserve", "sales.quote"),
            branch=sale.branch,
        )

    if sale.vehicle_id:
        vehicle = Vehicle.objects.select_for_update().get(pk=sale.vehicle_id)
        conflict = _vehicle_conflict(sale=sale, vehicle=vehicle)
        if conflict:
            raise ValidationError(
                f"No se liberó la unidad porque existe otra operación activa: {conflict.number}."
            )
        if vehicle.status == Vehicle.Status.RESERVED:
            vehicle.status = Vehicle.Status.AVAILABLE
            vehicle.save(update_fields=["status", "updated_at"])

    for line in sale.lines.select_for_update().select_related("item"):
        if not line.item or not line.item.track_stock or line.reserved_quantity <= 0:
            continue
        stock = _stock_record_for_update(item=line.item, branch=sale.branch)
        release_qty = min(line.reserved_quantity, stock.reserved_quantity)
        stock.reserved_quantity = max(stock.reserved_quantity - release_qty, Decimal("0.00"))
        stock.save(update_fields=["reserved_quantity", "updated_at"])
        line.reserved_quantity = max(line.reserved_quantity - release_qty, Decimal("0.00"))
        line.save(update_fields=["reserved_quantity", "updated_at"])
        StockMovement.objects.create(
            item=line.item,
            branch=sale.branch,
            movement_type=StockMovement.MovementType.RELEASE,
            quantity=release_qty,
            previous_quantity=stock.quantity,
            new_quantity=stock.quantity,
            reference=sale.number,
            reason=note or "Liberación de reserva comercial",
            created_by=_authenticated_actor(actor),
            confirmed_at=timezone.now(),
        )


@transaction.atomic
def confirm_sale(*, actor, sale: SaleRecord, note: str = "") -> SaleRecord:
    sale = _locked_sale(sale)
    _require_branch_permission(actor=actor, code="sales.sell", branch=sale.branch)
    if not sale.can_be_confirmed:
        raise ValidationError("Esta operación no puede confirmarse como venta desde su estado actual.")
    if sale.status == SaleRecord.Status.RESERVED and (
        not sale.reserved_until or sale.reserved_until <= timezone.now()
    ):
        raise ValidationError("La reserva venció y debe liberarse antes de continuar.")
    if sale.status == SaleRecord.Status.QUOTED and sale.valid_until and sale.valid_until < timezone.localdate():
        raise ValidationError("La cotización venció y debe renovarse antes de confirmar la venta.")

    if sale.vehicle_id:
        vehicle = Vehicle.objects.select_for_update().get(pk=sale.vehicle_id, is_deleted=False)
        _validate_vehicle_branch(sale=sale, vehicle=vehicle)
        conflict = _vehicle_conflict(sale=sale, vehicle=vehicle)
        if conflict:
            raise ValidationError(f"La unidad ya está comprometida por la operación {conflict.number}.")
        if sale.status == SaleRecord.Status.RESERVED:
            if vehicle.status != Vehicle.Status.RESERVED:
                raise ValidationError("La unidad ya no conserva el estado de reserva esperado.")
        elif vehicle.status != Vehicle.Status.AVAILABLE:
            raise ValidationError("El vehículo no está disponible para venta.")
        vehicle.status = Vehicle.Status.SOLD
        vehicle.save(update_fields=["status", "updated_at"])

    for line in sale.lines.select_for_update().select_related("item"):
        if not line.item or not line.item.track_stock:
            line.fulfilled_quantity = line.quantity
            line.save(update_fields=["fulfilled_quantity", "updated_at"])
            continue
        stock = _stock_record_for_update(item=line.item, branch=sale.branch)
        previous = stock.quantity
        own_reserved = min(line.reserved_quantity, stock.reserved_quantity)
        reserved_by_others = max(stock.reserved_quantity - own_reserved, Decimal("0.00"))
        available_for_sale = previous - reserved_by_others
        if available_for_sale < line.quantity:
            raise ValidationError(f"Stock insuficiente para vender {line.item.sku} en {sale.branch.name}.")
        stock.quantity = previous - line.quantity
        stock.reserved_quantity = max(stock.reserved_quantity - own_reserved, Decimal("0.00"))
        line.reserved_quantity = max(line.reserved_quantity - own_reserved, Decimal("0.00"))
        stock.last_movement_at = timezone.now()
        stock.save(update_fields=["quantity", "reserved_quantity", "last_movement_at", "updated_at"])
        line.fulfilled_quantity = line.quantity
        line.save(update_fields=["fulfilled_quantity", "reserved_quantity", "updated_at"])
        StockMovement.objects.create(
            item=line.item,
            branch=sale.branch,
            movement_type=StockMovement.MovementType.SALE,
            quantity=line.quantity,
            previous_quantity=previous,
            new_quantity=stock.quantity,
            reference=sale.number,
            reason=note or "Venta comercial",
            created_by=_authenticated_actor(actor),
            confirmed_at=timezone.now(),
        )

    previous = sale.status
    sale.kind = SaleRecord.Kind.SALE
    sale.status = SaleRecord.Status.SOLD
    sale.closed_at = timezone.now()
    sale.save(update_fields=["kind", "status", "closed_at", "updated_at"])
    recalculate_sale_totals(sale)
    create_status_history(sale=sale, previous=previous, new=sale.status, actor=actor, note=note)
    audit_log(
        user=actor,
        action="sales.confirm",
        target=sale,
        before={"status": previous},
        after=_sale_snapshot(sale),
        branch=sale.branch,
    )
    return sale


@transaction.atomic
def cancel_sale(*, actor, sale: SaleRecord, note: str = "") -> SaleRecord:
    sale = _locked_sale(sale)
    _require_any_branch_permission(
        actor=actor,
        codes=("sales.quote", "sales.reserve"),
        branch=sale.branch,
    )
    if sale.status in {SaleRecord.Status.SOLD, SaleRecord.Status.VOID}:
        raise ValidationError("Una venta confirmada o anulada no se cancela desde este flujo.")
    previous = sale.status
    if sale.status == SaleRecord.Status.RESERVED:
        release_sale_reservations(actor=actor, sale=sale, note=note or "Cancelación de operación")
    sale.status = SaleRecord.Status.CANCELLED
    sale.closed_at = timezone.now()
    sale.save(update_fields=["status", "closed_at", "updated_at"])
    create_status_history(sale=sale, previous=previous, new=sale.status, actor=actor, note=note)
    audit_log(
        user=actor,
        action="sales.cancel",
        target=sale,
        before={"status": previous},
        after=_sale_snapshot(sale),
        branch=sale.branch,
    )
    return sale


@transaction.atomic
def expire_sale(*, actor, sale: SaleRecord, note: str = "") -> SaleRecord:
    sale = _locked_sale(sale)
    if actor is not None:
        _require_branch_permission(actor=actor, code="sales.reserve", branch=sale.branch)
    if sale.is_closed:
        raise ValidationError("La operación ya está cerrada.")
    previous = sale.status
    if sale.status == SaleRecord.Status.RESERVED:
        release_sale_reservations(actor=actor, sale=sale, note=note or "Expiración de reserva")
    sale.status = SaleRecord.Status.EXPIRED
    sale.closed_at = timezone.now()
    sale.save(update_fields=["status", "closed_at", "updated_at"])
    create_status_history(sale=sale, previous=previous, new=sale.status, actor=actor, note=note)
    audit_log(
        user=actor,
        action="sales.expire",
        target=sale,
        before={"status": previous},
        after=_sale_snapshot(sale),
        metadata={"automated": actor is None},
        branch=sale.branch,
    )
    return sale
