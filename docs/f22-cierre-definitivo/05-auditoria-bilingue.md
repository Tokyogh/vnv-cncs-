# F22.5 — Auditoría bilingüe global

Fecha: 2026-11-05.

## Resultado

```text
python scripts/audit_bilingual_documentation.py --strict
```

```json
{
  "python_modules": 648,
  "python_module_headers_missing": [],
  "complex_symbols": 185,
  "complex_docstrings_missing": [],
  "web_files": {"html": 232, "css": 54, "js": 7},
  "web_headers_missing": {"html": [], "css": [], "js": []},
  "operation_files": 72,
  "operation_headers_missing": [],
  "internal_sections_missing": {"html": [], "css": [], "js": [], "operations": []},
  "css_comments_unbalanced": []
}
```

Salida `0` con `--strict`. No quedan omisiones de cabecera, docstring complejo,
sección interna ni comentarios CSS desbalanceados.

## Corrección aplicada

Solo se añadieron secciones internas bilingües ES/EN en:

- `installer/windows_demo/build.ps1`;
- `installer/windows_demo/runtime/Common.ps1`.

No se modificó lógica, rutas, dependencias, permisos ni comportamiento del
instalador. Ambos scripts parsean correctamente:

```text
PARSE_OK installer/windows_demo/build.ps1
PARSE_OK installer/windows_demo/runtime/Common.ps1
```

## Alcance

La auditoría cubre fuentes propias versionadas: Python, HTML, CSS, JavaScript,
scripts de operación, configuración y plantillas. No certifica documentación
externa, licencias de terceros ni contenido de `web_carros/` (excluido).
