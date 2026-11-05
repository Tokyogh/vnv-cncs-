#!/usr/bin/env python3
"""ES: Genera el inventario reproducible de superficies HTTP de VINOVA.

EN: Generates VINOVA's reproducible HTTP surface inventory.
"""

from __future__ import annotations

import csv
import inspect
import json
import os
import sys
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.test")
os.environ.setdefault("VINOVA_QA_IGNORE_PROJECT_ENV", "1")

import django  # noqa: E402

django.setup()

from django.urls import URLPattern, URLResolver, get_resolver  # noqa: E402
from django.views.generic import RedirectView  # noqa: E402


VIEWPORTS = (
    "320x640",
    "360x800",
    "375x812",
    "390x844",
    "430x932",
    "768x1024",
    "1024x768",
    "1440x900",
)


def _iter_patterns(patterns, *, prefix="", namespaces=()):
    """ES: Aplana resolvers sin resolver parámetros. EN: Flattens resolvers without resolving parameters."""

    for item in patterns:
        route = f"{prefix}{item.pattern}"
        if isinstance(item, URLResolver):
            namespace = item.namespace or item.app_name
            yield from _iter_patterns(
                item.url_patterns,
                prefix=route,
                namespaces=(*namespaces, namespace) if namespace else namespaces,
            )
        elif isinstance(item, URLPattern):
            yield item, route, namespaces


def _kind(route: str, callback, view_class) -> tuple[str, str]:
    lowered = route.casefold()
    module = getattr(callback, "__module__", "").casefold()
    name = (getattr(callback, "__name__", "") or "").casefold()
    if lowered.startswith("api/") or ".api." in module or module.startswith("apps.api"):
        return "api_json", "Endpoint JSON/API; no es una pantalla HTML."
    if lowered.startswith("webhooks/"):
        return "webhook", "Callback máquina a máquina; no es navegable."
    if lowered.startswith("health/"):
        return "health", "Probe operativo; no es interfaz de usuario."
    if view_class and issubclass(view_class, RedirectView):
        return "redirect", "Redirección técnica sin pantalla propia."
    if any(token in lowered or token in name for token in ("download", "export", "schema")):
        return "binary_or_schema", "Descarga, exportación o esquema; no produce pantalla HTML estable."
    try:
        callback_source = inspect.getsource(callback)
    except (OSError, TypeError):
        callback_source = ""
    if "@require_POST" in callback_source or '@require_http_methods(["POST"])' in callback_source:
        return "post_action", "Acción sin método GET navegable."
    if view_class and not callable(getattr(view_class, "get", None)):
        return "post_action", "Acción sin método GET navegable."
    return "html", "Pantalla HTML candidata a captura."


def _role(route: str) -> str:
    lowered = route.casefold()
    if lowered.startswith("mi-cuenta/"):
        return "cliente"
    if lowered.startswith("admin/"):
        return "owner"
    if lowered.startswith("dashboard/") or lowered.startswith(("companies/", "branches/", "leads/")):
        return "staff_segun_permiso"
    return "invitado_o_autenticado_segun_vista"


def collect_inventory() -> list[dict[str, object]]:
    """ES: Clasifica cada patrón, rol y gate. EN: Classifies every pattern, role, and gate."""

    rows = []
    for index, (pattern, raw_route, namespaces) in enumerate(_iter_patterns(get_resolver().url_patterns), 1):
        callback = pattern.callback
        view_class = getattr(callback, "view_class", None)
        kind, justification = _kind(raw_route, callback, view_class)
        route = "/" + raw_route.lstrip("^")
        full_name = ":".join((*namespaces, pattern.name)) if pattern.name else ":".join(namespaces)
        module = getattr(callback, "__module__", "")
        template_name = getattr(view_class, "template_name", "") if view_class else ""
        permission = getattr(view_class, "permission_code", "") if view_class else ""
        optional_module = getattr(view_class, "module_code", "") if view_class else ""
        dynamic = "<" in route or "(?P<" in route
        rows.append(
            {
                "id": f"UI-{index:04d}",
                "route_template": route,
                "url_name": full_name,
                "callback": f"{module}.{getattr(callback, '__name__', callback.__class__.__name__)}",
                "template": str(template_name or ""),
                "kind": kind,
                "module": module.split(".")[1] if module.startswith("apps.") else module.split(".")[0],
                "role": _role(raw_route),
                "permission": str(permission or ""),
                "feature_flag": str(optional_module or ""),
                "dynamic_parameters": dynamic,
                "state": "normal",
                "result": "BLOCKED" if kind == "html" and dynamic else ("NOT_EXECUTED" if kind == "html" else "NOT_APPLICABLE"),
                "justification": justification,
                "viewports": list(VIEWPORTS) if kind == "html" else [],
            }
        )
    return rows


def write_inventory(output_dir: Path) -> None:
    """ES: Escribe JSON, CSV y resumen Markdown. EN: Writes JSON, CSV, and a Markdown summary."""

    output_dir.mkdir(parents=True, exist_ok=True)
    routes = collect_inventory()
    matrix = [
        {
            **{key: value for key, value in route.items() if key != "viewports"},
            "viewport": viewport or "N/A",
            "capture": "",
        }
        for route in routes
        for viewport in (route["viewports"] or [""])
    ]
    (output_dir / "inventario-rutas.json").write_text(
        json.dumps({"schema": 1, "routes": routes}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    fields = list(matrix[0]) if matrix else []
    with (output_dir / "matriz-cobertura.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(matrix)
    kinds = Counter(str(item["kind"]) for item in routes)
    results = Counter(str(item["result"]) for item in matrix)
    summary = [
        "# Inventario generado de interfaces",
        "",
        "Este archivo se regenera; la explicación y navegación están en `README.md`.",
        "",
        f"- patrones URL totales: **{len(routes)}**;",
        f"- candidatos HTML: **{kinds['html']}**;",
        f"- filas de matriz: **{len(matrix)}**;",
        "- resultados iniciales: " + ", ".join(f"{key}={value}" for key, value in sorted(results.items())) + ";",
        "- exclusiones: " + ", ".join(f"{key}={value}" for key, value in sorted(kinds.items()) if key != "html") + ".",
        "",
        "La presencia en el inventario no equivale a captura ejecutada.",
        "",
    ]
    (output_dir / "INVENTARIO_GENERADO.md").write_text("\n".join(summary), encoding="utf-8")


if __name__ == "__main__":
    write_inventory(Path("docs/capturas-responsive"))
