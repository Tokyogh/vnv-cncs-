from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DashboardProfile:
    code: str
    name: str
    url_name: str
    description: str


DASHBOARD_PROFILES = {
    "admin": DashboardProfile(
        code="admin",
        name="Administración general",
        url_name="dashboard:admin_home",
        description="Control global de empresa, staff, sucursales, operación y seguridad.",
    ),
    "branch": DashboardProfile(
        code="branch",
        name="Administración de sucursal",
        url_name="dashboard:branch_home",
        description="Gestión diaria de una concesionaria, bodega o centro de atención.",
    ),
    "commercial": DashboardProfile(
        code="commercial",
        name="Gerencia comercial",
        url_name="dashboard:commercial_home",
        description="Seguimiento comercial, oportunidades, reservas y ventas.",
    ),
    "seller": DashboardProfile(
        code="seller",
        name="Ventas y atención",
        url_name="dashboard:seller_home",
        description="Trabajo diario de asesores, clientes, cotizaciones y reservas.",
    ),
    "inventory": DashboardProfile(
        code="inventory",
        name="Inventario y bodega",
        url_name="dashboard:inventory_home",
        description="Control de artículos, stock, movimientos y alertas por sucursal.",
    ),
    "billing": DashboardProfile(
        code="billing",
        name="Facturación y documentos",
        url_name="dashboard:billing_home",
        description="Ventas listas para facturar, pagos, comprobantes y documentación privada.",
    ),
    "support": DashboardProfile(
        code="support",
        name="Atención al cliente",
        url_name="dashboard:support_home",
        description="Clientes, postventa, documentos y comunicaciones internas.",
    ),
    "marketing": DashboardProfile(
        code="marketing",
        name="Catálogo y marketing",
        url_name="dashboard:marketing_home",
        description="Contenido comercial, vehículos publicables, multimedia y recursos reutilizables.",
    ),
    "auditor": DashboardProfile(
        code="auditor",
        name="Auditoría y lectura",
        url_name="dashboard:auditor_home",
        description="Vista controlada de operaciones, documentos, reportes y trazabilidad.",
    ),
    "worker": DashboardProfile(
        code="worker",
        name="Panel operativo",
        url_name="dashboard:worker_home",
        description="Panel interno mínimo ajustado a los permisos disponibles.",
    ),
    "client": DashboardProfile(
        code="client",
        name="Panel de usuario",
        url_name="accounts:profile",
        description="Experiencia privada de usuario/cliente, separada de la operación interna.",
    ),
}


ADMIN_ROLE_CODES = {"superadmin", "admin_general"}
BRANCH_ROLE_CODES = {"admin_sucursal"}
COMMERCIAL_ROLE_CODES = {"gerente_comercial"}
SELLER_ROLE_CODES = {"vendedor"}
INVENTORY_ROLE_CODES = {"jefe_inventario", "bodega"}
BILLING_ROLE_CODES = {"facturacion"}
SUPPORT_ROLE_CODES = {"asesor_postventa", "soporte_cliente"}
MARKETING_ROLE_CODES = {"marketing"}
AUDITOR_ROLE_CODES = {"auditor"}
CLIENT_ROLE_CODES = {"cliente"}


ROLE_PRIORITY = [
    ("admin", ADMIN_ROLE_CODES),
    ("branch", BRANCH_ROLE_CODES),
    ("commercial", COMMERCIAL_ROLE_CODES),
    ("seller", SELLER_ROLE_CODES),
    ("inventory", INVENTORY_ROLE_CODES),
    ("billing", BILLING_ROLE_CODES),
    ("support", SUPPORT_ROLE_CODES),
    ("marketing", MARKETING_ROLE_CODES),
    ("auditor", AUDITOR_ROLE_CODES),
    ("client", CLIENT_ROLE_CODES),
]


def dashboard_profile_for_user(user) -> DashboardProfile:
    """Return the dashboard experience that best fits the user's active roles.

    Vinova Pro intentionally does not expose a single generic dashboard to every
    role. Users can hold several roles, so the highest-impact business profile is
    selected first. Module access is still enforced by permissions in each view;
    this function only chooses the landing experience.
    """

    if not getattr(user, "is_authenticated", False):
        return DASHBOARD_PROFILES["client"]
    if getattr(user, "is_superuser", False):
        return DASHBOARD_PROFILES["admin"]

    role_codes = set(user.role_codes())

    if role_codes & ADMIN_ROLE_CODES and (user.can_manage_users or user.can_manage_companies or user.can_manage_branches):
        return DASHBOARD_PROFILES["admin"]
    if role_codes & BRANCH_ROLE_CODES and (user.can_manage_branches or user.can_view_internal_vehicles or user.can_view_inventory):
        return DASHBOARD_PROFILES["branch"]
    if role_codes & COMMERCIAL_ROLE_CODES and user.can_access_sales:
        return DASHBOARD_PROFILES["commercial"]
    if role_codes & SELLER_ROLE_CODES and user.can_access_sales:
        return DASHBOARD_PROFILES["seller"]
    if role_codes & INVENTORY_ROLE_CODES and user.can_view_inventory:
        return DASHBOARD_PROFILES["inventory"]
    if role_codes & BILLING_ROLE_CODES and (user.can_issue_invoices or user.can_manage_documents or user.can_confirm_sales):
        return DASHBOARD_PROFILES["billing"]
    if role_codes & SUPPORT_ROLE_CODES and (user.can_view_customers or user.can_view_notifications):
        return DASHBOARD_PROFILES["support"]
    if role_codes & MARKETING_ROLE_CODES and (user.can_manage_vehicles or user.can_publish_vehicles):
        return DASHBOARD_PROFILES["marketing"]
    if role_codes & AUDITOR_ROLE_CODES and (user.can_view_reports or user.can_view_audit or user.can_view_documents):
        return DASHBOARD_PROFILES["auditor"]
    if role_codes & CLIENT_ROLE_CODES and not getattr(user, "can_access_internal_panel", False):
        return DASHBOARD_PROFILES["client"]

    if getattr(user, "can_access_internal_panel", False):
        return DASHBOARD_PROFILES["worker"]
    return DASHBOARD_PROFILES["client"]
