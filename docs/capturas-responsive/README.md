# Biblioteca responsive F21

Esta carpeta mantiene el inventario reproducible de superficies HTTP y la
matriz de cobertura visual de VINOVA PRO. No sustituye las pruebas funcionales,
RBAC ni de negocio: identifica qué pantalla existe, quién debería verla y en
qué tamaños debe revisarse.

## Alcance inventariado

| Clasificación | Patrones | Tratamiento |
|---|---:|---|
| HTML candidato | 697 | matriz por viewport; ejecución cuando existe URL estable |
| API JSON | 545 | fuera de captura; cubierta por pruebas API/backend |
| redirección | 97 | sin interfaz independiente |
| descarga o esquema | 18 | validación funcional, no captura visual |
| health check | 3 | probe operativo |
| webhook | 2 | interfaz máquina a máquina |
| acción sin GET | 82 | no se navega para evitar mutaciones |

De los 697 candidatos HTML, 336 tienen URL estática y 361 necesitan un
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

## Ejecución F21 cerrada

Chromium QA recorrió 386 combinaciones sobre 145 rutas y generó 360 capturas:
357 `PASS`, 22 `NOT_APPLICABLE`, 7 `BLOCKED` y 0 `FAIL`. La matriz completa
mantiene además 2.302 combinaciones `NOT_EXECUTED` y 2.888 combinaciones
dinámicas `BLOCKED`; por eso esta ejecución no se presenta como cobertura total
de cada URL parametrizada ni como revisión humana de todas las imágenes.

Los siete bloqueos ejecutados corresponden a registro público deshabilitado,
verificación 2FA requerida y tres pantallas representativas del administrador
Django móvil con objetivos táctiles inferiores a 24 px. Las pantallas propias
de VINOVA detectadas con filtros sin etiqueta fueron corregidas y repetidas.

## Archivos

- `inventario-rutas.json`: fuente estructurada por patrón URL.
- `matriz-cobertura.csv`: una fila por patrón y viewport.
- `INVENTARIO_GENERADO.md`: conteos regenerables.
- `RESULTADOS_EJECUCION.md`: resumen de la última ejecución verificada.
- `COMO-ACTUALIZAR.md`: procedimiento de actualización y ejecución.

## Muestras versionadas

| Superficie | Móvil | Escritorio |
|---|---|---|
| inicio público | [390×844](muestras/inicio-publico-390x844.png) | [1440×900](muestras/inicio-publico-1440x900.png) |
| portal cliente | [390×844](muestras/portal-cliente-390x844.png) | colección privada |
| notificaciones Staff | colección privada | [1440×900](muestras/notificaciones-staff-1440x900.png) |

Las cuatro muestras usan únicamente fixtures sintéticas. La selección permite
comparar móvil/escritorio sin incorporar los 360 PNG al repositorio.

Los valores `BLOCKED`, `NOT_EXECUTED` y `NOT_APPLICABLE` son resultados
explícitos, no aprobaciones. Las capturas completas y el JSON de ejecución se
guardan en `private/qa_reports/` para no publicar datos ni artefactos pesados.
El paquete local vigente es
`private/qa_reports/f21-responsive-evidence-20261105.zip` (62.688.309 bytes),
SHA-256 `0BC932EB794BC37CA9C623A2037C1520238C1D2124E263BC378E0AB52EDE68BE`.
