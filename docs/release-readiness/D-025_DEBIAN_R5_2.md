# D-025 — Riesgo residual Debian del candidato R5.2

> **Propósito / Purpose.** Reevaluar para Seguridad, Operaciones y el Owner
> cada vulnerabilidad Debian HIGH/CRITICAL del candidato histórico R5.2 y de
> la imagen intermedia RCT-04, sin ocultar hallazgos no corregidos ni aceptar
> riesgos en nombre del responsable. **Estado:** vigente; decisión externa
> pendiente.

Fecha de evaluación inicial: 2026-11-15. Reevaluación RCT-09: 2026-11-22.
Imágenes: `vinova-pro:2.0.1-r5.2`
(`sha256:d920a046b7c917a178adce64000dded6db2a496fed8438eb2fe380871eb2afd7`)
y `vinova-pro:rct04`
(`sha256:32d20ee26b858674dd4da0320e32361598baf880475c45b7f1857bf527b6c179`).

## Resumen ejecutivo / Executive summary

**ES.** El cambio de Debian 12 Bookworm a Debian 13 Trixie, ambas imágenes
oficiales fijadas por digest, redujo las vulnerabilidades Debian
HIGH/CRITICAL únicas de 38 a 25 y eliminó las 2 CRITICAL. La reevaluación
RCT-09 con una base vigente incorpora `CVE-2026-124709`: Trivy 0.76.2 informa
109 ocurrencias HIGH en 26 CVE únicas, 0 CRITICAL y ninguna versión corregida
para Trixie. El escaneo completo contiene 353 ocurrencias Debian en 135 CVE
únicas: 7 UNKNOWN, 107 LOW, 130 MEDIUM y 109 HIGH; 28 ocurrencias de severidad
inferior tienen parche y 325 no. D-025 continúa abierto.

**EN.** Moving from the digest-pinned official Debian 12 Bookworm image to
Debian 13 Trixie reduced unique Debian HIGH/CRITICAL vulnerabilities from 38
to 25 and removed both CRITICAL findings. The current RCT-09 database adds
`CVE-2026-124709`: Trivy 0.76.2 reports 109 HIGH occurrences across 26 unique
CVEs, 0 CRITICAL, and no fixed Trixie version. The complete scan contains 353
Debian occurrences across 135 unique CVEs: 7 UNKNOWN, 107 LOW, 130 MEDIUM,
and 109 HIGH; 28 lower-severity occurrences have a fix and 325 do not. D-025
remains open.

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
| OpenSSL | `libssl3t64`, `openssl`, `openssl-provider-legacy` | `3.5.7-1~deb13u3` |
| systemd | `libsystemd0`, `libudev1` | `257.13-1~deb13u1` |
| ACL | `libacl1` | `2.3.2-2+b1` |
| util-linux | `bsdutils`, `libblkid1`, `liblastlog2-2`, `libmount1`, `libsmartcols1`, `libuuid1`, `login`, `mount`, `util-linux` | `2.41.5-0+deb13u1` (`login`: variante `shadow`/util-linux) |
| Perl | `libperl5.40`, `perl`, `perl-base`, `perl-modules-5.40` | `5.40.1-6+deb13u1` |

## Matriz de riesgo residual / Residual-risk matrix

Las 26 excepciones son temporales y están **pendientes de aceptación** por el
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
| [CVE-2026-124709](https://security-tracker.debian.org/tracker/CVE-2026-124709) | OpenSSL QUIC server; un cliente remoto mantiene una conexión y reinicia streams rechazados hasta agotar memoria | No expuesta: Gunicorn/Nginx no habilitan QUIC y VINOVA no implementa un servidor QUIC | Mantener QUIC ausente; límites de proceso/contenedor y proxy frontal | Debian Trixie `open`; sin versión corregida; Debian/OpenSSL la califican como DoS LOW | Owner/Seguridad pendiente; actualizar el paquete oficial y repetir escaneo |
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
`libssl3t64` es dependencia de PostgreSQL, APT, Kerberos, LDAP y Python;
`openssl-provider-legacy` es dependencia directa de `libssl3t64`, y
`ca-certificates` depende del paquete `openssl`. Retirarlos rompe TLS, la
cadena de confianza o el cliente PostgreSQL sin eliminar de forma segura el
riesgo de la biblioteca.
`libsqlite3-0`, `libsystemd0`, `libudev1`, `libacl1` y bibliotecas util-linux
son dependencias esenciales o transitivas de Python/Debian. Eliminarlas rompe
el runtime o los procedimientos operativos y no constituye una mitigación
segura. `curl` y sus bibliotecas, que sí eran prescindibles, fueron retirados;
el healthcheck usa Python estándar.

**EN.** Kerberos libraries and Perl remain PostgreSQL 16 client and `pg_dump`
dependencies required for operations and backups. `libssl3t64` is required by
PostgreSQL, APT, Kerberos, LDAP, and Python; `openssl-provider-legacy` is a
direct `libssl3t64` dependency, while `ca-certificates` requires `openssl`.
Removing them breaks TLS, trust-chain maintenance, or the PostgreSQL client
without safely removing the library risk. `libsqlite3-0`,
`libsystemd0`, `libudev1`, `libacl1`, and util-linux libraries are essential
or transitive Python/Debian dependencies. Removing them breaks the runtime or
operational procedures and is not a safe mitigation. Unneeded `curl` and its
libraries were removed; the health check now uses the Python standard library.

## Evidencia y condición del gate / Evidence and gate condition

- Trivy `0.76.2`, imagen oficial fijada por digest
  `sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb`.
- Base oficial `ghcr.io/aquasecurity/trivy-db:2`: `UpdatedAt`
  `2026-11-22T01:10:45Z`, `DownloadedAt` `2026-11-22T06:42:42Z`, próxima
  actualización `2026-11-23T01:10:45Z`; `trivy.db` íntegra con SHA-256
  `b1acb84c7552b79e3b3458664cb1c145542da75e5cca35860180aa43025ff79a`.
  El mirror GCR volvió a estancarse al 100 %; se descartó su caché parcial y
  GHCR oficial completó la descarga en una caché nueva y aislada.
- Informes privados RCT-09: R5.2
  `722D4C9E1BB4929055E8BC1DF9C82BE2C4C450FA0316B83814A558532EB4AF69`;
  RCT-04
  `8C3645E4CDA88513C3AFC763C8FBDA363FDF1E3DF0D49CDD533E70716EF92B0F`.
  Ambos producen el mismo inventario Debian y ninguna exclusión
  `--ignore-unfixed` se usó para el resultado.
- SBOM CycloneDX 1.7 de RCT-04: 162 componentes, SHA-256
  `06F3AB2E6E32088E983BDB3FB3131F312647B1426E15826A08075564FDFBD957`.
- Debian Security Tracker JSON y las páginas oficiales de cada CVE se
  contrastaron el 2026-11-22: las 26 permanecen `open` para Trixie y no
  publican versión corregida. Los `no-dsa`/`postponed` se conservan como
  contexto, nunca como ausencia de vulnerabilidad.
- Estado oficial de versiones: <https://www.debian.org/releases/>.
- Contraste puntual del cambio Bookworm/Trixie:
  <https://security-tracker.debian.org/tracker/CVE-2026-85091> y
  <https://security-tracker.debian.org/tracker/CVE-2025-7458>.
- Condición y clasificación Debian de CVE-2026-78410:
  <https://security-tracker.debian.org/tracker/CVE-2026-78410>.

R3.1 permanece **PARCIAL** y R5 permanece **PARCIAL**. La actualización de
base, el escaneo completo y la regresión local ya se ejecutaron; para cerrar
D-025 aún se requiere una actualización oficial compatible o una decisión
documentada del Owner/Seguridad sobre las 26 excepciones temporales.
No declarar `PRODUCTION READY` con esta excepción abierta ni con los gates
externos pendientes.
