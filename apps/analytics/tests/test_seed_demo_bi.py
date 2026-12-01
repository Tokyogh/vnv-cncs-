"""ES: Regresiones del generador sintético R14 para demostraciones BI.

EN: Regression coverage for the R14 synthetic generator used in BI demos.
"""

from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.test import override_settings

from apps.analytics.management.commands.seed_demo_bi import SCALE_TARGETS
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
    return branches, advisors


def _database_name() -> str:
    """ES: Devuelve el NAME activo tal como lo valida el comando.

    EN: Returns the active NAME exactly as validated by the command.
    """

    return str(connection.settings_dict["NAME"])


@pytest.mark.django_db
def test_seed_demo_bi_rejects_non_demo_environment(demo_context):
    """ES: Rechaza la siembra cuando el entorno no está identificado como DEMO o LAB.

    EN: Rejects seeding when the environment is not explicitly DEMO or LAB.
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
    assert Vehicle.objects.filter(short_description__contains=MARKER).count() == 3
    assert Lead.objects.filter(internal_notes__contains=MARKER).count() == 5
    assert SaleRecord.objects.filter(internal_notes__contains=MARKER).count() == 8
    assert SaleRecord.objects.filter(
        internal_notes__contains=MARKER, status=SaleRecord.Status.SOLD
    ).count() == 3
    assert 1 <= SalePayment.objects.filter(reference__startswith="SYN-PAG-").count() <= 2
    assert AppointmentRequest.objects.filter(customer_notes__contains=MARKER).count() == 2
    assert VehicleInteraction.objects.filter(metadata__source=MARKER).count() >= 1
    assert StockMovement.objects.filter(reason__contains=MARKER).count() >= 6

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
            "customers": 6, "vehicles": 5, "leads": 7, "quotes": 5,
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
    assert Vehicle.objects.filter(short_description__contains=MARKER).count() == 5
    assert Lead.objects.filter(internal_notes__contains=MARKER).count() == 7
    assert SaleRecord.objects.filter(internal_notes__contains=MARKER).count() == 12
    assert AppointmentRequest.objects.filter(customer_notes__contains=MARKER).count() == 3
    assert Vehicle.objects.filter(
        short_description__contains=MARKER,
        status__in=[Vehicle.Status.RESERVED, Vehicle.Status.SOLD],
    ).count() >= 4
