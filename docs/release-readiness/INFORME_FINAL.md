# Informe de cierre técnico — Release Readiness post F22

Fecha: 2026-11-15. Candidato: `e353a24a`. Rama:
`integration/lite-pro`.

Veredicto: **CANDIDATO TÉCNICO VERIFICADO EN QA LOCAL — PRODUCCIÓN NO
DECLARADA — RIESGO BASE Y GATES EXTERNOS ABIERTOS**.

## 1. Alcance

- Recuperación, estabilización, seguridad y preparación productiva post F22,
  sin nueva funcionalidad empresarial.
- Repositorio oficial:
  `C:\Users\elias\OneDrive\Escritorio\vinova-cns+`.
- `web_carros/`, `.env` reales, datos productivos, producción y repositorio
  comercial permanecieron fuera de alcance.
- Se preservaron sin commit `M .gitignore` y
  `D docs/ui/reference-v2.png`.

## 2. Recuperación

- Se verificaron 208/208 archivos del respaldo por tamaño y SHA-256.
- La copia obsoleta de Downloads se movió, sin borrarla, a
  `C:\VINOVA-RESPALDOS\CUARENTENA\2026-11-14_vinova-cns+_Downloads`.
- La evidencia no identificó trabajo único que importar desde esa copia.
- `C:\VINOVA-COMERCIAL` quedó limpio y sin cambios.

## 3. Cambios de estabilización

- Dependencias elevadas a DRF 3.18.3, Pillow 13.0.0 y certifi 2026.10.23,
  con pisos de regresión.
- Decodificación de avatar endurecida y pruebas de formatos corruptos.
- Imagen Python/Debian actualizada a digest fijado.
- Subprocesos QA aislados del `.env` empresarial.
- F21 espera y decodifica imágenes diferidas antes de navegar.
- F19 espera la redirección autenticada real en WebKit.
- El runtime valida dependencias y elimina `pip` después del build.

## 4. Evidencia técnica

| Control | Resultado |
|---|---|
| Perfil `release` | 17/17 checks, 0 warnings del runner, 0 fallos, `release_ready=true` |
| Pytest PostgreSQL 16 | 2.838 passed, 42 skipped, 2 warnings esperados |
| E2E Chromium | 38/38 |
| E2E Firefox | 38/38 |
| E2E WebKit | 38/38 |
| Quick posterior al hardening | 5/5 checks; 58/58 pruebas |
| Regresión focalizada posterior | 11/11 |
| Django/image imports | Sin problemas |
| `pip-audit` del lock | 0 vulnerabilidades conocidas |
| Gitleaks historial | 0 hallazgos en 343 commits |

La evidencia oficial es
`private/qa_reports/qa-9d34e23f7501410691f3275caccc9856.{json,html}` y su
ZIP E2E. Los hashes se registran en `CANDIDATO_R5.md`.

## 5. Candidato

- Imagen: `vinova-pro:2.0.1-r5.1`.
- Digest/ID local:
  `sha256:a09fc81dfff897d1865bbc579a6a90baac93a3684afc3fc9a74f769fc5a8948d`.
- Construcción reproducible desde `git archive` de `e353a24a` y
  `requirements/production.lock` con hashes.
- Python 3.12.16, Django 5.2.18, DRF 3.18.3, Pillow 13.0.0,
  cryptography 50.0.2 y psycopg 3.3.6.
- No publicado ni firmado.

## 6. Seguridad de la imagen base

`pip-audit` no encontró vulnerabilidades en el lock y el runtime ya no contiene
`pip`. Trivy 0.76.0, usando una base descargada el 2026-11-15, informa 452
ocurrencias Debian. De ellas, 116 son HIGH/CRITICAL y corresponden a 38 CVE
únicas. Ninguna ofrece `FixedVersion`; el informe accionable con
`--ignore-unfixed` contiene 0.

Este resultado se registra como D-025 y no se presenta como limpio: el riesgo
permanece hasta que Debian publique parches o exista una base compatible más
segura. El candidato debe reconstruirse y reescanearse entonces.

## 7. Gates

- PASS QA LOCAL: R0, R1.1, R1.2, R1.4, R1.5 y R3.5.
- PARCIAL: R2, R3/R3.1, R3.4 y R5.
- BLOCKED EXTERNAL: R1/R1.3, proveedores aplicables, R3.2 y R4.
- BLOCKED UPSTREAM / riesgo residual: D-025.

La matriz completa está en `MATRIZ_GATES.md`.

## 8. Riesgos y acciones pendientes

1. Reescanear y reconstruir tras correcciones Debian para D-025.
2. Autorizar staging con dominio/TLS y repetir operación sobre el borde real.
3. Ejecutar capacidad formal con carga y SLA acordados.
4. Activar y validar proveedores únicamente con autorización y secretos de
   prueba; SRI y módulos opcionales continúan desactivados cuando corresponde.
5. Autorizar pentesting aislado y beta humana.
6. Obtener aceptación empresarial, jurídica y de protección de datos.
7. Firmar y publicar el candidato únicamente al cerrar los gates aplicables.

## 9. Conclusión

La recuperación y estabilización local quedan documentadas y verificadas. El
resultado técnico es reproducible y la regresión integral está verde. No se
declara `PRODUCTION READY` porque permanecen D-025, staging/TLS, proveedores,
capacidad, pentesting, beta y aceptaciones externas.
