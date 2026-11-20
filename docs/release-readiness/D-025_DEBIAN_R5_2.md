# D-025 — Riesgo residual Debian del candidato R5.2

Fecha de evaluación: 2026-11-15. Evidencia consolidada: 2026-11-19. Imagen:
`vinova-pro:2.0.1-r5.2` (`sha256:d920a046b7c917a178adce64000dded6db2a496fed8438eb2fe380871eb2afd7`).

## Resumen ejecutivo / Executive summary

**ES.** El cambio de Debian 12 Bookworm a Debian 13 Trixie, ambas imágenes
oficiales fijadas por digest, redujo las vulnerabilidades Debian
HIGH/CRITICAL únicas de 38 a 25 y eliminó las 2 CRITICAL. Trivy 0.76.2
informa 106 ocurrencias HIGH, 0 CRITICAL y 0 versiones corregidas disponibles
para estas 25 CVE. El informe `--ignore-unfixed` contiene 0 hallazgos, pero
eso no significa ausencia de vulnerabilidades. D-025 continúa abierto.

**EN.** Moving from the digest-pinned official Debian 12 Bookworm image to
Debian 13 Trixie reduced unique Debian HIGH/CRITICAL vulnerabilities from 38
to 25 and removed both CRITICAL findings. Trivy 0.76.2 reports 106 HIGH
occurrences, 0 CRITICAL, and no fixed version for these 25 CVEs. The
`--ignore-unfixed` report has no findings, which does not mean there are no
vulnerabilities. D-025 remains open.

## Alcance y controles / Scope and controls

**ES.** El runtime se ejecuta como UID 10001, sin `pip` ni `curl`, con
`cap_drop: ALL`, `no-new-privileges`, raíz de solo lectura y `tmpfs`
controlados en la topología endurecida. Los binarios de servidor KDC,
`kadmind` y `systemd-homed` no están presentes. PostgreSQL es la base de datos
de producción; SQLite no procesa bases ni changesets suministrados por
usuarios. Ningún flujo de VINOVA invoca `Archive::Tar` sobre entradas no
confiables ni ejecuta operaciones privilegiadas de montaje.

**EN.** The runtime uses UID 10001, contains neither `pip` nor `curl`, and the
hardened topology applies `cap_drop: ALL`, `no-new-privileges`, a read-only
root filesystem, and controlled `tmpfs` mounts. KDC, `kadmind`, and
`systemd-homed` server binaries are absent. PostgreSQL is the production
database; SQLite does not process user-supplied databases or changesets. No
VINOVA flow invokes `Archive::Tar` on untrusted input or performs privileged
mount operations.

## Versiones afectadas instaladas / Installed affected versions

| Familia | Paquetes | Versión instalada |
|---|---|---|
| ncurses | `ncurses-base`, `ncurses-bin`, `libncursesw6`, `libtinfo6` | `6.5+20250216-2` |
| MIT Kerberos | `libgssapi-krb5-2`, `libk5crypto3`, `libkrb5-3`, `libkrb5support0` | `1.21.3-5+deb13u1` |
| SQLite | `libsqlite3-0` | `3.46.1-7+deb13u2` |
| systemd | `libsystemd0`, `libudev1` | `257.13-1~deb13u1` |
| ACL | `libacl1` | `2.3.2-2+b1` |
| util-linux | `bsdutils`, `libblkid1`, `liblastlog2-2`, `libmount1`, `libsmartcols1`, `libuuid1`, `login`, `mount`, `util-linux` | `2.41.5-0+deb13u1` (`login`: variante `shadow`/util-linux) |
| Perl | `libperl5.40`, `perl`, `perl-base`, `perl-modules-5.40` | `5.40.1-6+deb13u1` |

## Matriz de riesgo residual / Residual-risk matrix

Las 25 excepciones son temporales y están **pendientes de aceptación** por el
Owner o responsable de seguridad. Codex no acepta riesgos HIGH en su nombre.
Revisión máxima: 2026-12-15, o antes si Debian publica una actualización.

| CVE | Componente y condición de explotación | Exposición en VINOVA | Mitigación actual | Estado/parche | Responsable y cierre |
|---|---|---|---|---|---|
| CVE-2025-69720 | `infocmp`/ncurses; desbordamiento con entrada terminfo manipulada | Baja: VINOVA no procesa terminfo de usuarios | No invocar `infocmp`; runtime no interactivo y no root | Debian/Trivy `affected`; sin `FixedVersion` | Owner/Seguridad pendiente; cerrar al actualizar ncurses oficial |
| CVE-2026-107364 | KDC; DoS remoto por ASN.1 | No expuesta: no existe servidor KDC | Solo bibliotecas cliente transitivas; sin puertos Kerberos | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-112315 | `kadmind`; fuga de memoria RPCSEC_GSS | No expuesta: `kadmind` ausente | Sin servicio ni puerto administrativo Kerberos | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-112316 | `kadmind`; fuga de memoria RPC autenticada | No expuesta: `kadmind` ausente | Sin servicio ni puerto administrativo Kerberos | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-112317 | KDC/`kadmind`; fuga de material descifrado y DoS | No expuesta: servidores ausentes | Solo bibliotecas cliente transitivas | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-112318 | `kadmind`; NULL dereference autenticado | No expuesta: `kadmind` ausente | Sin servicio ni puerto administrativo Kerberos | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-112319 | `kadmind`; agotamiento RPC/XDR autenticado | No expuesta: `kadmind` ausente | Sin servicio ni puerto administrativo Kerberos | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-112320 | `kadmind`; fuga de memoria por cambio de flavor GSS | No expuesta: `kadmind` ausente | Sin servicio ni puerto administrativo Kerberos | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-112321 | `kadmind`; fuga en errores AUTH_GSSAPI_INIT | No expuesta: `kadmind` ausente | Sin servicio ni puerto administrativo Kerberos | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-112322 | `kadmind`; DoS CPU en limpieza de estados | No expuesta: `kadmind` ausente | Sin servicio ni puerto administrativo Kerberos | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-112323 | `kadmind`; agotamiento por AUTH_GSSAPI_INIT | No expuesta: `kadmind` ausente | Sin servicio ni puerto administrativo Kerberos | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-118380 | `kadmind` RPCSEC_GSS; alteración/divulgación en red | No expuesta: `kadmind` ausente | Sin servicio ni puerto administrativo Kerberos | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-119079 | KDC; DoS CPU por `SEQUENCE OF` | No expuesta: KDC ausente | Solo bibliotecas cliente transitivas; sin puerto KDC | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-119373 | SQLite FTS5; corrupción de heap/DoS con tabla y consulta manipuladas | Muy baja: producción usa PostgreSQL; no se aceptan DB SQLite | No procesar bases SQLite externas; archivos validados y aislados | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar SQLite oficial |
| CVE-2026-119374 | SQLite FTS5; corrupción de heap con índice manipulado | Muy baja: no se abren bases SQLite de usuarios | No procesar bases SQLite externas; PostgreSQL en producción | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar SQLite oficial |
| CVE-2026-119379 | SQLite session; corrupción de heap con changeset manipulado | Muy baja: la extensión/session no forma parte de flujos VINOVA | No aceptar ni aplicar changesets SQLite | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar SQLite oficial |
| CVE-2026-16742 | `systemd-homed`; escalada local | No expuesta: binario/servicio ausente y contenedor no root | UID 10001, sin capacidades, raíz de solo lectura | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar systemd oficial |
| CVE-2026-54369 | libacl; seguimiento de symlink por llamada privilegiada | Baja: aplicación no hace ACL privilegiadas | No root, `cap_drop: ALL`, raíz de solo lectura, rutas privadas controladas | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar ACL oficial |
| CVE-2026-71199 | KDC/CAMMAC; bypass de indicadores por atacante autenticado | No expuesta: KDC ausente | Solo bibliotecas cliente transitivas | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-71200 | KDC con PKINIT; NULL dereference/DoS | No expuesta: KDC y PKINIT ausentes | Sin servicio ni puerto KDC | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar krb5 oficial |
| CVE-2026-76642 | `mount`; hooks privilegiados tras fallo de helper | Muy baja: requiere operación local privilegiada | No root, sin capacidades, sin helpers/fstab controlables por usuario | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar util-linux oficial |
| CVE-2026-78408 | `nsenter --join-cgroup`; herencia de descriptor privilegiado | No expuesta por la aplicación | `nsenter` no es invocado; sin capacidades y sin acceso al host | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar util-linux oficial |
| CVE-2026-78409 | `mount X-mount.subdir`; escape por symlink local/fstab | Muy baja: requiere entrada fstab autorizada y usuario local | Contenedor sin fstab editable, no root, sin capacidades | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar util-linux oficial |
| CVE-2026-78410 | bind mount restringido; redirección local de origen/fstab | Muy baja: requiere usuario local y fuente/fstab manipulable | Montajes definidos por operador; no root, sin capacidades; Debian Trixie lo clasifica `no-DSA`/minor | `affected`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar util-linux oficial |
| CVE-2026-9538 | Perl `Archive::Tar`; agotamiento de memoria por tamaño declarado | Muy baja: ningún flujo procesa TAR no confiable con Perl | Validación/cuarentena de archivos; no invocar `Archive::Tar` en entradas externas | `fix_deferred`; sin parche | Owner/Seguridad pendiente; cerrar al actualizar Perl/Archive::Tar oficial |

## Decisiones de paquetes / Package decisions

**ES.** Las bibliotecas Kerberos y Perl permanecen como dependencias del
cliente PostgreSQL 16 y de `pg_dump`, necesario para operación y respaldos.
`libsqlite3-0`, `libsystemd0`, `libudev1`, `libacl1` y bibliotecas util-linux
son dependencias esenciales o transitivas de Python/Debian. Eliminarlas rompe
el runtime o los procedimientos operativos y no constituye una mitigación
segura. `curl` y sus bibliotecas, que sí eran prescindibles, fueron retirados;
el healthcheck usa Python estándar.

**EN.** Kerberos libraries and Perl remain PostgreSQL 16 client and `pg_dump`
dependencies required for operations and backups. `libsqlite3-0`,
`libsystemd0`, `libudev1`, `libacl1`, and util-linux libraries are essential
or transitive Python/Debian dependencies. Removing them breaks the runtime or
operational procedures and is not a safe mitigation. Unneeded `curl` and its
libraries were removed; the health check now uses the Python standard library.

## Evidencia y condición del gate / Evidence and gate condition

- Informe completo privado:
  `private/qa_reports/r5.2/trivy-vinova-pro-2.0.1-r5.2-final-full.json`
  (SHA-256 `F066558222B8AE10A592B656B0D9676BE55FEE90F8772FFFA9256405C3AA4738`).
- Informe accionable privado:
  `private/qa_reports/r5.2/trivy-vinova-pro-2.0.1-r5.2-final-actionable.json`
  (SHA-256 `9739D1A98958060063897734AF2959F25FF090BA5BF385F5C2BD0A5517C9B60C`).
- SBOM CycloneDX privado:
  `private/qa_reports/r5.2/sbom-vinova-pro-2.0.1-r5.2-final.cdx.json`
  (162 componentes; SHA-256
  `9DDA57C47923EBF39161E1D3A8AE7545F28E0221A68C0689C16BE5BA3A5872A0`).
- Metadatos de la base usada: `UpdatedAt=2026-11-14T19:00:12Z` y
  `DownloadedAt=2026-11-14T19:53:31Z`. Dos intentos de refresco del
  2026-11-19 (mirror predeterminado y GHCR oficial) quedaron bloqueados tras
  descargar el payload; sus cachés parciales fueron eliminadas. Repetir el
  escaneo con una base actualizada es condición previa a cualquier promoción.
- Estado oficial de versiones: <https://www.debian.org/releases/>.
- Contraste puntual del cambio Bookworm/Trixie:
  <https://security-tracker.debian.org/tracker/CVE-2026-85091> y
  <https://security-tracker.debian.org/tracker/CVE-2025-7458>.
- Condición y clasificación Debian de CVE-2026-78410:
  <https://security-tracker.debian.org/tracker/CVE-2026-78410>.

R3.1 permanece **PARCIAL** y R5 permanece **PARCIAL**. Para cerrar D-025 se
requiere una actualización oficial compatible, reconstrucción reproducible,
Trivy completo, regresión y decisión documentada del responsable autorizado.
No declarar `PRODUCTION READY` con esta excepción abierta ni con los gates
externos pendientes.
