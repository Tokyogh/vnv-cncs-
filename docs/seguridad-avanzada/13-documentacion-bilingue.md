# F13 — Documentación bilingüe integral del código

Fecha de evidencia local: 2026-10-16

## Criterio

La documentación interna usa español primero e inglés después. Se preservan shebangs, imports futuros, `DOCTYPE`, sintaxis de Django, parsers y comportamiento. Se excluyen dependencias, `static/vendor/`, `web_carros/`, migraciones históricas, binarios, JSON estricto y generados.

Los nombres descriptivos de tests siguen funcionando como especificación ejecutable; no se insertan docstrings en cada caso de prueba. Sí se exige cabecera bilingüe en el módulo. Para código productivo se exige además docstring bilingüe en clases o funciones de alta complejidad: 60 líneas o más, o al menos 10 nodos de decisión/control.

## Bloque 1 — Python e interfaz

La herramienta reproducible `scripts/audit_bilingual_documentation.py` inventaría archivos versionados, aplica exclusiones explícitas y puede normalizar solo comentarios/docstrings. Resultado del primer bloque:

| Superficie | Cobertura |
|---|---:|
| módulos Python propios elegibles | 575/575 con ES y EN |
| símbolos productivos complejos | 146/146 con docstring |
| templates propios | 211/211 con ES y EN |
| CSS propio | 53/53 con ES y EN |
| JavaScript propio | 7/7 con ES y EN |

Se conservaron los encabezados anteriores como contexto cuando aportaban detalle. Los docstrings complejos identifican responsabilidad y, cuando el código lo demuestra, transacción/locking, autorización, auditoría y rechazo de estados inválidos.

Comando de control:

```powershell
python scripts/audit_bilingual_documentation.py --strict
```

## Verificación del bloque

- auditoría estricta: cero cabeceras o docstrings complejos faltantes;
- AST/`compileall`: válido;
- Ruff: aprobado;
- Django check: cero incidencias;
- 9 regresiones de imports, assets y templates de error aprobadas;
- sintaxis JavaScript válida en 7 archivos;
- `diff --check`: limpio.

## Pendiente dentro de F13

- normalizar encabezados de Docker, Nginx, shell, PowerShell, CMD/BAT y Compose compatibles;
- revisar comentarios internos de secciones/estados en los componentes visuales y operativos de mayor tamaño;
- revalidar Docker/Nginx/shell y ejecutar suites proporcionales antes del cierre de F13.

La cobertura cuantitativa no convierte un comentario genérico en evidencia funcional. La documentación debe mantenerse junto con cada cambio y se revisará de nuevo en F16.
