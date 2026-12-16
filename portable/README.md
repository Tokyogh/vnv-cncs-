# VINOVA Portable Lite Pro

Instala VINOVA en una PC con Windows 10/11, WSL2 y Docker Desktop, sin configurar nada a mano. Dirigido al propietario, a docentes y al personal del laboratorio.

## Instalar (forma principal: «Download ZIP» de GitHub)

1. En GitHub: **Code → Download ZIP**. Clic derecho sobre el ZIP → **Extraer todo** (en una ruta corta, por ejemplo `C:\VINOVA`).
2. Abra `INSTALAR-VINOVA-PORTABLE.bat` (en la raíz) o `portable\INSTALAR-VINOVA.bat`. Si Windows muestra «Windows protegió su PC»: **Más información → Ejecutar de todas formas**.
3. Espere. En una PC sin instalación previa, el BAT instala directamente, sin menú: descarga la versión publicada, la verifica (SHA-256), importa las imágenes, restaura la base, migra y comprueba que todo responda.
4. Al terminar se abre `http://127.0.0.1:8088/`. Entre con los usuarios de la base o con los perfiles QA de acceso rápido.

También funciona con el ZIP de datos del Release o con una carpeta copiada completa. Las tres vías usan el mismo instalador.

## Sin internet (USB)

Copie la carpeta extraída y ponga dentro de `portable\` (o en la raíz de la carpeta) los dos assets del Release: `vinova-images.tar` y `vinova-portable-data-<commit>.zip`. Si existe, añada también `vinova-portable-media-<commit>-N.zip`. El instalador los acepta si su SHA-256 coincide con `release-assets.json` y no necesita descargar nada.

## Requisitos

- Windows 10/11 x64 con virtualización, WSL2 y Docker Desktop en modo Linux (Compose v2).
- Python 3.10 o superior. Si falta, el BAT intenta instalar Python 3.12 solo para el usuario (sin administrador) mediante `winget`.
- Puerto **8088 fijo**. Si otro programa o carpeta lo ocupa, el instalador dice cuál (contenedor y carpeta, o programa y PID) y se detiene. Mailpit usa 8026 o el siguiente libre.
- Espacio: se comprueba antes de descargar y de importar las imágenes.

## Situaciones que el instalador resuelve solo

- **Docker Desktop apagado:** lo detecta, intenta abrirlo y espera hasta 4 minutos. Si el motor está bloqueado (error 500, típico tras suspender la PC), indica cómo reiniciarlo.
- **Sin permisos de administrador:** no falla. Solo el modo completo (activar WSL) necesita administrador; el instalador lo explica y sigue con lo demás. Si la cuenta no está en el grupo `docker-users`, lo indica.
- **Corte de internet o cierre de la ventana:** vuelva a ejecutar el BAT. La descarga se reanuda donde quedó y la instalación continúa sin repetir lo hecho.
- **Respaldo en `database\vinova.dump` o en `backups\vinova.dump`:** se usa el primero que exista.
- **Reinstalar sobre datos existentes:** si la base ya tiene datos reales, no se restaura encima. Una base que solo tiene el esquema o las cuentas QA de un intento anterior se conserva con otro nombre (`*_pre_restore_*`) antes de restaurar.
- **Tablas de una instalación anterior** (por ejemplo `accounts_clientinvitation already exists`): si el esquema ya existe completo, la migración se registra sin ejecutar SQL. Si no, el error se explica sin tocar datos.
- **Imagen con etiqueta ausente** (por ejemplo Mailpit): se vuelve a etiquetar a partir de la imagen idéntica por ID, o se reimporta desde el TAR.
- **Reinstalar desde otra carpeta:** se reutilizan los secretos guardados en el volumen privado y la contraseña de PostgreSQL se alinea. Los datos y el 2FA siguen funcionando.
- **Archivos locales distintos a los del Release:** no se borran; se apartan en `anteriores\<fecha>\`.
- **Stock mínimo fraccionario** (por ejemplo 7,50): la migración lo redondea hacia arriba (8) y lo deja en el registro. Si hay cantidades reales o reservadas fraccionarias, se detiene con un aviso claro y no modifica conteos.

## Menú (cuando ya está instalado)

1 Instalar · 2 Actualizar sin reemplazar datos · 3 Iniciar · 4 Detener · 5 Reiniciar · 6 Diagnosticar · 7 Verificar integridad · 8 Reparar · 9 Estado · 10 Guardar registros de servicios.

Los registros quedan en `portable\logs\` (sin credenciales). Ahí se copian también las últimas líneas del servicio que falle.

## Comandos manuales

No use `docker compose` desde la raíz del repositorio: ese archivo es el de desarrollo, y por eso aparece `no such service: nginx`. Use una de estas formas:

```text
portable\INSTALAR-VINOVA.bat compose ps
portable\INSTALAR-VINOVA.bat compose logs --tail 100 web
docker compose -p vinova-portable --env-file portable\.env.runtime -f portable\docker-compose.yml ps
```

Automatización: `INSTALAR-VINOVA.bat install --no-browser`, `start`, `stop`, `status`, `diagnose`, `verify`, `repair`, `logs`. Todo usa imágenes locales con `--no-build --pull never`.

## PC de desarrollo del propietario: ver los cambios en 8088

`ACTUALIZAR.bat` (raíz del repositorio) deja `http://127.0.0.1:8088` sirviendo el código actual de la carpeta, con o sin commit. Hace lo siguiente:

- comprueba que 8088 sea de esta carpeta;
- si cambió la huella de la imagen web, hace un respaldo `pg_dump` en `portable\backups\` y reconstruye solo esa imagen;
- cambia la versión de estáticos (la caché del navegador no muestra lo viejo);
- recrea `app_init`, `web`, `celery_worker`, `celery_beat` y `nginx`;
- comprueba por HTTP el commit, los cambios locales, la huella y los estáticos servidos.

Nunca borra volúmenes, imágenes, respaldos ni la base.

## Generar y publicar el Release (propietario)

Desde un checkout limpio de `integration/lite-pro`, con 8088 en marcha:

```text
python scripts/portable/build_portable.py --full-release --output dist/VINOVA-PORTABLE-FULL-<sha8>
python scripts/portable/build_data_zip.py --package dist/VINOVA-PORTABLE-FULL-<sha8>
python publicar_release_vinova.py
```

`--full-release` incluye `.env` con credenciales, un `pg_dump` fresco de la base de 8088, multimedia y almacenamiento privado de 8088, evidencia y fuente. `build_data_zip.py` genera el ZIP sin prefijo `./`, separa la multimedia si supera 2 GiB y escribe `release-assets.json` con la siguiente revisión. El paquete contiene credenciales: publíquelo solo cuando el propietario lo ordene.
