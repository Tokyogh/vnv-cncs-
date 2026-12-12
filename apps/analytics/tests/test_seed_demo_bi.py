"""ES: Regresiones del generador sintético R14 para demostraciones BI.

EN: Regression coverage for the R14 synthetic generator used in BI demos.
"""

from datetime import timedelta
from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.test import override_settings
from django.utils import timezone

from apps.analytics.management.commands.seed_demo_bi import Command, SCALE_TARGETS
from apps.accounts.models import PermissionCode, Role, UserRole
from apps.analytics.models import VehicleInteraction
from apps.appointments.models import AppointmentRequest
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.inventory.models import StockMovement
from apps.leads.models import Lead
from apps.sales.models import SalePayment, SaleRecord
from apps.vehicles.models import Vehicle

MARKER = "R14-SYNTHETIC"


@pytest.fixture
def demo_context(django_user_model):
    """ES: Prepara sucursales y usuarios mínimos para una siembra tiny aislada.

    EN: Prepares the minimum branches and users for an isolated tiny seed.
    """
    company = Company.objects.create(
        legal_name="VINOVA Demo Sintética SA",
        commercial_name="VINOVA Demo Sintética",
        ruc="1799999999001",
    )
    branches = [
        Branch.objects.create(
            company=company,
            name=f"Sede sintética {index + 1}",
            code=f"R14-DEMO-{index + 1}",
            branch_type=Branch.BranchType.DEALERSHIP,
            city="Quito",
            is_active=True,
        )
        for index in range(2)
    ]
    advisors = [
        django_user_model.objects.create_user(
            username=f"demo-r14-{index + 1}",
            email=f"demo-r14-{index + 1}@example.test",
            password="x",
            is_active=True,
        )
        for index in range(2)
    ]
    commercial_permission = PermissionCode.objects.create(
        module="sales",
        code="sales.quote",
        name="Cotizar",
    )
    commercial_role = Role.objects.create(
        code="demo-r14-advisor",
        name="Asesor comercial demo",
    )
    commercial_role.permissions.add(commercial_permission)
    for advisor in advisors:
        UserRole.objects.create(user=advisor, role=commercial_role)
    return branches, advisors


def test_demo_scales_keep_available_vehicles():
    """ES: Garantiza que las escalas demostrativas conserven unidades disponibles.

    EN: Ensures demo scales keep available vehicle inventory.
    """

    for scale in ("small", "medium", "full"):
        targets = SCALE_TARGETS[scale]
        assert targets["vehicles"] > targets["reservations"] + targets["sales"]


def _database_name() -> str:
    """ES: Devuelve el NAME activo tal como lo valida el comando.

    EN: Returns the active NAME exactly as validated by the command.
    """

    return str(connection.settings_dict["NAME"])


@pytest.mark.django_db
@override_settings(VINOVA_ENVIRONMENT="production")
def test_seed_demo_bi_rejects_non_demo_environment(demo_context):
    """ES: Rechaza la siembra cuando el entorno no es DEMO, LAB ni QA local.

    EN: Rejects seeding unless the environment is DEMO, LAB, or local QA.
    """

    with pytest.raises(CommandError, match="Entorno"):
        call_command(
            "seed_demo_bi",
            "--scale",
            "tiny",
            "--confirm-demo-target",
            _database_name(),
        )


@pytest.mark.django_db
@override_settings(VINOVA_ENVIRONMENT="demo", VINOVA_MODULE_SRI_ENABLED=False)
def test_seed_demo_bi_requires_exact_database_confirmation(demo_context):
    """ES: Exige que el nombre confirmado coincida exactamente con la base activa.

    EN: Requires the confirmed name to exactly match the active database.
    """

    with pytest.raises(CommandError, match="debe coincidir exactamente"):
        call_command(
            "seed_demo_bi",
            "--scale",
            "tiny",
            "--confirm-demo-target",
            f"{_database_name()}-otro",
        )


@pytest.mark.django_db
@override_settings(VINOVA_ENVIRONMENT="local-qa", VINOVA_MODULE_SRI_ENABLED=False, DEBUG=True)
def test_seed_demo_bi_local_qa_requires_explicit_authorization(demo_context):
    """ES: Impide tocar la base QA local sin la barrera explícita de línea de comandos.

    EN: Prevents touching the local QA database without the explicit command-line barrier.
    """

    with pytest.raises(CommandError, match="--allow-local-qa"):
        call_command(
            "seed_demo_bi",
            "--scale",
            "tiny",
            "--confirm-demo-target",
            _database_name(),
        )


@pytest.mark.django_db
@override_settings(VINOVA_ENVIRONMENT="local-qa", VINOVA_MODULE_SRI_ENABLED=False, DEBUG=True)
def test_seed_demo_bi_local_qa_accepts_only_local_postgresql(demo_context, monkeypatch):
    """ES: Autoriza local-qa sólo cuando la conexión confirmada es PostgreSQL local.

    EN: Allows local-qa only when the confirmed connection is local PostgreSQL.
    """

    monkeypatch.setattr(connection, "vendor", "postgresql")
    monkeypatch.setitem(connection.settings_dict, "HOST", "127.0.0.1")
    Command()._validate_environment(_database_name(), allow_local_qa=True)

    monkeypatch.setitem(connection.settings_dict, "HOST", "database.example.invalid")
    with pytest.raises(CommandError, match="host PostgreSQL local"):
        Command()._validate_environment(_database_name(), allow_local_qa=True)


@pytest.mark.django_db
@override_settings(VINOVA_ENVIRONMENT="demo", VINOVA_MODULE_SRI_ENABLED=True)
def test_seed_demo_bi_rejects_enabled_sri(demo_context):
    """ES: Impide poblar datos sintéticos cuando el módulo SRI está habilitado.

    EN: Prevents synthetic seeding while the SRI module is enabled.
    """

    with pytest.raises(CommandError, match="VINOVA_MODULE_SRI_ENABLED=False"):
        call_command(
            "seed_demo_bi",
            "--scale",
            "tiny",
            "--confirm-demo-target",
            _database_name(),
        )


@pytest.mark.django_db
@override_settings(VINOVA_ENVIRONMENT="demo", VINOVA_MODULE_SRI_ENABLED=False)
def test_seed_demo_bi_is_idempotent_and_coherent(demo_context):
    """ES: Verifica conteos coherentes y repetibilidad sin duplicar datos sintéticos.

    EN: Verifies coherent counts and repeatability without duplicating synthetic data.
    """

    first_output = StringIO()
    call_command(
        "seed_demo_bi",
        "--scale",
        "tiny",
        "--seed",
        "20261201",
        "--months",
        "6",
        "--confirm-demo-target",
        _database_name(),
        stdout=first_output,
    )

    assert Customer.objects.filter(internal_notes__contains=MARKER).count() == 4
    assert Vehicle.objects.filter(internal_code__startswith="SYN-VHC-").count() == 3
    assert not Vehicle.objects.filter(short_description__contains=MARKER).exists()
    assert Lead.objects.filter(internal_notes__contains=MARKER).count() == 5
    assert SaleRecord.objects.filter(internal_notes__contains=MARKER).count() == 8
    assert SaleRecord.objects.filter(
        internal_notes__contains=MARKER, status=SaleRecord.Status.SOLD
    ).count() == 3
    assert 1 <= SalePayment.objects.filter(reference__startswith="SYN-PAG-").count() <= 2
    assert AppointmentRequest.objects.filter(customer_notes__contains=MARKER).count() == 2
    assert VehicleInteraction.objects.filter(metadata__source=MARKER).count() >= 1
    assert StockMovement.objects.filter(reason__contains=MARKER).count() >= 6
    sold_sales = list(
        SaleRecord.objects.filter(
            internal_notes__contains=MARKER,
            status=SaleRecord.Status.SOLD,
        )
    )
    assert any(sale.created_at.date() < sale.closed_at.date() for sale in sold_sales)
    assert all(
        sale.created_at <= sale.closed_at <= sale.created_at + timedelta(days=2)
        for sale in sold_sales
    )
    corrupted_sale = sold_sales[2]
    corrupted_payment = SalePayment.objects.filter(reference__startswith="SYN-PAG-").first()
    SaleRecord.objects.filter(pk=corrupted_sale.pk).update(
        created_at=timezone.now(),
        closed_at=corrupted_sale.created_at + timedelta(days=30)
    )
    corrupted_sale.status_history.update(
        created_at=corrupted_sale.created_at + timedelta(days=30),
        updated_at=corrupted_sale.created_at + timedelta(days=30),
    )
    SalePayment.objects.filter(pk=corrupted_payment.pk).update(
        paid_at=corrupted_sale.created_at + timedelta(days=30)
    )

    second_output = StringIO()
    call_command(
        "seed_demo_bi",
        "--scale",
        "tiny",
        "--seed",
        "20261201",
        "--months",
        "6",
        "--confirm-demo-target",
        _database_name(),
        stdout=second_output,
    )

    assert second_output.getvalue() == first_output.getvalue()
    assert Customer.objects.filter(internal_notes__contains=MARKER).count() == 4
    assert SaleRecord.objects.filter(internal_notes__contains=MARKER).count() == 8
    corrupted_sale.refresh_from_db()
    corrupted_payment.refresh_from_db()
    assert corrupted_sale.created_at < timezone.now() - timedelta(days=1)
    assert corrupted_sale.closed_at <= corrupted_sale.created_at + timedelta(days=2)
    assert corrupted_payment.paid_at <= corrupted_payment.sale.created_at + timedelta(days=1)


@pytest.mark.django_db
@override_settings(VINOVA_ENVIRONMENT="demo", VINOVA_MODULE_SRI_ENABLED=False)
def test_seed_demo_bi_can_scale_up_after_previous_seed(demo_context, monkeypatch):
    """ES: Permite ampliar una siembra previa sin reutilizar unidades comprometidas.

    EN: Allows expanding a previous seed without reusing committed units.
    """

    monkeypatch.setitem(
        SCALE_TARGETS,
        "growth",
        {
            "customers": 6, "vehicles": 8, "leads": 7, "quotes": 5,
            "reservations": 3, "sales": 4, "payments": 3, "parts": 4,
            "movements": 8, "appointments": 3,
        },
    )
    call_command(
        "seed_demo_bi",
        "--scale",
        "tiny",
        "--seed",
        "20261201",
        "--confirm-demo-target",
        _database_name(),
    )
    call_command(
        "seed_demo_bi",
        "--scale",
        "growth",
        "--seed",
        "20261201",
        "--confirm-demo-target",
        _database_name(),
    )

    assert Customer.objects.filter(internal_notes__contains=MARKER).count() == 6
    assert Vehicle.objects.filter(internal_code__startswith="SYN-VHC-").count() == 8
    assert Lead.objects.filter(internal_notes__contains=MARKER).count() == 7
    assert SaleRecord.objects.filter(internal_notes__contains=MARKER).count() == 12
    assert AppointmentRequest.objects.filter(customer_notes__contains=MARKER).count() == 3
    assert Vehicle.objects.filter(
        internal_code__startswith="SYN-VHC-",
        status=Vehicle.Status.RESERVED,
    ).count() == 3
    assert Vehicle.objects.filter(
        internal_code__startswith="SYN-VHC-",
        status=Vehicle.Status.SOLD,
    ).count() == 4
    assert Vehicle.objects.filter(
        internal_code__startswith="SYN-VHC-",
        status=Vehicle.Status.AVAILABLE,
    ).count() == 1


@pytest.mark.django_db
@override_settings(VINOVA_ENVIRONMENT="demo", VINOVA_MODULE_SRI_ENABLED=False)
def test_seed_demo_bi_confirms_sales_without_stock_in_branch(demo_context):
    """ES: Confirma ventas sintéticas aunque una sucursal no tenga stock de repuestos.

    EN: Confirms synthetic sales even when a branch has no spare-part stock.
    """

    branches, _ = demo_context
    Branch.objects.create(
        company=branches[0].company,
        name="Sede sintética sin stock",
        code="R14-DEMO-NO-STOCK",
        branch_type=Branch.BranchType.DEALERSHIP,
        city="Quito",
        is_active=True,
    )
    call_command(
        "seed_demo_bi",
        "--scale",
        "tiny",
        "--seed",
        "20261201",
        "--confirm-demo-target",
        _database_name(),
    )

    assert SaleRecord.objects.filter(
        internal_notes__contains=MARKER,
        branch__code="R14-DEMO-NO-STOCK",
        status=SaleRecord.Status.SOLD,
    ).exists()


@pytest.mark.django_db
@override_settings(VINOVA_ENVIRONMENT="demo", VINOVA_MODULE_SRI_ENABLED=False)
def test_seed_demo_bi_sets_lost_reason_for_lost_leads(demo_context, monkeypatch):
    """ES: Garantiza que todo lead sintético perdido conserve un motivo auditable.

    EN: Ensures every synthetic lost lead keeps an auditable reason.
    """

    monkeypatch.setitem(
        SCALE_TARGETS,
        "lost_status",
        {
            "customers": 4, "vehicles": 3, "leads": 8, "quotes": 3,
            "reservations": 2, "sales": 3, "payments": 2, "parts": 3,
            "movements": 6, "appointments": 2,
        },
    )
    call_command(
        "seed_demo_bi",
        "--scale",
        "lost_status",
        "--seed",
        "20261201",
        "--confirm-demo-target",
        _database_name(),
    )

    lost_leads = list(
        Lead.objects.filter(internal_notes__contains=MARKER, status=Lead.Status.LOST)
    )
    assert len(lost_leads) == 1
    assert all(lead.lost_reason for lead in lost_leads)
