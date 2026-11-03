"""ES: Regresiones de quorum, integridad, vigencia e idempotencia.

EN: Regression tests for quorum, integrity, freshness, and idempotency.
"""

from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import close_old_connections, connection
from django.utils import timezone

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.approvals.models import CriticalApprovalDecision, CriticalApprovalPolicy, CriticalApprovalRequest
from apps.approvals.registry import register_executor
from apps.approvals.services import (
    MaterialOperationChange,
    create_approval_request,
    decide_approval_request,
    ensure_default_critical_policies,
    update_policy_quorum,
)
from apps.security_center.models import SecurityPolicy
from apps.security_center.services import get_security_profile

pytestmark = pytest.mark.django_db


@register_executor("test.approvals.policy-name")
def _test_policy_name_executor(*, approval_request, actor=None):
    """ES: Ejecutor de prueba con control de version material. EN: Test executor with material version control."""

    payload = approval_request.payload
    target = SecurityPolicy.objects.select_for_update().get(pk=payload["policy_id"])
    if target.name != payload["expected_name"]:
        raise MaterialOperationChange("El recurso objetivo cambio.")
    target.name = payload["new_name"]
    target.save(update_fields=["name", "updated_at"])
    return {"reference": f"test-policy:{target.pk}", "name": target.name}


def _permission(code):
    return PermissionCode.objects.get_or_create(
        code=code,
        defaults={"module": code.split(".")[0], "name": code},
    )[0]


def _user(django_user_model, username, permissions, *, role_code=None):
    user = django_user_model.objects.create_user(
        username=username,
        email=f"{username}@example.invalid",
        password="brisa cobre horizonte jazmin",
    )
    role = Role.objects.create(
        code=role_code or f"role-{username}",
        name=username,
        level=5,
    )
    role.permissions.set([_permission(code) for code in permissions])
    UserRole.objects.create(user=user, role=role, branch=None)
    profile = get_security_profile(user)
    profile.two_factor_enabled = True
    profile.save(update_fields=["two_factor_enabled", "updated_at"])
    return user


@pytest.fixture(name="approval_context")
def approval_context_fixture(django_user_model):
    requester = _user(django_user_model, "critical-requester", ("critical.request",))
    first = _user(django_user_model, "critical-first", ("critical.review",))
    second = _user(django_user_model, "critical-second", ("critical.review",))
    policy = CriticalApprovalPolicy.objects.create(
        operation_type="test-policy-name-change",
        name="Cambiar nombre de prueba",
        requester_permission="critical.request",
        approver_permission="critical.review",
        executor_code="test.approvals.policy-name",
        minimum_approvals=2,
        owner_minimum=1,
        decision_freshness_minutes=15,
        request_ttl_minutes=60,
    )
    target = SecurityPolicy.current()
    target.name = "Antes"
    target.save(update_fields=["name", "updated_at"])
    return {
        "requester": requester,
        "first": first,
        "second": second,
        "policy": policy,
        "target": target,
    }


def _request(context, *, key="critical-test-1"):
    return create_approval_request(
        actor=context["requester"],
        operation_type=context["policy"].operation_type,
        payload={
            "policy_id": context["target"].pk,
            "expected_name": "Antes",
            "new_name": "Despues",
        },
        target_label="security.SecurityPolicy",
        target_id=str(context["target"].pk),
        justification="Cambio controlado para una prueba de regresion.",
        idempotency_key=key,
    )


def _approve(approval_request, actor):
    return decide_approval_request(
        request_id=approval_request.pk,
        actor=actor,
        decision=CriticalApprovalDecision.Decision.APPROVE,
        reason="Contenido y objetivo revisados.",
        mfa_verified=True,
        recent_auth_verified=True,
    )


def test_two_independent_approvals_execute_once(approval_context):
    approval_request = _request(approval_context)

    first_result = _approve(approval_request, approval_context["first"])
    approval_context["target"].refresh_from_db()
    assert first_result.status == CriticalApprovalRequest.Status.PENDING
    assert approval_context["target"].name == "Antes"

    second_result = _approve(approval_request, approval_context["second"])
    approval_context["target"].refresh_from_db()
    assert second_result.status == CriticalApprovalRequest.Status.EXECUTED
    assert second_result.execution_attempts == 1
    assert approval_context["target"].name == "Despues"


def test_requester_cannot_approve_own_operation(approval_context):
    approval_request = _request(approval_context)

    with pytest.raises(PermissionDenied):
        _approve(approval_request, approval_context["requester"])

    assert not approval_request.decisions.exists()


def test_one_person_cannot_count_twice(approval_context):
    approval_request = _request(approval_context)
    _approve(approval_request, approval_context["first"])

    with pytest.raises(ValidationError, match="solo puede decidir una vez"):
        _approve(approval_request, approval_context["first"])

    assert approval_request.decisions.count() == 1


def test_rejection_closes_request_without_execution(approval_context):
    approval_request = _request(approval_context)

    result = decide_approval_request(
        request_id=approval_request.pk,
        actor=approval_context["first"],
        decision=CriticalApprovalDecision.Decision.REJECT,
        reason="El objetivo no corresponde a la justificacion.",
        mfa_verified=True,
        recent_auth_verified=True,
    )

    approval_context["target"].refresh_from_db()
    assert result.status == CriticalApprovalRequest.Status.REJECTED
    assert approval_context["target"].name == "Antes"


def test_expired_request_persists_terminal_state(approval_context):
    approval_request = _request(approval_context)
    CriticalApprovalRequest.objects.filter(pk=approval_request.pk).update(expires_at=timezone.now() - timedelta(seconds=1))

    with pytest.raises(ValidationError, match="caduc"):
        _approve(approval_request, approval_context["first"])

    approval_request.refresh_from_db()
    assert approval_request.status == CriticalApprovalRequest.Status.EXPIRED


def test_payload_tampering_invalidates_request(approval_context):
    approval_request = _request(approval_context)
    CriticalApprovalRequest.objects.filter(pk=approval_request.pk).update(payload={"unexpected": True})

    with pytest.raises(ValidationError, match="contenido"):
        _approve(approval_request, approval_context["first"])

    approval_request.refresh_from_db()
    assert approval_request.status == CriticalApprovalRequest.Status.INVALIDATED


def test_material_target_change_invalidates_at_execution(approval_context):
    approval_request = _request(approval_context)
    _approve(approval_request, approval_context["first"])
    approval_context["target"].name = "Cambio concurrente"
    approval_context["target"].save(update_fields=["name", "updated_at"])

    with pytest.raises(ValidationError, match="recurso objetivo cambio"):
        _approve(approval_request, approval_context["second"])

    approval_request.refresh_from_db()
    assert approval_request.status == CriticalApprovalRequest.Status.INVALIDATED


def test_revoked_approver_permission_invalidates_before_execution(approval_context):
    approval_request = _request(approval_context)
    _approve(approval_request, approval_context["first"])
    approval_context["first"].user_roles.get().role.permissions.clear()

    with pytest.raises(ValidationError, match="permiso requerido"):
        _approve(approval_request, approval_context["second"])

    approval_request.refresh_from_db()
    assert approval_request.status == CriticalApprovalRequest.Status.INVALIDATED


def test_idempotency_key_reuses_only_identical_operation(approval_context):
    first = _request(approval_context, key="same-key")
    second = _request(approval_context, key="same-key")
    assert first.pk == second.pk

    approval_context["target"].name = "Otro"
    with pytest.raises(ValidationError, match="otra operaci"):
        create_approval_request(
            actor=approval_context["requester"],
            operation_type=approval_context["policy"].operation_type,
            payload={"policy_id": approval_context["target"].pk, "expected_name": "Otro", "new_name": "Final"},
            target_label="security.SecurityPolicy",
            target_id=str(approval_context["target"].pk),
            justification="Colision intencional.",
            idempotency_key="same-key",
        )


def test_owner_may_reduce_only_reducible_policy(django_user_model, approval_context):
    owner = _user(
        django_user_model,
        "critical-owner",
        ("approvals.configure_quorum",),
        role_code="admin_general",
    )
    reduced = update_policy_quorum(
        policy_id=approval_context["policy"].pk,
        actor=owner,
        minimum_approvals=1,
        reason="Contingencia temporal aprobada por Owner.",
        mfa_verified=True,
        recent_auth_verified=True,
    )
    assert reduced.minimum_approvals == 1

    approval_context["policy"].is_reducible_by_owner = False
    approval_context["policy"].minimum_approvals = 2
    approval_context["policy"].owner_minimum = 1
    approval_context["policy"].save()
    with pytest.raises(ValidationError, match="no permite reducir"):
        update_policy_quorum(
            policy_id=approval_context["policy"].pk,
            actor=owner,
            minimum_approvals=1,
            reason="Intento no permitido.",
            mfa_verified=True,
            recent_auth_verified=True,
        )


def test_staff_access_mode_changes_only_after_two_approvals(django_user_model):
    requester = _user(django_user_model, "staff-mode-requester", ("security.manage",))
    first = _user(
        django_user_model,
        "staff-mode-first",
        ("approvals.review", "security.approve_staff_access"),
    )
    second = _user(
        django_user_model,
        "staff-mode-second",
        ("approvals.review", "security.approve_staff_access"),
    )
    ensure_default_critical_policies()
    target = SecurityPolicy.current()
    target.staff_access_mode = SecurityPolicy.StaffAccessMode.OFF
    target.trusted_staff_networks = "10.0.0.0/8"
    target.save()
    approval_request = create_approval_request(
        actor=requester,
        operation_type="security-staff-access-enforce",
        payload={
            "policy_id": target.pk,
            "from_mode": SecurityPolicy.StaffAccessMode.OFF,
            "to_mode": SecurityPolicy.StaffAccessMode.ENFORCE,
            "expected_updated_at": target.updated_at.isoformat(),
        },
        target_label="security.SecurityPolicy",
        target_id=str(target.pk),
        justification="Activacion controlada con ruta de recuperacion validada.",
        idempotency_key="staff-mode-enforce-1",
    )

    _approve(approval_request, first)
    target.refresh_from_db()
    assert target.staff_access_mode == SecurityPolicy.StaffAccessMode.OFF

    result = _approve(approval_request, second)
    target.refresh_from_db()
    assert result.status == CriticalApprovalRequest.Status.EXECUTED
    assert target.staff_access_mode == SecurityPolicy.StaffAccessMode.ENFORCE


def test_security_policy_form_creates_pending_operation_without_immediate_mode_change(
    client,
    django_user_model,
):
    requester = _user(django_user_model, "staff-form-requester", ("security.manage", "security.view"))
    _user(
        django_user_model,
        "staff-form-independent",
        ("approvals.review", "security.approve_staff_access"),
    )
    policy = SecurityPolicy.current()
    policy.staff_access_mode = SecurityPolicy.StaffAccessMode.OFF
    policy.trusted_staff_networks = "10.0.0.0/8"
    policy.save()
    client.force_login(requester)
    session = client.session
    session["vinova_2fa_verified"] = True
    session.save()

    response = client.post(
        "/dashboard/security/policy/",
        {
            "min_password_length": policy.min_password_length,
            "password_max_age_days": policy.password_max_age_days,
            "password_history_count": policy.password_history_count,
            "session_idle_minutes": policy.session_idle_minutes,
            "max_active_sessions": policy.max_active_sessions,
            "login_attempts_per_ip": policy.login_attempts_per_ip,
            "login_window_minutes": policy.login_window_minutes,
            "admin_role_level_threshold": policy.admin_role_level_threshold,
            "staff_access_mode": SecurityPolicy.StaffAccessMode.ENFORCE,
            "trusted_staff_networks": policy.trusted_staff_networks,
            "staff_access_approval_minutes": policy.staff_access_approval_minutes,
            "staff_access_request_minutes": policy.staff_access_request_minutes,
            "staff_access_change_reason": "Activacion solicitada para una ventana controlada.",
        },
    )

    policy.refresh_from_db()
    assert response.status_code == 302, response.context["form"].errors.as_json()
    assert response.url.startswith("/dashboard/approvals/"), response.url
    approval_request = CriticalApprovalRequest.objects.get(operation_type="security-staff-access-enforce")
    assert str(approval_request.public_id) in response.url
    assert approval_request.status == CriticalApprovalRequest.Status.PENDING
    assert policy.staff_access_mode == SecurityPolicy.StaffAccessMode.OFF


@pytest.mark.django_db(transaction=True)
def test_concurrent_final_approvals_execute_exactly_once(approval_context, django_user_model):
    """ES: PostgreSQL serializa la decision final y una sola ejecucion. EN: PostgreSQL serializes the final decision and one execution."""

    if connection.vendor != "postgresql":
        pytest.skip("La prueba de carrera del quorum requiere PostgreSQL.")
    approval_request = _request(approval_context)
    _approve(approval_request, approval_context["first"])
    third = _user(django_user_model, "critical-third", ("critical.review",))
    barrier = Barrier(2)

    def decide(user_id):
        close_old_connections()
        try:
            user = django_user_model.objects.get(pk=user_id)
            barrier.wait(timeout=10)
            result = decide_approval_request(
                request_id=approval_request.pk,
                actor=user,
                decision=CriticalApprovalDecision.Decision.APPROVE,
                reason="Decision final concurrente revisada.",
                mfa_verified=True,
                recent_auth_verified=True,
            )
            return result.status
        except ValidationError:
            return "closed"
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(decide, [approval_context["second"].pk, third.pk]))

    approval_request.refresh_from_db()
    assert sorted(outcomes) == ["closed", CriticalApprovalRequest.Status.EXECUTED]
    assert approval_request.status == CriticalApprovalRequest.Status.EXECUTED
    assert approval_request.execution_attempts == 1
    assert approval_request.decisions.filter(decision=CriticalApprovalDecision.Decision.APPROVE).count() == 2
