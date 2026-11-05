# Biblioteca responsive F21

Esta carpeta mantiene el inventario reproducible de superficies HTTP y la
matriz de cobertura visual de VINOVA PRO. No sustituye las pruebas funcionales,
RBAC ni de negocio: identifica qué pantalla existe, quién debería verla y en
qué tamaños debe revisarse.

## Alcance inventariado

| Clasificación | Patrones | Tratamiento |
|---|---:|---|
| HTML candidato | 778 | matriz por viewport; ejecución cuando existe URL estable |
| API JSON | 545 | fuera de captura; cubierta por pruebas API/backend |
| redirección | 96 | sin interfaz independiente |
| descarga o esquema | 18 | validación funcional, no captura visual |
| health check | 3 | probe operativo |
| webhook | 2 | interfaz máquina a máquina |
| acción sin GET | 1 | no se navega para evitar mutaciones |

De los 778 candidatos HTML, 348 tienen URL estática y 430 necesitan un
identificador real. El administrador Django aporta 476 patrones HTML que
comparten su sistema de plantillas; se comprueban pantallas representativas,
sin afirmar que una muestra equivale a validar cada operación dinámica.

## Viewports exactos

`320x640`, `360x800`, `375x812`, `390x844`, `430x932`, `768x1024`,
`1024x768` y `1440x900`.

La ejecución automatizada revisa ausencia de desbordamiento horizontal,
etiquetado de controles, objetivos táctiles mínimos de 24 px en móvil, errores
JavaScript y respuestas HTTP 5xx. Las rutas críticas se recorren en los ocho
tamaños; el inventario estático restante se contrasta en móvil `390x844` y
escritorio `1440x900`.

## Archivos

- `inventario-rutas.json`: fuente estructurada por patrón URL.
- `matriz-cobertura.csv`: una fila por patrón y viewport.
- `INVENTARIO_GENERADO.md`: conteos regenerables.
- `COMO-ACTUALIZAR.md`: procedimiento de actualización y ejecución.

Los valores `BLOCKED`, `NOT_EXECUTED` y `NOT_APPLICABLE` son resultados
explícitos, no aprobaciones. Las capturas completas y el JSON de ejecución se
guardan en `private/qa_reports/` para no publicar datos ni artefactos pesados.
