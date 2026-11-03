# Informe F18 — Instalador Windows autónomo

## Arquitectura seleccionada

| Componente | Implementación incluida | Motivo |
|---|---|---|
| Aplicación | Django y código VINOVA PRO en instantánea sin historial Git | Mantiene modelos, servicios, autorizaciones y migraciones reales. |
| Python | CPython 3.12 embebido x64 y dependencias fijadas | No depende de Python ni `pip` del equipo destino. |
| Base de datos | PostgreSQL 16 portable | Conserva el motor crítico real; no se sustituye por SQLite. |
| Cola/cache | Garnet x64 con protocolo RESP, autenticación y AOF | Alternativa nativa Windows con licencia MIT, sometida a prueba con Django/Celery. |
| Tareas | Celery en pool `solo` para Windows y Celery Beat | Mantiene el procesamiento real sin requerir Redis/Linux. |
| HTTP | Waitress limitado a `127.0.0.1` | Servidor WSGI compatible con Windows, sin servidor de desarrollo. |
| Instalador | Inno Setup 7, instalación por usuario | Asistente gráfico, accesos directos y desinstalación sin requerir consola. |

## Aislamiento y datos

- Binarios: `%LOCALAPPDATA%\Programs\VINOVA PRO Demo`.
- Datos persistentes: `%LOCALAPPDATA%\VINOVA PRO Demo`.
- PostgreSQL, Garnet y HTTP escuchan sólo en `127.0.0.1` y seleccionan puertos libres.
- Secretos y credenciales se generan durante la instalación, se guardan fuera de Git y no aparecen en este informe.
- Los seeds existentes crean datos exclusivamente sintéticos y cuentas por rol; el aprovisionador valida login, RBAC y accesos denegados.
- Correo, telemetría, cloud storage y claves de mapas permanecen desactivados o locales.

## Alcance de verificación

La construcción automatizada debe registrar por separado:

- integridad SHA-256/SHA-512 de componentes descargados;
- importación del runtime Python;
- arranque real de PostgreSQL y Garnet;
- migraciones y carga sintética;
- login y sondas RBAC ejecutadas por el aprovisionador;
- worker Celery y operación RESP de lectura/escritura;
- endpoints HTTP `live` y `ready`;
- cierre, reinicio y persistencia;
- instalación/desinstalación real en Windows.

## Evidencia ejecutada

Se ejecutaron estas comprobaciones sobre Windows 11 x64 del equipo de desarrollo:

- construcción del runtime embebido e importación de Django, Celery, psycopg, Redis, Waitress y WhiteNoise;
- ejecución de `initdb`, migraciones, `collectstatic` y todos los seeds sintéticos previstos;
- instalación silenciosa desde cero del ejecutable compilado, sin descargas durante la instalación;
- inicio real de PostgreSQL, Garnet, Celery Worker, Celery Beat y Waitress;
- recuperación acotada del worker Celery ante una terminación inicial y confirmación posterior mediante `PING`;
- sondas HTTP `live` y `ready`, lectura/escritura RESP y comprobación de datos sintéticos;
- validación de login y respuestas RBAC para las 13 cuentas de rol durante el aprovisionamiento;
- respuestas HTTP 200 en dashboards y pantallas de administrador, vehículos, inventario, ventas, facturación, ayuda y portal cliente;
- existencia sintética de 3 vehículos, 5 ítems de inventario, 2 ventas, 1 factura, 17 artículos de ayuda y 1 código VNV activo;
- cierre sin puertos residuales, reinicio, repetición de la sonda y conservación de los mismos conteos;
- extracción y arranque del paquete de contingencia, con verificación integral exitosa;
- verificación de 11.958 entradas del manifiesto SHA-256: 0 ausentes y 0 discrepancias;
- Gitleaks 8.30.1 sobre código VINOVA y lanzadores: 0 hallazgos; el escaneo ampliado clasificó 112 coincidencias `generic-api-key` exclusivamente en ejemplos/metadatos públicos de Botocore y declaraciones de tipos de Cryptography, y se repitió con excepciones por ruta específicas y justificadas;
- desinstalación, parada de procesos y eliminación de los datos sintéticos en la prueba silenciosa.

Los hashes finales del instalador y de la contingencia constan en `SHA256SUMS.txt`. Las credenciales y el código VNV fueron generados localmente, no se imprimieron y no forman parte del paquete ni de Git.

## Estado real

El instalador y la contingencia fueron probados funcionalmente en el equipo de desarrollo. No se ejecutó todavía una prueba en una máquina virtual Windows limpia y, por tanto, este informe no afirma ese gate. El equipo de desarrollo sí tiene herramientas previamente instaladas, aunque la ejecución verificada utilizó los runtimes incluidos en el paquete.

## Limitaciones

- El paquete es una demo local, no un despliegue productivo.
- No se afirma `PRODUCTION READY`, certificación legal ni seguridad absoluta.
- La firma Authenticode del ejecutable requiere un certificado de firma de código autorizado y no se inventa ni omite silenciosamente.
- El ejecutable entregado no está firmado con Authenticode; Windows puede mostrar una advertencia de reputación.
- El uso comercial de Inno Setup debe revisarse conforme a sus términos vigentes antes de distribuir el instalador fuera de la evaluación.
