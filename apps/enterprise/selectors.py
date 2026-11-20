"""ES: Este módulo implementa consultas de lectura conscientes de autorización para el dominio de configuración empresarial.

EN: This module implements authorization-aware read queries for the enterprise domain.

Contexto existente / Existing context:
Read queries and authorization-aware selectors for the enterprise domain.
"""

from __future__ import annotations

from django.db.models import Count

from apps.companies.models import Company
from apps.enterprise.models import ApprovalPolicy, CompanyPublicSettings


def branch_onboarding_progress(branch):
    """ES: Calcula preparación desde datos existentes, sin crear registros.

    EN: Calculates readiness from existing data without creating records.
    """

    from apps.accounts.models import UserRole
    from apps.appointments.models import AppointmentAvailability
    from apps.inventory.models import BranchStock
    from apps.notifications.models import NotificationTemplate
    from apps.sri_integration.models import SriEstablishment
    from apps.vehicles.models import Vehicle

    active_assignments = UserRole.objects.filter(
        branch=branch,
        is_active=True,
        user__is_active=True,
        role__is_active=True,
    )
    worker_count = active_assignments.values("user_id").distinct().count()
    role_count = active_assignments.filter(role__permissions__isnull=False).values("role_id").distinct().count()
    stock_count = BranchStock.objects.filter(branch=branch).count()
    vehicle_count = Vehicle.objects.filter(branch=branch, is_deleted=False).exclude(status=Vehicle.Status.ARCHIVED).count()
    appointment_count = AppointmentAvailability.objects.filter(branch=branch, is_active=True).count()
    template_count = NotificationTemplate.objects.filter(is_deleted=False, is_active=True).count()
    sri_count = SriEstablishment.objects.filter(branch=branch, is_active=True).count()
    services = branch.public_services
    checklist = [
        {"code": "branch_data", "label": "Datos de sede", "description": "Dirección, horario y al menos un canal de contacto.", "complete": bool(branch.address and branch.opening_hours and (branch.phone or branch.email)), "count": None, "url_name": "branches:update", "url_pk": branch.pk, "optional": False},
        {"code": "workers", "label": "Trabajadores", "description": "Cuentas activas asignadas expresamente a la sucursal.", "complete": worker_count > 0, "count": worker_count, "url_name": "accounts:user_list", "optional": False},
        {"code": "permissions", "label": "Permisos", "description": "Roles activos con permisos y alcance de sucursal.", "complete": role_count > 0, "count": role_count, "url_name": "accounts:user_list", "optional": False},
        {"code": "inventory", "label": "Inventario", "description": "Registros de stock creados para la sede.", "complete": stock_count > 0, "count": stock_count, "url_name": "inventory_internal:list", "optional": False},
        {"code": "vehicles", "label": "Vehículos", "description": "Vehículos no archivados asignados a la sede.", "complete": vehicle_count > 0, "count": vehicle_count, "url_name": "vehicles_internal:list", "optional": False},
        {"code": "services", "label": "Servicios", "description": "Servicios reales configurados en la ficha de sucursal.", "complete": bool(services), "count": len(services), "url_name": "branches:update", "url_pk": branch.pk, "optional": False},
        {"code": "appointments", "label": "Citas", "description": "Al menos una ventana activa de atención.", "complete": appointment_count > 0, "count": appointment_count, "url_name": "appointments_internal:config", "optional": False},
        {"code": "communications", "label": "Comunicaciones", "description": "Plantillas activas reutilizables por personal autorizado.", "complete": template_count > 0, "count": template_count, "url_name": "notifications_internal:templates", "optional": False},
        {"code": "sri", "label": "Configuración tributaria SRI", "description": "Establecimiento y punto de emisión vinculados; módulo opcional.", "complete": sri_count > 0, "count": sri_count, "url_name": "sri_integration:establishments", "optional": True},
    ]
    required = [item for item in checklist if not item["optional"]]
    completed = sum(item["complete"] for item in required)
    return {
        "branch": branch,
        "checklist": checklist,
        "completed": completed,
        "required_total": len(required),
        "percent": round(completed / len(required) * 100) if required else 100,
    }


def get_primary_company():
    companies = Company.objects.select_related("public_settings")
    return companies.filter(is_active=True).order_by("id").first() or companies.order_by("id").first()


def get_public_settings(company):
    settings, _ = CompanyPublicSettings.objects.get_or_create(company=company)
    return settings


def get_enterprise_overview():
    company = get_primary_company()
    if not company:
        return {"company": None, "public_settings": None, "sri_configuration": None, "approval_policies": []}
    public_settings = get_public_settings(company)
    sri_config = getattr(company, "sri_configuration", None)
    policies = ApprovalPolicy.objects.filter(company=company).prefetch_related("applies_to_roles").annotate(role_count=Count("applies_to_roles"))
    return {"company": company, "public_settings": public_settings, "sri_configuration": sri_config, "approval_policies": policies}


def approval_policy_queryset(company):
    return ApprovalPolicy.objects.filter(company=company).prefetch_related("applies_to_roles").order_by("action")
