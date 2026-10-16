"""ES: Audita y normaliza documentación bilingüe de fuentes propias.

EN: Audits and normalizes bilingual documentation in first-party sources.

El modo de corrección se limita a comentarios y docstrings; excluye LITE,
dependencias, migraciones y archivos generados. El modo estricto comprueba
cabeceras y símbolos productivos complejos sin interpretar los nombres de tests
como documentación ausente.

Fix mode is limited to comments and docstrings; it excludes LITE, dependencies,
migrations, and generated files. Strict mode checks headers and complex
production symbols without treating descriptive test names as missing docs.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_PARTS = {"web_carros", "vendor", "migrations", "__pycache__", "node_modules"}
COMPLEX_LINE_THRESHOLD = 60
COMPLEX_BRANCH_THRESHOLD = 10

DOMAIN_ES = {
    "accounts": "cuentas",
    "analytics": "analítica",
    "api": "API e integraciones",
    "audit": "auditoría",
    "branches": "sucursales",
    "common": "infraestructura compartida",
    "companies": "empresa",
    "continuity": "continuidad",
    "customers": "clientes",
    "dashboard": "paneles",
    "documents": "documentos",
    "enterprise": "configuración empresarial",
    "help_center": "ayuda",
    "imports": "importaciones",
    "inventory": "inventario",
    "invoices": "facturación",
    "leads": "CRM y leads",
    "notifications": "notificaciones",
    "portal": "portal cliente",
    "post_sales": "postventa",
    "privacy": "privacidad",
    "quality": "calidad",
    "reports": "reportes",
    "sales": "ventas",
    "security_center": "seguridad",
    "sri_integration": "configuración SRI heredada",
    "vehicles": "vehículos",
}

ROLE_TEXT = {
    "admin": ("registra modelos en la administración de Django", "registers models in Django admin"),
    "apps": ("configura la aplicación Django", "configures the Django application"),
    "forms": ("define formularios y validación de entrada en backend", "defines forms and server-side input validation"),
    "models": ("define modelos persistentes, estados y restricciones", "defines persistent models, states, and constraints"),
    "selectors": ("implementa consultas de lectura conscientes de autorización", "implements authorization-aware read queries"),
    "services": ("implementa servicios de negocio y efectos transaccionales", "implements business services and transactional effects"),
    "application": ("orquesta servicios de aplicación y transacciones", "orchestrates application services and transactions"),
    "views": ("orquesta solicitudes HTTP, permisos y respuestas", "orchestrates HTTP requests, permissions, and responses"),
    "urls": ("declara el enrutamiento URL", "declares URL routing"),
    "serializers": ("serializa y valida contratos de API", "serializes and validates API contracts"),
    "permissions": ("centraliza reglas de autorización", "centralizes authorization rules"),
    "authentication": ("aplica autenticación y validación de credenciales", "enforces authentication and credential validation"),
    "middleware": ("procesa controles transversales del ciclo HTTP", "processes cross-cutting HTTP lifecycle controls"),
    "tasks": ("expone tareas asíncronas y sus límites operativos", "exposes asynchronous tasks and their operational limits"),
    "storage": ("adapta almacenamiento y ciclo de vida de archivos", "adapts storage and file lifecycle behavior"),
    "validators": ("centraliza validaciones contextuales", "centralizes contextual validation"),
    "tests": ("especifica regresiones ejecutables", "specifies executable regressions"),
}

CONTROL_NODES = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.Try,
    ast.With,
    ast.AsyncWith,
    ast.Match,
    ast.BoolOp,
    ast.comprehension,
)


@dataclass(frozen=True)
class ComplexSymbol:
    path: Path
    node: ast.AST
    parent_name: str
    lines: int
    branches: int


def tracked_files() -> list[Path]:
    """ES: Devuelve rutas versionadas. EN: Returns version-controlled paths."""

    output = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    paths = [ROOT / item.decode("utf-8") for item in output.split(b"\0") if item]
    current = Path(__file__).resolve()
    if current not in paths:
        paths.append(current)
    return paths


def _excluded(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    return bool(EXCLUDED_PARTS.intersection(relative.parts))


def _domain(path: Path) -> tuple[str, str]:
    relative = path.relative_to(ROOT)
    if relative.parts and relative.parts[0] == "apps" and len(relative.parts) > 1:
        code = relative.parts[1]
        return DOMAIN_ES.get(code, code.replace("_", " ")), code.replace("_", " ")
    if relative.parts and relative.parts[0] == "config":
        return "configuración", "configuration"
    if relative.parts and relative.parts[0] == "scripts":
        return "operación y QA", "operations and QA"
    return "pruebas integrales", "cross-domain tests"


def _module_summary(path: Path) -> tuple[str, str]:
    domain_es, domain_en = _domain(path)
    relative = path.relative_to(ROOT)
    if "tests" in relative.parts or path.name.startswith("test_"):
        role_es, role_en = ROLE_TEXT["tests"]
    elif "management" in relative.parts and "commands" in relative.parts:
        action = path.stem.replace("_", " ")
        return (
            f"Implementa el comando administrativo «{action}» para {domain_es}.",
            f"Implements the «{action}» management command for {domain_en}.",
        )
    elif path.parent.name == "api" and path.stem in {"views", "serializers", "permissions"}:
        role_es, role_en = ROLE_TEXT[path.stem]
    else:
        role_es, role_en = ROLE_TEXT.get(
            path.stem,
            (
                f"implementa el componente {path.stem.replace('_', ' ')}",
                f"implements the {path.stem.replace('_', ' ')} component",
            ),
        )
    return (
        f"Este módulo {role_es} para el dominio de {domain_es}.",
        f"This module {role_en} for the {domain_en} domain.",
    )


def python_files() -> list[Path]:
    """ES: Selecciona Python propio elegible. EN: Selects eligible first-party Python."""

    candidates = [path for path in tracked_files() if path.suffix == ".py" and not _excluded(path)]
    return [path for path in candidates if path.name != "__init__.py" or path.read_text(encoding="utf-8").strip()]


def _replace_module_docstring(path: Path) -> bool:
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    doc = ast.get_docstring(tree, clean=False)
    if not doc or ("ES:" in doc and "EN:" in doc):
        return False
    expression = tree.body[0]
    if not isinstance(expression, ast.Expr) or not isinstance(expression.value, ast.Constant):
        return False
    summary_es, summary_en = _module_summary(path)
    replacement = (
        f'"""ES: {summary_es}\n\n'
        f"EN: {summary_en}\n\n"
        f"Contexto existente / Existing context:\n{doc.strip()}\n"
        f'"""'
    )
    lines = source.splitlines(keepends=True)
    start = expression.lineno - 1
    end = expression.end_lineno
    newline = "\r\n" if "\r\n" in source else "\n"
    replacement_lines = [line + newline for line in replacement.splitlines()]
    if end == len(lines) and not source.endswith(("\n", "\r")):
        replacement_lines[-1] = replacement_lines[-1].rstrip("\r\n")
    lines[start:end] = replacement_lines
    path.write_text("".join(lines), encoding="utf-8", newline="")
    return True


def _parents(tree: ast.AST) -> dict[ast.AST, ast.AST]:
    result: dict[ast.AST, ast.AST] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            result[child] = parent
    return result


def _is_product_source(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    return "tests" not in relative.parts and not path.name.startswith("test_")


def complex_symbols(path: Path) -> list[ComplexSymbol]:
    """ES: Localiza símbolos productivos cuya complejidad exige contexto.

    EN: Finds production symbols whose complexity requires documentation context.
    """

    if not _is_product_source(path):
        return []
    tree = ast.parse(path.read_text(encoding="utf-8"))
    parents = _parents(tree)
    result = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if node.name == "Meta" or (node.name.startswith("_") and node.name not in {"__init__", "__call__"}):
            continue
        lines = node.end_lineno - node.lineno + 1
        branches = sum(isinstance(child, CONTROL_NODES) for child in ast.walk(node))
        if lines < COMPLEX_LINE_THRESHOLD and branches < COMPLEX_BRANCH_THRESHOLD:
            continue
        parent = parents.get(node)
        parent_name = parent.name if isinstance(parent, ast.ClassDef) else ""
        result.append(ComplexSymbol(path, node, parent_name, lines, branches))
    return result


def _humanize(name: str) -> str:
    words = re.sub(r"(?<!^)(?=[A-Z])", " ", name).replace("_", " ")
    return " ".join(words.split()).lower()


def _symbol_summary(symbol: ComplexSymbol, source: str) -> tuple[str, str]:
    node = symbol.node
    domain_es, domain_en = _domain(symbol.path)
    name = _humanize(node.name)
    owner = f" de {symbol.parent_name}" if symbol.parent_name else ""
    owner_en = f" on {symbol.parent_name}" if symbol.parent_name else ""
    if isinstance(node, ast.ClassDef):
        es = f"Agrupa el componente «{name}» del dominio de {domain_es} y sus reglas relacionadas."
        en = f"Groups the «{name}» component and its related rules in the {domain_en} domain."
    elif node.name in {"get", "post", "put", "patch", "delete", "dispatch"}:
        es = f"Procesa solicitudes {node.name.upper()}{owner} aplicando el flujo del dominio de {domain_es}."
        en = f"Processes {node.name.upper()} requests{owner_en} using the {domain_en} domain flow."
    elif node.name in {"clean", "validate", "is_valid"} or node.name.startswith("validate_"):
        es = f"Valida y normaliza «{name}» antes de permitir efectos en {domain_es}."
        en = f"Validates and normalizes «{name}» before allowing effects in {domain_en}."
    elif node.name in {"handle", "main"}:
        es = f"Orquesta «{symbol.path.stem.replace('_', ' ')}» con fallos controlados para {domain_es}."
        en = f"Orchestrates «{symbol.path.stem.replace('_', ' ')}» with controlled failures for {domain_en}."
    else:
        es = f"Ejecuta la operación «{name}» dentro del dominio de {domain_es}."
        en = f"Executes the «{name}» operation within the {domain_en} domain."

    segment = ast.get_source_segment(source, node) or ""
    controls_es = []
    controls_en = []
    if "transaction.atomic" in segment or "select_for_update" in segment:
        controls_es.append("conserva atomicidad y bloqueos explícitos")
        controls_en.append("preserves atomicity and explicit locking")
    if any(token in segment for token in ("PermissionDenied", "has_perm", "require_perm", "can_")):
        controls_es.append("aplica autorización en backend")
        controls_en.append("enforces server-side authorization")
    if "audit_log" in segment:
        controls_es.append("registra efectos auditables")
        controls_en.append("records auditable effects")
    if "ValidationError" in segment or "is_valid" in segment:
        controls_es.append("rechaza estados o entradas inválidas")
        controls_en.append("rejects invalid input or state")
    if controls_es:
        es += " Además, " + ", ".join(controls_es) + "."
        en += " It also " + ", ".join(controls_en) + "."
    return es, en


def _insert_complex_docstrings(path: Path) -> int:
    source = path.read_text(encoding="utf-8")
    missing = [symbol for symbol in complex_symbols(path) if not ast.get_docstring(symbol.node, clean=False)]
    if not missing:
        return 0
    lines = source.splitlines(keepends=True)
    newline = "\r\n" if "\r\n" in source else "\n"
    for symbol in sorted(missing, key=lambda item: item.node.body[0].lineno, reverse=True):
        first_statement = symbol.node.body[0]
        indent = " " * first_statement.col_offset
        summary_es, summary_en = _symbol_summary(symbol, source)
        doc_lines = [
            f'{indent}"""ES: {summary_es}{newline}',
            f"{newline}",
            f"{indent}EN: {summary_en}{newline}",
            f'{indent}"""{newline}',
            newline,
        ]
        lines[first_statement.lineno - 1 : first_statement.lineno - 1] = doc_lines
    path.write_text("".join(lines), encoding="utf-8", newline="")
    return len(missing)


def _header_paths() -> dict[str, list[Path]]:
    tracked = tracked_files()
    return {
        "html": [path for path in tracked if path.suffix == ".html" and "templates" in path.relative_to(ROOT).parts and not _excluded(path)],
        "css": [path for path in tracked if path.suffix == ".css" and not _excluded(path)],
        "js": [path for path in tracked if path.suffix == ".js" and not _excluded(path)],
    }


def _normalize_web_header(path: Path, kind: str) -> bool:
    text = path.read_text(encoding="utf-8")
    first_lines = "\n".join(text.splitlines()[:8])
    if "ES:" in first_lines and "EN:" in first_lines:
        return False
    label = path.relative_to(ROOT).with_suffix("").as_posix()
    descriptions = {
        "html": (
            f"Renderiza la interfaz {label}; permisos y datos se resuelven en backend.",
            f"Renders the {label} interface; permissions and data are resolved server-side.",
            "{# ES: %s #}\n{# EN: %s #}\n",
        ),
        "css": (
            f"Define estilos de {label}, incluidos estados y adaptación responsive.",
            f"Defines {label} styles, including states and responsive behavior.",
            "/* ES: %s */\n/* EN: %s */\n",
        ),
        "js": (
            f"Implementa interacción de navegador para {label}; backend conserva la autoridad.",
            f"Implements browser interaction for {label}; the backend remains authoritative.",
            "/* ES: %s */\n/* EN: %s */\n",
        ),
    }
    es, en, template = descriptions[kind]
    header = template % (es, en)
    lines = text.splitlines(keepends=True)
    if kind == "html" and lines and lines[0].lstrip().startswith("{# VINOVA template:"):
        lines = lines[1:]
    elif kind in {"css", "js"} and lines and lines[0].lstrip().startswith("/* VINOVA"):
        lines = lines[1:]
    path.write_text(header + "".join(lines).lstrip("\r\n"), encoding="utf-8", newline="")
    return True


def audit() -> dict[str, object]:
    """ES: Calcula cobertura reproducible. EN: Calculates reproducible coverage."""

    py_files = python_files()
    module_missing = []
    complex_missing = []
    complex_total = 0
    for path in py_files:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        doc = ast.get_docstring(tree, clean=False) or ""
        if "ES:" not in doc or "EN:" not in doc:
            module_missing.append(path.relative_to(ROOT).as_posix())
        symbols = complex_symbols(path)
        complex_total += len(symbols)
        complex_missing.extend(
            f"{path.relative_to(ROOT).as_posix()}:{symbol.node.lineno}:{symbol.node.name}"
            for symbol in symbols
            if not ast.get_docstring(symbol.node, clean=False)
        )
    web_missing = {}
    web_counts = {}
    for kind, paths in _header_paths().items():
        web_counts[kind] = len(paths)
        web_missing[kind] = [
            path.relative_to(ROOT).as_posix()
            for path in paths
            if not {"ES:", "EN:"}.issubset(set(re.findall(r"(?:ES:|EN:)", "\n".join(path.read_text(encoding="utf-8").splitlines()[:8]))))
        ]
    return {
        "python_modules": len(py_files),
        "python_module_headers_missing": module_missing,
        "complex_symbols": complex_total,
        "complex_docstrings_missing": complex_missing,
        "web_files": web_counts,
        "web_headers_missing": web_missing,
        "thresholds": {"lines": COMPLEX_LINE_THRESHOLD, "branches": COMPLEX_BRANCH_THRESHOLD},
    }


def main() -> int:
    """ES: Ejecuta corrección opcional y auditoría. EN: Runs optional fixes and audit."""

    parser = argparse.ArgumentParser()
    parser.add_argument("--fix-headers", action="store_true")
    parser.add_argument("--fix-complex-docstrings", action="store_true")
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    changes = {"python_headers": 0, "complex_docstrings": 0, "web_headers": 0}
    if args.fix_headers:
        changes["python_headers"] = sum(_replace_module_docstring(path) for path in python_files())
        for kind, paths in _header_paths().items():
            changes["web_headers"] += sum(_normalize_web_header(path, kind) for path in paths)
    if args.fix_complex_docstrings:
        changes["complex_docstrings"] = sum(_insert_complex_docstrings(path) for path in python_files())

    report = audit()
    report["changes"] = changes
    print(json.dumps(report, ensure_ascii=False, indent=2))
    missing = bool(report["python_module_headers_missing"] or report["complex_docstrings_missing"])
    missing = missing or any(report["web_headers_missing"].values())
    return 1 if args.strict and missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
