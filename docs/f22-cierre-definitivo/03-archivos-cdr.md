# F22.3 — Archivos, antivirus y CDR (revalidación)

Fecha: 2026-11-05.

## Clasificación

**QA LOCAL.** Políticas y pruebas reejecutadas sin daemon ClamAV vivo y sin motor
CDR. No se usaron muestras reales de malware. No se libera un archivo cuando el
control obligatorio falla.

## Evidencia ejecutada

```text
python -m pytest apps/documents/tests \
  apps/common/tests/test_upload_content_validation.py -q -rs
73 passed, 1 skipped
```

La omisión corresponde al daemon ClamAV F21 en loopback
(`test_file_security_f21.py:49`). No es un fallo.

## Controles revalidados

- extensión, MIME, tamaño, estructura y contenido;
- rechazo de traversal y nombres peligrosos;
- resistencia a ZIP bomb y archivos anidados;
- hash revalidado antes del análisis;
- cuarentena cuando la inspección está habilitada sin motor;
- `CLEAN` solo libera si CDR no es obligatorio;
- `VINOVA_FILE_CDR_REQUIRED=true` sin proveedor termina en
  `cdr_provider_unavailable` y mantiene el archivo bloqueado;
- detección antivirus rechaza; caída del motor no libera.

## Antivirus

El adaptador ClamAV `INSTREAM` acepta únicamente loopback y ya fue probado en F21
con archivo sintético limpio y EICAR en memoria (ClamAV 1.5.4). La prueba viva no
se repitió en esta sesión y se clasifica como **PENDIENTE EXTERNO** de
despliegue QA.

## CDR

**BLOQUEADO EXTERNO.** No existe motor CDR homologado/autorizado para los tipos
de archivo de VINOVA. El sistema distingue antivirus de CDR y no presenta uno
como el otro. Hasta contar con proveedor autorizado, la política fail-closed se
mantiene.

## Gates externos

- despliegue QA del daemon ClamAV y actualización de firmas;
- campaña viva con archivos corruptos y comprimidos anidados de varios formatos;
- selección, licencia, coste y homologación de un motor CDR;
- definición empresarial de tipos obligatoriamente inspeccionables.
