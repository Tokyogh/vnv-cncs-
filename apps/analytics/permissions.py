"""ES: Centraliza la visibilidad granular de inteligencia empresarial.

EN: Centralizes granular business-intelligence visibility.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass


ANALYTICS_SECTION_PERMISSIONS = {
    "executive": "analytics.view_executive",
    "sales": "analytics.view_sales",
    "revenue": "analytics.view_revenue",
    "costs": "analytics.view_costs",
    "profitability": "analytics.view_profitability",
    "inventory": "analytics.view_inventory",
    "crm": "analytics.view_crm",
    "billing": "analytics.view_billing",
}
ANALYTICS_GLOBAL_PERMISSION = "analytics.view_global"
ANALYTICS_MANAGE_PERMISSION = "analytics.manage_visibility"
ANALYTICS_VISIBILITY_OPTIONS = (
    ("analytics.view_executive", "Resumen ejecutivo", "Indicadores consolidados de dirección."),
    ("analytics.view_sales", "Ventas", "Volumen, estados y evolución de ventas."),
    ("analytics.view_revenue", "Ingresos y cobros", "Importes vendidos, cobros y saldos pendientes."),
    ("analytics.view_costs", "Costes", "Costes directos registrados en inventario."),
    ("analytics.view_profitability", "Rentabilidad", "Márgenes calculados sobre costes verificables."),
    ("analytics.view_inventory", "Inventario", "Antigüedad, unidades, rotación y stock bajo."),
    ("analytics.view_crm", "CRM", "Embudo, leads, clientes y rendimiento por responsable."),
    ("analytics.view_billing", "Facturación", "Estados e importes de documentos comerciales y tributarios."),
    ("analytics.view_global", "Comparativo de sucursales", "Desgloses entre sucursales solo con asignación global."),
    ("analytics.export", "Exportar reportes", "Descarga únicamente los dominios que el rol puede consultar."),
)


@dataclass(frozen=True)
class AnalyticsVisibility:
    executive: bool = False
    sales: bool = False
    revenue: bool = False
    costs: bool = False
    profitability: bool = False
    inventory: bool = False
    crm: bool = False
    billing: bool = False
    global_branches: bool = False
    export: bool = False
    manage_visibility: bool = False

    @property
    def has_sections(self) -> bool:
        return any(
            (
                self.executive,
                self.sales,
                self.revenue,
                self.costs,
                self.profitability,
                self.inventory,
                self.crm,
                self.billing,
            )
        )

    def as_context(self) -> dict[str, bool]:
        return {**asdict(self), "has_sections": self.has_sections}


def analytics_visibility_for(user) -> AnalyticsVisibility:
    """Resolve current section grants from active role assignments."""

    if not getattr(user, "is_authenticated", False) or not getattr(user, "is_active", False):
        return AnalyticsVisibility()
    if getattr(user, "is_superuser", False):
        return AnalyticsVisibility(
            executive=True,
            sales=True,
            revenue=True,
            costs=True,
            profitability=True,
            inventory=True,
            crm=True,
            billing=True,
            global_branches=True,
            export=True,
            manage_visibility=True,
        )

    assignments = user.active_role_assignments()
    permission_codes = set(assignments.values_list("role__permissions__code", flat=True).distinct())
    global_branches = ANALYTICS_GLOBAL_PERMISSION in permission_codes and assignments.filter(
        branch__isnull=True,
        role__permissions__code=ANALYTICS_GLOBAL_PERMISSION,
    ).exists()
    values = {
        field: permission in permission_codes
        for field, permission in ANALYTICS_SECTION_PERMISSIONS.items()
    }
    return AnalyticsVisibility(
        **values,
        global_branches=global_branches,
        export="analytics.export" in permission_codes,
        manage_visibility=ANALYTICS_MANAGE_PERMISSION in permission_codes,
    )


def restrict_analytics_payload(data: dict, visibility: AnalyticsVisibility) -> dict:
    """Remove unauthorized BI sections before a response or template sees them."""

    result = dict(data)
    metrics = dict(result.get("metrics", {}))
    crm_metrics = {
        "total", "open", "won", "lost", "conversion", "close_rate", "overdue",
        "quotes", "test_drives", "interactions", "customers", "activities",
        "active_prospects", "reservations", "derived_sales", "linked_customers",
    }
    sales_metrics = {"sales_count"}
    revenue_metrics = {"sales_total", "payments_total", "balance_total", "previous_sales_total", "sales_change"}
    inventory_metrics = {"stock_records", "stock_units", "low_stock"}
    allowed_metrics = set()
    if visibility.crm:
        allowed_metrics.update(crm_metrics)
    if visibility.sales:
        allowed_metrics.update(sales_metrics)
    if visibility.revenue:
        allowed_metrics.update(revenue_metrics)
    if visibility.inventory:
        allowed_metrics.update(inventory_metrics)
    result["metrics"] = {key: value for key, value in metrics.items() if key in allowed_metrics}

    if visibility.executive:
        summary = dict(result.get("executive_summary", {}))
        summary["cards"] = [
            {key: value for key, value in card.items() if key != "requires"}
            for card in summary.get("cards", [])
            if all(getattr(visibility, requirement, False) for requirement in card.get("requires", ()))
        ]
        if not visibility.revenue:
            summary.pop("sales_change", None)
            summary.pop("comparison_basis", None)
        result["executive_summary"] = summary
    else:
        result.pop("executive_summary", None)

    if not visibility.crm:
        for key in (
            "funnel", "vehicles", "cities", "sources", "source_chart", "advisors",
            "recent_leads", "recent_activity",
            "sales_by_advisor", "crm_stages", "crm_stage_summary", "customer_statuses",
            "activity_by_type", "crm_traceability",
        ):
            result.pop(key, None)
    if not visibility.inventory:
        result.pop("vehicle_inventory", None)
        result.pop("stock_flow", None)
    if not (visibility.costs and visibility.profitability):
        result.pop("inventory_profitability", None)
    if not visibility.billing:
        for key in (
            "billing_summary",
            "invoice_statuses",
            "invoice_types",
            "tax_statuses",
            "billing_traceability",
        ):
            result.pop(key, None)
    if not visibility.sales:
        result.pop("sales_trend", None)
        result.pop("monthly_sales_trend", None)
        result.pop("trend_granularity", None)
        result.pop("trend_granularity_label", None)
        result.pop("branch_performance", None)
        for key in (
            "operations_by_status",
            "operations_by_kind",
            "top_sold_vehicles",
            "sales_by_segment",
            "reservation_conversion",
            "sales_by_advisor",
        ):
            result.pop(key, None)
    else:
        if not visibility.revenue:
            result["sales_trend"] = [
                {key: value for key, value in row.items() if key != "total"}
                for row in result.get("sales_trend", [])
            ]
            result["monthly_sales_trend"] = [
                {key: value for key, value in row.items() if key != "total"}
                for row in result.get("monthly_sales_trend", [])
            ]
            branch_performance = [
                {key: value for key, value in row.items() if key != "total"}
                for row in result.get("branch_performance", [])
            ]
            # ES: Al ocultar importes también se elimina el orden monetario,
            # que revelaría una clasificación de ingresos por inferencia.
            # EN: Hiding amounts also removes monetary ordering, which would
            # reveal a revenue ranking by inference.
            result["branch_performance"] = sorted(
                branch_performance,
                key=lambda row: (-row.get("sales", 0), row.get("branch__name", "")),
            )
            for key, count_field, label_field in (
                ("sales_by_advisor", "sales", "display"),
                ("top_sold_vehicles", "units", "vehicle__model__name"),
                ("sales_by_segment", "units", "segment"),
            ):
                rows = [
                    {field: value for field, value in row.items() if field != "total"}
                    for row in result.get(key, [])
                ]
                result[key] = sorted(
                    rows,
                    key=lambda row: (-row.get(count_field, 0), row.get(label_field, "")),
                )
        if not visibility.global_branches:
            result.pop("branch_performance", None)
    if not visibility.crm:
        result.pop("sales_by_advisor", None)
    result["analytics_access"] = visibility.as_context()
    return result
