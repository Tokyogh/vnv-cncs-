# Checkpoint — VINOVA Portable

Propósito: conservar evidencia reproducible del cierre de estabilización y de la distribución offline usada para la sustentación. Alcance: infraestructura, instalador, respaldos, certificación local aislada y publicación de `integration/lite-pro`. Audiencia: propietario, desarrollo, QA y Operaciones.

## Estado y referencias

- Bloque: estabilización, portabilidad y certificación local aislada; implementación y pruebas técnicas completadas el 3 de diciembre de 2026.
- Rama: `integration/lite-pro`.
- Versión estable original: `98c1c026337b90f14a33d4369b9f5c1edeaccc3e` (R14.3), idéntica a `origin/integration/lite-pro` al iniciar la misión.
- Candidato incorporado al paquete: `550d267c745e49b7d360e27357a56ce08d579f00` (R14.3.1).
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
- Manifiesto: versión R14.3.1, formato 2, 726 archivos sellados y cinco imágenes exactas; verificación posterior a la actualización aprobada en el original y en la copia operativa.
- Sellos finales idénticos en ambas copias: `manifest.json` SHA-256 `78ee3315632f6b0a5b81254176af55950a516d96552ff371208d88fcc0bf5e92`; `SHA256SUMS.txt` SHA-256 `70e7938698e4279fd2e628f77bd2561da5e1c99ad3676099cdfab180bf50d3f7`; `vinova-images.tar` SHA-256 `17fa581c2b717fec8828743a5884177c3e0568ca56a510e77c0c8c203a210074`.
- Componentes actualizados: `docker-compose.yml` SHA-256 `4b7da164f2677ccf2ef598d3749056a59f72234a5c8f114a17f8aec2fe6ae0b0`; `instalador.py` SHA-256 `a70a7a4065b5f41445926bd8aa873579c4c6b79e37b312c038ccb67f891449cf`; archivo fuente SHA-256 `d58a485b13b78279e1c74a2218645dddccda698b906ce06be490c8835abe3137`.
- Tamaño lógico aproximado: 13,91 GB; `vinova-images.tar`: 506.661.888 bytes. El manifiesto exige al menos 4 GiB libres antes de instalar, además del espacio ocupado por el paquete.
- Imágenes: aplicación, PostgreSQL, Redis, Nginx y Mailpit; sus IDs, tamaños y arquitectura están registrados en `manifest.json` y en los cinco SBOM CycloneDX 1.7 de `run/portable/`.
- Persistencia incluida: dump lógico PostgreSQL, roles, Redis AOF/RDB, 25 archivos multimedia, 125 documentos privados y evidencia QA histórica. Los enlaces físicos locales evitan duplicar la evidencia pesada durante la generación.
- El original permanece en `dist/VINOVA-PORTABLE-ENTREGA-SEGURA/`; la copia operativa independiente está en `C:\PRUEBA-COLEGIO\VINOVA-PORTABLE-ENTREGA-SEGURA`. La actualización preservó `.env.runtime`, estado, logs, respaldos, storage y volúmenes de la copia.

## Certificación local aislada

- Proyecto certificado: `vinova-portable-cert7`, puerto HTTP alternativo 8091, redes y seis volúmenes nuevos. Las imágenes proceden del TAR/manifiesto y no se reconstruyeron ni descargaron durante la instalación.
- Servicios persistentes: Nginx, Gunicorn, PostgreSQL, Redis, Mailpit, Celery Worker y Celery Beat, todos sanos. `app_init` terminó correctamente como tarea de inicialización.
- Datos: 117 de 117 tablas comparadas con conteos exactos, sin diferencias; cero migraciones pendientes y cero claves foráneas sin validar.
- Archivos: multimedia 25/25 y privados 125/125, sin ausentes, extras ni diferencias SHA-256.
- Flujos reales: el paquete final `cert7` aprobó instalación rápida, restauración, reejecución idempotente, healthchecks, Redis `PONG` e inicio de sesión normal con una cuenta existente. Parada, inicio y reinicio se aprobaron antes en `cert5` con el mismo instalador, antes de los cambios posteriores limitados a conteos de evidencia y a la imagen de Mailpit.
- Navegador histórico: Chromium, Firefox y WebKit aprobaron `/`, `/vehicles/`, `/accounts/login/`, `/health/live/` y `/health/ready/`; cero errores de consola y cero overflow a 390 px. Esa evidencia precede la habilitación del acceso rápido QA y se conserva sin presentarla como repetida para R14.3.1.
- Acceso rápido R14.3.1: ocho perfiles sintéticos aprobaron inicio de sesión HTTP real con CSRF y sesión nueva; siete finalizaron en `/dashboard/` y cliente en `/mi-cuenta/`. El selector no expone usuarios, correos ni contraseñas, y las ocho acciones quedaron auditadas como `qa.profile_login` en entorno `portable`.
- Tiempos medidos en el candidato final: instalación efectiva 3 min 12 s; reejecución idempotente 58 s; verificación íntegra 27–42 s según caché de archivos.
- Una primera instalación de `cert7` falló al copiar el AOF de Redis por falta de memoria porque stacks de certificación anteriores se habían reiniciado con Docker Desktop. Se detuvieron solo esos contenedores de prueba, se preservaron sus volúmenes y el reintento del mismo paquete aprobó. El entorno habitual `vinova-cns` no fue limpiado ni reconstruido.

## Pruebas y cadena de suministro

- Instalador: 7 autopruebas aprobadas, incluidas corrupción, rutas con espacios, puertos ocupados, Docker inaccesible, aislamiento de volúmenes y entorno sellado.
- Regresión focalizada: 105 pruebas Pytest aprobadas en 25,94 s para health, exposición de información, controles defensivos, login, dashboard y smoke de despliegue.
- Django: `check` sin incidencias, `makemigrations --check --dry-run` sin cambios y cero migraciones pendientes dentro de `cert7`.
- Ruff aprobó el código portable; `git diff --check` quedó sin errores.
- R14.3.1: 27 pruebas focalizadas de acceso QA e instalador aprobaron; la regresión de reutilización de alcance sintético aprobó dentro de 21 pruebas del módulo. `manage.py check` no reportó incidencias, readiness devolvió HTTP 200 y Redis respondió `PONG` en la copia operativa.
- Auditor bilingüe: el código de esta misión quedó sin omisiones. El modo estricto sigue señalando únicamente los encabezados históricos de `descargar.py` e `iniciar.py`, archivos del propietario preservados fuera del bloque.
- `pip-audit`: 55 dependencias evaluadas, cero vulnerabilidades conocidas.
- Gitleaks: cero hallazgos en `docker/`, `portable/` y `scripts/portable/`. El escaneo histórico global no es concluyente porque una versión histórica de un PDF no pudo analizarse; no se presenta como cobertura completa del historial.
- SBOM: cinco documentos CycloneDX válidos, con 163, 47, 21, 71 y 72 componentes para aplicación, PostgreSQL, Redis, Nginx y Mailpit respectivamente.

## Riesgos, límites y veredicto

- Trivy 0.76.2 con base vigente reportó 0 HIGH/0 CRITICAL en PostgreSQL, Redis, Nginx y Mailpit parcheado.
- La imagen web conserva 56 ocurrencias HIGH correspondientes a 13 CVE únicas y 0 CRITICAL. Debian las clasifica como `affected` o `fix_deferred`; el escaneo no ofrece `FixedVersion` y la imagen base oficial ya estaba actualizada. Este riesgo alto no se acepta unilateralmente y bloquea una promoción productiva.
- La imagen web R14.3.1 fue reconstruida con los paquetes disponibles el 3 de diciembre de 2026. El resultado Trivy histórico anterior no debe atribuirse automáticamente al nuevo ID; se mantiene el riesgo abierto hasta registrar el escaneo focalizado actualizado.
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
- `d698ae8b`, `b3973851` — acceso rápido local y aprovisionamiento automático de perfiles QA.
- `c7ee7cd1`, `550d267c` — validación sin escrituras y reutilización segura del alcance QA sintético existente.

## Próxima acción exacta

La misión R14.3.1 y su checkpoint quedaron publicados por fast-forward en `origin/integration/lite-pro`, sin divergencia al verificar el remoto. Para la sustentación puede usarse de inmediato la copia operativa en `C:\PRUEBA-COLEGIO\VINOVA-PORTABLE-ENTREGA-SEGURA`; para traslado, transferir el original homónimo de `dist`, abrir `INSTALAR-VINOVA.bat` y elegir **1. Instalar VINOVA**. La próxima acción reservada es la prueba física en otra computadora del laboratorio.

## Identidad selectiva de imágenes — diciembre de 2026

- La validez de una imagen dejó de depender de que el tag exista o de labels OCI genéricos. Cada servicio declara `io.vinova.build.fingerprint`, calculado desde Dockerfile, contexto efectivo y argumentos de dependencias.
- El modo repositorio/ZIP inspecciona siempre la huella y `linux/amd64`. Una etiqueta obsoleta se trata igual que una ausente; una etiqueta perdida sólo se recupera desde un candidato local con huella exacta y no ambigua.
- La reconstrucción se ejecuta servicio por servicio. Las capas continúan bajo la caché de Docker y las imágenes vigentes no se vuelven a inventariar globalmente ni se recompilan.
- El generador offline aplica la misma identidad por servicio. Ya no obliga a reconstruir las cinco imágenes por cada commit: una revisión distinta es reutilizable cuando sus inputs de runtime permanecen idénticos.
- `manifest.json` pasa a formato 3 e incluye `image_fingerprints`, además de IDs y labels completos. El instalador offline rechaza manifiestos sin esa relación o con identidades inconsistentes.
- `vinova-images.tar` sólo se conserva cuando el manifiesto anterior contiene exactamente los mismos tags e IDs. Si cambia una imagen, el TAR se reexporta; si no cambia ninguna, se evita regenerar el archivo completo.
- `INSTALAR-VINOVA.bat` conserva el menú y ahora reenvía argumentos CLI, lo que permite comprobar `status`, `start`, `stop`, `verify` y `repair` sin introducir otro lanzador.

## Cierre correctivo de portabilidad posterior a la prueba escolar

- **Modalidades diferenciadas:** `portable/instalador.py` reconoce primero una entrega completa y mantiene obligatorios `manifest.json`, TAR e integridad SHA-256. Si esos artefactos privados no existen pero sí la estructura completa del repositorio, delega en `descargar.py` e `iniciar.py`. Una carpeta incompleta se rechaza; no se fabrica un manifiesto ni se omite la verificación portable.
- **Imágenes:** el instalador convencional obtiene del modelo resuelto de Compose las etiquetas requeridas, inspecciona plataforma y etiquetas OCI estables y recupera únicamente candidatos compatibles y no ambiguos. La prueba real recuperó seis etiquetas desde las imágenes R14.3.1 ya cargadas. No hubo descarga ni reconstrucción.
- **Nginx:** no se reconstruyó. El Compose convencional no contiene Nginx y la imagen portable no cambió; regenerarla no aportaría corrección al incidente y rompería la reutilización solicitada.
- **Base de datos:** la restauración se ejecuta con `--single-transaction`, clasifica base vacía, inicialización parcial y datos operativos, y nunca restaura encima de datos existentes. Una inicialización parcial se conserva como `*_pre_restore_*`; un fallo deja la transacción revertida y permite reanudar. En la instalación convencional aislada de esta máquina se restauraron 117 tablas desde `backups/vinova.dump`.
- **Inicio y persistencia:** `iniciar.py` repara etiquetas compatibles antes de arrancar con `--no-build --pull never`. El ciclo detener/iniciar mantuvo 122 usuarios antes y después; HTTP de vida respondió correctamente y PostgreSQL, Redis, Mailpit, Celery Beat y el runtime quedaron saludables durante la comprobación.
- **Perfiles QA:** el aprovisionamiento idempotente confirmó ocho cuentas sintéticas. Las 21 regresiones de autenticación aprobaron y ocho sesiones HTTP reales con CSRF redirigieron siete roles a `/dashboard/` y cliente a `/mi-cuenta/`.
- **Pruebas correctivas:** 21 pruebas unitarias del instalador cubren detección de modalidad, integridad, recuperación selectiva de imágenes, base vacía, inicializada, preservación de datos, interrupción y reejecución. Ruff, compilación Python y `git diff --check` aprobaron.
- **Paquetes:** el generador admite actualización selectiva: conserva el TAR de más de 13 GiB y los hashes previamente sellados de componentes no modificados, y recalcula solo instalador, documentación, entorno, archivo fuente, manifiesto y SHA-256 afectados.
- **Riesgo pendiente:** la prueba física en otra computadora continúa reservada al laboratorio. La detección de imágenes rechaza candidatos ambiguos y construye solo el servicio faltante cuando no puede demostrar una identidad compatible.

## Validación focalizada de identidad y distribución — 9 de diciembre de 2026

- Se invalidaron de forma controlada las etiquetas convencionales que no contenían la huella actual. La recuperación posterior repuso las seis etiquetas requeridas desde imágenes locales con identidad exacta, sin descarga ni compilación.
- Las cinco imágenes offline vigentes se reutilizaron con `--skip-build`. Dos regeneraciones consecutivas conservaron el mismo `vinova-images.tar` porque la relación completa etiqueta→ID no cambió; el manifiesto formato 3 y sus sumas se regeneraron para la revisión actual.
- Una instalación limpia aislada restauró un dump sintético de QA, ejecutó `app_init` con código 0 y dejó web, Nginx, PostgreSQL, Redis, Mailpit, Celery Worker y Celery Beat sanos. Readiness y Mailpit respondieron HTTP 200.
- `INSTALAR-VINOVA.bat stop` y `start --no-browser` detuvieron y reanudaron el proyecto sin reconstruir ni descargar. Se conservaron el identificador interno de PostgreSQL, las 109 migraciones aplicadas, el volumen nombrado y el checkpoint de restauración; el dump no se importó otra vez.
- Las regresiones focalizadas cubren huella por código/dependencias, exclusiones del contexto, etiqueta obsoleta, reconstrucción de un solo servicio, artefacto web compartido, recuperación de tags, manifiesto obligatorio, integridad, persistencia y reanudación por BAT.
- Esta evidencia es local y aislada. No sustituye la prueba física en otro equipo ni amplía el alcance a módulos empresariales, Brevo, R15 o UX/UI.

## Integración Brevo SMTP — 10 de diciembre de 2026

- El perfil Brevo fija relay, puerto 587, STARTTLS, usuario y remitente; sólo la clave y el origen HTTPS público proceden del entorno. Los checks rechazan credencial ausente y enlaces locales o privados.
- Activación, reenvío y recuperación usan el origen canónico. Cuentas y notificaciones comparten transporte con `Message-ID` opaco, reintentos acotados y logs sin destinatarios ni secretos.
- Facturas, documentos y otros eventos transaccionales generan una entrega email persistente cuando la preferencia del cliente lo permite. La aceptación SMTP no se registra como entrega efectiva.
- Mailpit permaneció independiente: aceptó el mensaje focalizado y la API confirmó su recepción local.
- La prueba TLS real llegó a Brevo, pero la autenticación fue rechazada con SMTP `525`; no se aceptó ni entregó ningún correo externo. Se necesita una clave SMTP activa para repetirla.
- El árbol, la imagen y su configuración contienen cero claves SMTP. Una única construcción actualizó web/worker/beat; PostgreSQL, Redis, Nginx y Mailpit se reutilizaron. Imagen web `sha256:cabfd2c0b18d…`, huella `f38f475ea4f3…`.
- Evidencia focalizada: 95 pruebas aprobadas, 2 skips condicionados ya documentados, Ruff, Django check, migraciones, Compose e inspección de imagen aprobados. No se ejecutó la suite integral.
- Sigue pendiente definir `VINOVA_PUBLIC_BASE_URL` del entorno real y confirmar recepción, activación y recuperación desde el buzón/dispositivo externo.
