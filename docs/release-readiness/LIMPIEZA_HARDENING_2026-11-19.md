# Limpieza y hardening 2026-11-19 / Cleanup and hardening

## Resultado / Outcome

**ES.** Se eliminó únicamente material redundante, regenerable o sustituido,
después de verificar Git, hashes y evidencia de recuperación. Se preservaron
la copia de recuperación, la evidencia E2E única R5.1, los candidatos R5.1 y
R5.2, la pila oficial, los volúmenes y los proyectos ajenos.

**EN.** Only redundant, reproducible, or superseded material was removed
after checking Git, hashes, and recovery evidence. Recovery copies, unique
R5.1 E2E evidence, release candidates, official services, volumes, and
unrelated projects were preserved.

## Archivos locales / Local files

- C libre inicial: 10.350.960.640 bytes (9,64 GiB).
- 46 directorios, ZIP y cachés QA obsoletos: 11.180.917.743 bytes lógicos.
- Recuperación física inmediata de esa fase: 11.200.679.936 bytes
  (10,43 GiB).
- C libre al cierre estable: 17.977.311.232 bytes (16,74 GiB), mejora neta
  frente al inicio: 7.626.350.592 bytes (7,10 GiB).
- La diferencia entre eliminación lógica y espacio físico se explica por el
  disco virtual administrado por Docker Desktop y actividad posterior de
  build/escaneo. Una descarga fallida de la base Trivy creó 1,7 GB de caché;
  se eliminó ese directorio exacto y los volúmenes regresaron a 5,321 GB,
  pero el VHD no devolvió toda la capacidad al host. No se forzó compactación
  ni se tocaron datos ajenos.

El bundle de cuarentena era redundante: sin commits exclusivos, 201 archivos
coincidentes por hash con recuperación y `.env` coincidente. Se eliminó de
forma permanente según autorización. Permanecen
`C:\VINOVA-RESPALDOS\2026-11-14_RECUPERACION` (2.101.698.553 bytes) y su
informe (13.234 bytes).

## Docker

- Imágenes: 57 a 41; tamaño lógico: 26,08 GB a 18,8 GB.
- Caché buildx retirada: 6,992 GB y 28,42 MB lógicos en dos pasadas; queda caché compartido sin porción
  reclamable reportada.
- Eliminados: dos contenedores QA R03 detenidos, runners QA históricos,
  candidatos VINOVA sustituidos y Trivy 0.72/0.76.0.
- Preservados: `vinova-pro:2.0.1-r5.1`,
  `vinova-pro:2.0.1-r5.2`, alias `r5.2-final`, runner QA vigente, pila oficial,
  staging/Supabase ajenos, redes y todos los volúmenes.
- No se ejecutó `docker system prune -a --volumes` ni una limpieza global de
  volúmenes.

**EN.** Docker image inventory fell from 57 to 40 and 6.992 GB of unreferenced
build cache was removed. No volume-wide prune was run.

## Límites / Boundaries

- `web_carros/`: sin modificaciones.
- `C:\VINOVA-COMERCIAL`: sin modificaciones.
- Cambios del propietario preservados fuera de los commits:
  `M .gitignore` y `D docs/ui/reference-v2.png`.
- No se desplegó producción, no se enviaron mensajes reales y no se usaron
  credenciales ni datos productivos.
