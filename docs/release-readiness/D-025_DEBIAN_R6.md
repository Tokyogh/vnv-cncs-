# D-025 — Riesgo residual Debian del candidato R6

> **Propósito / Purpose.** Registrar para Seguridad, Operaciones y el Owner
> todas las vulnerabilidades Debian HIGH/CRITICAL del candidato R6, sus
> condiciones de exposición y el estado oficial de actualización, sin ocultar
> hallazgos ni aceptar riesgo en nombre del responsable.

Fecha: 2026-11-25. Imagen: `vinova-pro:2.0.1-r6`, digest
`sha256:ee66c7ed5be55006fd62774b016e0628ac331e53d574a56aebd91935f302839e`.
**Estado:** `BLOCKED UPSTREAM / OWNER`.

## Resumen ejecutivo / Executive summary

Trivy 0.76.2, con base oficial actualizada el 25-nov-2026, registró 267
ocurrencias en 113 CVE únicas: 18 UNKNOWN, 99 LOW, 94 MEDIUM, 56 HIGH y 0
CRITICAL. Las HIGH se reducen de 26 CVE únicas/109 ocurrencias en RCT-09 a 13
CVE únicas/56 ocurrencias en R6. Ninguna de las 56 declara `FixedVersion`.

El Debian Security Tracker confirmó el mismo día que las versiones instaladas
de Trixie continúan vulnerables. Existen correcciones en ramas posteriores para
varias familias, pero no una actualización compatible publicada para este
runtime. Los estados `no-dsa`, `postponed` o severidad menor de Debian aportan
contexto y no equivalen a ausencia de riesgo.

**EN.** R6 removes all Critical findings and materially reduces High findings,
but D-025 remains open because Trixie has no actionable fixed package for the
13 unique High CVEs. Only the Owner/Security function may accept the residual
risk.

## Inventario y mitigaciones / Inventory and mitigations

| CVE | Familia y versión instalada | Exposición en VINOVA | Mitigación actual | Estado Trixie |
|---|---|---|---|---|
| `CVE-2025-69720` | ncurses `6.5+20250216-2` | Baja; no se procesa terminfo de usuarios | Runtime no interactivo; no invocar `infocmp` con entradas externas | Vulnerable; `no-dsa` |
| `CVE-2026-107494` | OpenSSL `3.5.9-1~deb13u1` | No expuesta; Nginx/Gunicorn no sirven QUIC | QUIC ausente; proxy y límites de proceso | Vulnerable; sin versión Trixie corregida |
| `CVE-2026-119373` | SQLite `3.46.1-7+deb13u2` | Muy baja; producción usa PostgreSQL | No abrir bases SQLite externas ni FTS5 de usuarios | Vulnerable; `no-dsa` |
| `CVE-2026-119374` | SQLite `3.46.1-7+deb13u2` | Muy baja; no se aceptan índices SQLite externos | PostgreSQL productivo; uploads aislados | Vulnerable; `no-dsa` |
| `CVE-2026-119379` | SQLite `3.46.1-7+deb13u2` | Muy baja; no se aplican changesets SQLite | No aceptar changesets externos | Vulnerable; `no-dsa` |
| `CVE-2026-124709` | OpenSSL `3.5.9-1~deb13u1` | No expuesta; requiere servidor QUIC | Mantener QUIC deshabilitado | Vulnerable; sin versión Trixie corregida |
| `CVE-2026-16742` | systemd `257.13-1~deb13u1` | No expuesta; `systemd-homed` no existe en el runtime | UID 10001, sin capacidades, raíz de solo lectura | Vulnerable; `no-dsa` |
| `CVE-2026-54369` | ACL `2.3.2-2+b1` | Baja; no hay llamadas ACL privilegiadas sobre rutas de usuario | No root, `cap_drop: ALL`, rutas privadas controladas | Vulnerable; actualización prevista en point release |
| `CVE-2026-76642` | util-linux `2.41.5-0+deb13u1` | No expuesta por la aplicación; exige montaje privilegiado | Sin capacidades ni helpers/fstab controlables | Vulnerable; `no-dsa` |
| `CVE-2026-78408` | util-linux `2.41.5-0+deb13u1` | No expuesta; VINOVA no invoca `nsenter` | Contenedor sin acceso al host ni capacidades | Vulnerable; `no-dsa` |
| `CVE-2026-78409` | util-linux `2.41.5-0+deb13u1` | Muy baja; exige fstab y montaje local autorizado | Montajes definidos por operador, no por la aplicación | Vulnerable; `no-dsa` |
| `CVE-2026-78410` | util-linux `2.41.5-0+deb13u1` | Muy baja; exige origen/fstab manipulable y privilegios | Sin fstab editable, usuario no root, sin capacidades | Vulnerable; `no-dsa` |
| `CVE-2026-9538` | Perl `5.40.1-6+deb13u1` | Muy baja; no se procesan TAR externos con Perl | Validación/cuarentena; no invocar `Archive::Tar` | Vulnerable; `postponed` |

## Decisiones de componentes / Component decisions

OpenSSL y sus proveedores sostienen TLS, certificados y el cliente
PostgreSQL. SQLite, systemd, ACL y util-linux son dependencias del runtime base
o de Python/Debian. Perl permanece por el cliente PostgreSQL/`pg_dump`. Una
eliminación manual rompería operación o mantenimiento y no constituye un
backport seguro. Se conservan los paquetes oficiales, las mitigaciones de
exposición y el seguimiento de actualizaciones Trixie.

**EN.** Components are retained because they support TLS, Python/Debian, or
PostgreSQL operations. Removing them or applying an unreviewed upstream patch
would trade a documented risk for an unsupported runtime.

## Evidencia / Evidence

- Trivy: 267 ocurrencias, 113 CVE únicas, 55 paquetes y una ocurrencia de
  severidad inferior con versión corregida; 0 versiones corregidas entre las
  56 HIGH.
- Base: `UpdatedAt=2026-11-25T01:10:40Z`,
  `DownloadedAt=2026-11-25T07:24:49Z`.
- Informe privado completo: SHA-256
  `6EEAA9B2A85B471024C49980B4299BFCF5E61DC72C791014D9BA322606A2C6AC`.
- SBOM CycloneDX, 162 componentes: SHA-256
  `524C7A19F549CCACEDC33C9D2DE135CE723A59F0E71834F1C0C8C5F8540ED3B6`.
- Debian Security Tracker:
  [ncurses](https://security-tracker.debian.org/tracker/CVE-2025-69720),
  [OpenSSL 107494](https://security-tracker.debian.org/tracker/CVE-2026-107494),
  [OpenSSL 124709](https://security-tracker.debian.org/tracker/CVE-2026-124709),
  [SQLite 119373](https://security-tracker.debian.org/tracker/CVE-2026-119373),
  [SQLite 119374](https://security-tracker.debian.org/tracker/CVE-2026-119374),
  [SQLite 119379](https://security-tracker.debian.org/tracker/CVE-2026-119379),
  [systemd](https://security-tracker.debian.org/tracker/CVE-2026-16742),
  [ACL](https://security-tracker.debian.org/tracker/CVE-2026-54369),
  [util-linux 76642](https://security-tracker.debian.org/tracker/CVE-2026-76642),
  [78408](https://security-tracker.debian.org/tracker/CVE-2026-78408),
  [78409](https://security-tracker.debian.org/tracker/CVE-2026-78409),
  [78410](https://security-tracker.debian.org/tracker/CVE-2026-78410) y
  [Perl](https://security-tracker.debian.org/tracker/CVE-2026-9538).

## Condición de cierre / Closure condition

D-025 solo puede cerrarse mediante paquetes oficiales compatibles que eliminen
los hallazgos y un rebuild/escaneo verde, o mediante aceptación documentada del
Owner/Seguridad. Próxima revisión máxima: 2026-12-15 o antes si Debian publica
una actualización. No declarar `PRODUCTION READY` mientras permanezca abierto.
