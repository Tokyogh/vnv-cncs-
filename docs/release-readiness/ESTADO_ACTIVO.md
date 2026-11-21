# Release Readiness — Estado activo / Active status

> **Estado documental:** este checkpoint de R5.2 quedó reemplazado el
> 20-nov-2026 por [`ESTADO_RCT.md`](ESTADO_RCT.md). Se conserva sin reescribir
> sus resultados porque documenta el candidato R5.2. No es el estado activo del
> HEAD ni autoriza producción.

Última actualización: 2026-11-19.

## Contexto R5.2 / R5.2 context

- Misión: limpieza, hardening y preparación productiva posterior a F22, sin
  expansión funcional.
- Rama autorizada: `integration/lite-pro`.
- Candidato: código `3c632f8e9fc0c9554f567a8c316d31e063dad0be` e
  imagen `vinova-pro:2.0.1-r5.2` con digest
  `sha256:d920a046b7c917a178adce64000dded6db2a496fed8438eb2fe380871eb2afd7`.
- Manifiesto: `CANDIDATO_R5_2.md`; riesgo base: `D-025_DEBIAN_R5_2.md`.
- Upstream: `origin/integration/lite-pro`; repositorio comercial sin tocar.
- Cambios del propietario preservados fuera de los commits: `M .gitignore` y
  `D docs/ui/reference-v2.png`.

**EN.** R5.2 is a local technical candidate. The frozen F22 functional scope,
the commercial repository, and the owner's unrelated working-tree changes
remain preserved.

## Validación actual / Current validation

- Regresión Django/PostgreSQL: 2.840 aprobadas, 42 omitidas y 2 advertencias
  esperadas; controles release no E2E aprobados.
- Release completo R5.2: 16/17; E2E 111/114 por un salto de reloj del host y
  dos carreras de navegación. Los escenarios afectados quedaron 12/12 tras
  la corrección focalizada en Chromium, Firefox y WebKit. No se afirma una
  nueva corrida integral 114/114.
- Quick final: 5/5, 0 advertencias, 0 fallos.
- Imagen exacta: 1.546/1.546 archivos, 0 faltantes, extras o diferencias;
  runtime no root, sin `curl` ni `pip`; `check --deploy` con 0 incidencias.
- Entry point Linux normalizado y ejecutado de extremo a extremo; Worker y
  Beat locales sanos. Regresión específica QA: 7/7.
- `pip-audit`: 0 vulnerabilidades Python conocidas.
- Trivy 0.76.2: 0 CRITICAL, 106 HIGH en 25 CVE únicas, todas sin versión
  corregida; informe accionable 0. SBOM CycloneDX: 162 componentes.
- Evidencia y hashes: `CANDIDATO_R5_2.md`.

**EN.** All non-E2E release blocks passed. The three E2E incidents were
revalidated successfully after harness fixes, but a new full 114/114 run was
not performed. The final quick profile passed 5/5.

## Estado de gates / Gate status

- R0: **PARCIAL**; evidencia técnica amplia y revalidación focalizada verde,
  pero repetir el perfil release completo antes de una promoción formal.
- R1.1, R1.2, R1.4 y R1.5: **PASS QA LOCAL**.
- R1/R1.3: **BLOCKED EXTERNAL** por staging, dominio y TLS.
- R2: **MIXTO**; integraciones opcionales sin proveedor/configuración siguen
  desactivadas o bloqueadas externamente.
- R3.1: **PARCIAL** por D-025 y revisión ofensiva pendiente.
- R3.2: **BLOCKED EXTERNAL**; pentesting aislado no autorizado.
- R3.4: **PARCIAL**; el smoke acotado no sustituye capacidad formal.
- R3.5: **PASS QA LOCAL**.
- R4: **BLOCKED EXTERNAL**; beta y aceptación humana pendientes.
- R5: **PARCIAL**; candidato reproducible local sin firma/publicación y con
  D-025 y gates externos abiertos.

## Próxima acción exacta / Exact next action

1. Obtener decisión Owner/Seguridad sobre D-025 o reconstruir cuando Debian
   publique actualizaciones compatibles.
2. Autorizar staging con TLS y repetir allí el perfil release completo.
3. Ejecutar capacidad formal, integraciones aplicables, pentesting aislado y
   beta humana con sus autorizaciones independientes.
4. Firmar y publicar el artefacto sólo tras cerrar los gates aplicables.

**Veredicto B:** candidato técnico condicionado para staging; no declarar
`PRODUCTION READY`.
