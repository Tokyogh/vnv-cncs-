"""ES: Conserva el acceso R6 al introducir visibilidad analítica granular.

EN: Preserves R6 access while introducing granular analytics visibility.
"""

from django.db import migrations


SECTION_PERMISSIONS = (
    ("analytics.view_executive", "Consultar resumen ejecutivo"),
    ("analytics.view_sales", "Consultar analítica de ventas"),
    ("analytics.view_revenue", "Consultar ingresos y cobros"),
    ("analytics.view_costs", "Consultar costes registrados"),
    ("analytics.view_profitability", "Consultar rentabilidad"),
    ("analytics.view_inventory", "Consultar inventario analítico"),
    ("analytics.view_crm", "Consultar CRM analítico"),
    ("analytics.view_billing", "Consultar facturación analítica"),
    ("analytics.view_global", "Consultar analítica global de sucursales"),
)


def add_analytics_visibility_permissions(apps, schema_editor):
    PermissionCode = apps.get_model("accounts", "PermissionCode")
    Role = apps.get_model("accounts", "Role")
    legacy_permission, _ = PermissionCode.objects.update_or_create(
        code="analytics.view",
        defaults={"module": "analytics", "name": "Ver analítica comercial"},
    )
    PermissionCode.objects.update_or_create(
        code="analytics.export",
        defaults={"module": "analytics", "name": "Exportar datasets comerciales y BI"},
    )
    created_permissions = []
    for code, name in SECTION_PERMISSIONS:
        permission, _ = PermissionCode.objects.update_or_create(
            code=code,
            defaults={"module": "analytics", "name": name},
        )
        created_permissions.append(permission)
    manage_permission, _ = PermissionCode.objects.update_or_create(
        code="analytics.manage_visibility",
        defaults={"module": "analytics", "name": "Administrar visibilidad analítica"},
    )
    for role in Role.objects.filter(permissions=legacy_permission).distinct():
        role.permissions.add(*created_permissions)
    for role in Role.objects.filter(code__in=("superadmin", "admin_general")):
        role.permissions.add(manage_permission)


class Migration(migrations.Migration):
    dependencies = [("accounts", "0007_clientinvitation_delivery_status_and_more")]
    operations = [migrations.RunPython(add_analytics_visibility_permissions, migrations.RunPython.noop)]
