# Checkpoint — VINOVA Portable

Propósito: conservar evidencia reproducible del cierre de estabilización y de la distribución offline usada para la sustentación. Alcance: infraestructura, instalador, respaldos, certificación local aislada y publicación de `integration/lite-pro`. Audiencia: propietario, desarrollo, QA y Operaciones.

## Estado y referencias

- Bloque: estabilización, portabilidad y certificación local aislada; implementación y pruebas técnicas completadas el 3 de diciembre de 2026.
- Rama: `integration/lite-pro`.
- Versión estable original: `98c1c026337b90f14a33d4369b9f5c1edeaccc3e` (R14.3), idéntica a `origin/integration/lite-pro` al iniciar la misión.
- Candidato incorporado al paquete: `0737bce9e6854d0f1be6be1de65e4bbac3e5d42e`.
- UX/UI preservada y suspendida: rama local limpia `design/ux-ui-evolution`, checkpoint `47a70947604c182fcfa39e7c9d47d453792a8445`. Para retomarla, cambiar a esa rama solo en el repositorio de desarrollo; el paquete portable no es un entorno de desarrollo.
- Entorno comprobado: Windows 11, WSL 2.7.10, Docker Desktop 4.95.0, Engine 29.8.2 y Compose 5.6.0 sobre `linux/amd64`.

## Infraestructura y distribución

- Se reprodujo el fallo de construcción: los repositorios Alpine ya ofrecían revisiones posteriores de `libcrypto3` y `libssl3`, por lo que los pines de revisión eliminados del índice eran irresolubles.
- PostgreSQL, Redis y Nginx conservan bases fijadas por digest y aplican actualizaciones disponibles sin fijar revisiones APK efímeras. Las reconstrucciones limpias finalizaron correctamente.
- Mailpit se reconstruyó desde el digest upstream fijado, con paquetes actualizados y usuario no root `65532:65532`.
- El Compose portable no contiene `build`, usa `pull_policy: never`, publica solo en loopback y separa red de borde, red interna y volúmenes por proyecto.
- El instalador usa únicamente biblioteca estándar de Python. Implementa menú y CLI para instalar, iniciar, detener, reiniciar, diagnosticar, verificar, reparar y consultar estado; conserva checkpoints, detecta puertos y valida manifiesto, SHA-256 e IDs de imágenes antes de mutar el runtime.
- El despliegue ordinario usa `--no-build` y `--pull never`; no requiere Git, PyPI, Docker Hub ni repositorios APK/APT una vez que Docker y WSL2 funcionan.

## Artefacto definitivo

- Ruta privada local: `dist/VINOVA-PORTABLE-ENTREGA-SEGURA/`.
- Formato: carpeta transferible NTFS/exFAT con `INSTALAR-VINOVA.bat`, instalador Python, Compose, entorno sellado, respaldos, storage, evidencia histórica, código fuente, manifiesto y sumas SHA-256.
- Manifiesto: versión R14.3, formato 1, 726 archivos sellados y cinco imágenes exactas; verificación posterior a la certificación aprobada.
- Tamaño lógico aproximado: 13,91 GB; `vinova-images.tar`: 390.610.944 bytes. El manifiesto exige al menos 4 GiB libres antes de instalar, además del espacio ocupado por el paquete.
- Imágenes: aplicación, PostgreSQL, Redis, Nginx y Mailpit; sus IDs, tamaños y arquitectura están registrados en `manifest.json` y en los cinco SBOM CycloneDX 1.7 de `run/portable/`.
- Persistencia incluida: dump lógico PostgreSQL, roles, Redis AOF/RDB, 25 archivos multimedia, 125 documentos privados y evidencia QA histórica. Los enlaces físicos locales evitan duplicar la evidencia pesada durante la generación.
- El estado temporal `.env.runtime` y `.vinova-portable-state.json` de `cert7` se archivó fuera de la entrega; el instalador lo regenerará en la computadora destino.

## Certificación local aislada

- Proyecto certificado: `vinova-portable-cert7`, puerto HTTP alternativo 8091, redes y seis volúmenes nuevos. Las imágenes proceden del TAR/manifiesto y no se reconstruyeron ni descargaron durante la instalación.
- Servicios persistentes: Nginx, Gunicorn, PostgreSQL, Redis, Mailpit, Celery Worker y Celery Beat, todos sanos. `app_init` terminó correctamente como tarea de inicialización.
- Datos: 117 de 117 tablas comparadas con conteos exactos, sin diferencias; cero migraciones pendientes y cero claves foráneas sin validar.
- Archivos: multimedia 25/25 y privados 125/125, sin ausentes, extras ni diferencias SHA-256.
- Flujos reales: el paquete final `cert7` aprobó instalación rápida, restauración, reejecución idempotente, healthchecks, Redis `PONG` e inicio de sesión normal con una cuenta existente. Parada, inicio y reinicio se aprobaron antes en `cert5` con el mismo instalador, antes de los cambios posteriores limitados a conteos de evidencia y a la imagen de Mailpit.
- Navegador: Chromium, Firefox y WebKit aprobaron `/`, `/vehicles/`, `/accounts/login/`, `/health/live/` y `/health/ready/`; cero errores de consola, cero overflow a 390 px, atajo QA ausente y redirección autenticada al dashboard.
- Tiempos medidos en el candidato final: instalación efectiva 3 min 12 s; reejecución idempotente 58 s; verificación íntegra 27–42 s según caché de archivos.
- Una primera instalación de `cert7` falló al copiar el AOF de Redis por falta de memoria porque stacks de certificación anteriores se habían reiniciado con Docker Desktop. Se detuvieron solo esos contenedores de prueba, se preservaron sus volúmenes y el reintento del mismo paquete aprobó. El entorno habitual `vinova-cns` no fue limpiado ni reconstruido.

## Pruebas y cadena de suministro

- Instalador: 7 autopruebas aprobadas, incluidas corrupción, rutas con espacios, puertos ocupados, Docker inaccesible, aislamiento de volúmenes y entorno sellado.
- Regresión focalizada: 105 pruebas Pytest aprobadas en 25,94 s para health, exposición de información, controles defensivos, login, dashboard y smoke de despliegue.
- Django: `check` sin incidencias, `makemigrations --check --dry-run` sin cambios y cero migraciones pendientes dentro de `cert7`.
- Ruff aprobó el código portable; `git diff --check` quedó sin errores.
- Auditor bilingüe: el código de esta misión quedó sin omisiones. El modo estricto sigue señalando únicamente los encabezados históricos de `descargar.py` e `iniciar.py`, archivos del propietario preservados fuera del bloque.
- `pip-audit`: 55 dependencias evaluadas, cero vulnerabilidades conocidas.
- Gitleaks: cero hallazgos en `docker/`, `portable/` y `scripts/portable/`. El escaneo histórico global no es concluyente porque una versión histórica de un PDF no pudo analizarse; no se presenta como cobertura completa del historial.
- SBOM: cinco documentos CycloneDX válidos, con 163, 47, 21, 71 y 72 componentes para aplicación, PostgreSQL, Redis, Nginx y Mailpit respectivamente.

## Riesgos, límites y veredicto

- Trivy 0.76.2 con base vigente reportó 0 HIGH/0 CRITICAL en PostgreSQL, Redis, Nginx y Mailpit parcheado.
- La imagen web conserva 56 ocurrencias HIGH correspondientes a 13 CVE únicas y 0 CRITICAL. Debian las clasifica como `affected` o `fix_deferred`; el escaneo no ofrece `FixedVersion` y la imagen base oficial ya estaba actualizada. Este riesgo alto no se acepta unilateralmente y bloquea una promoción productiva.
- El `.env` raíz ya estaba versionado desde el commit histórico `3fdf01e1` y no cambió en esta misión. La visibilidad del remoto no pudo verificarse independientemente con las herramientas disponibles; si contiene credenciales reales, deben rotarse porque retirar el archivo del árbol actual no revocaría una exposición previa.
- La certificación es local y aislada sobre el motor Docker existente; no equivale a prueba física en una segunda computadora, beta humana, aceptación empresarial ni certificación independiente.
- SRI, GA4 y proveedores opcionales permanecen desactivados o condicionados. No se ejecutó VINOVA LAB, no se desplegó a producción y no se declara `PRODUCTION READY`.
- Veredicto: el paquete es candidato funcional para traslado offline y prueba de sustentación en una computadora compatible, condicionado a la prueba física del laboratorio. No es candidato autorizado para producción mientras el riesgo HIGH no sea remediado o aceptado por la autoridad correspondiente.

## Commits de la misión

- `bf855b28` — corrección de pines APK frágiles.
- `2c059779` — instalador y herramientas de distribución offline.
- `e60723b6`, `cc44eda5`, `11cd0567`, `4f6927ba` — aislamiento, restauración, loopback, idempotencia y entorno sellado.
- `325eae75` — conteos exactos de base de datos.
- `0737bce9` — Mailpit parcheado y certificación real en tres navegadores.

## Próxima acción exacta

La misión quedó publicada por fast-forward en `origin/integration/lite-pro`. Transferir únicamente `VINOVA-PORTABLE-ENTREGA-SEGURA`, abrir `INSTALAR-VINOVA.bat`, elegir **1. Instalar VINOVA** y ejecutar la prueba física en una computadora del laboratorio. Si falla un requisito institucional, conservar `logs/` y entregar el diagnóstico al administrador sin eludir sus políticas.
