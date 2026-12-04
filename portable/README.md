# VINOVA Portable R14.3

Propósito: instalar la versión de sustentación de VINOVA tanto desde la entrega portable completa como desde un clon o ZIP del repositorio. Alcance: Windows 10/11 x64 con WSL2 y Docker Desktop en modo Linux. Audiencia: propietario, docentes y personal del laboratorio.

## Dos modalidades compatibles

- **Entrega portable completa:** contiene `manifest.json`, `vinova-images.tar` y sus SHA-256. Se valida estrictamente, funciona offline y nunca construye ni descarga imágenes.
- **Repositorio o ZIP de GitHub:** no contiene esos artefactos privados. El mismo BAT lo detecta y delega en `descargar.py` e `iniciar.py`; reutiliza imágenes y capas compatibles, recupera etiquetas por identidad OCI y construye únicamente un servicio realmente ausente.

La ausencia del manifiesto solo es válida cuando se detecta la estructura completa del repositorio. Una copia portable incompleta sigue rechazándose; no se simula ni se omite su integridad.

## Instalación rápida

1. Copie completa la carpeta `VINOVA-PORTABLE` a un disco NTFS o exFAT.
2. Abra `INSTALAR-VINOVA.bat`.
3. Elija **1. Instalar VINOVA** y luego **1. rápido**.
4. Espere la confirmación y use la dirección mostrada. El navegador se abrirá automáticamente.

No ejecute comandos Docker manualmente ni mueva archivos individuales fuera de la carpeta.

## Requisitos

- Windows 10/11 x64 con virtualización habilitada. La interfaz se publica solo en `127.0.0.1`.
- Python 3.10 o superior.
- WSL2 operativo.
- Docker Desktop con contenedores Linux y Docker Compose v2.
- 8 GiB de RAM recomendados; 4 GiB es el mínimo técnico limitado.
- El espacio mínimo exacto se valida desde `manifest.json` antes de instalar.
- Puerto HTTP 8088 y Mailpit 8026 preferentes; el instalador selecciona alternativas libres.

## Menú

- **Instalar** verifica sumas, importa imágenes, crea volúmenes aislados, restaura datos, migra y valida HTTP.
- **Iniciar / detener / reiniciar** actúa solo sobre `vinova-portable`.
- **Diagnosticar** revisa Windows, WSL, Docker, Compose, espacio y servicios.
- **Verificar integridad** recalcula SHA-256.
- **Reparar** repone imágenes o contenedores faltantes sin borrar datos.
- **Estado** muestra los servicios reales.

Los registros técnicos quedan en `logs/` y no imprimen credenciales.

## Instalación completa

Ejecute el BAT como administrador, elija instalar y luego modo completo. El instalador habilita las características oficiales `Microsoft-Windows-Subsystem-Linux` y `VirtualMachinePlatform`. Si el paquete incluye el instalador oficial en `requisitos/Docker Desktop Installer.exe`, puede iniciarlo. Windows puede solicitar reinicio; vuelva a ejecutar el mismo BAT después del reinicio.

Si una política institucional bloquea WSL, virtualización o Docker Desktop, entregue al administrador el registro de `logs/`; el instalador no elude esas políticas.

## Recuperación

- Una interrupción no repite una restauración completada; el checkpoint está en `.vinova-portable-state.json`.
- La restauración usa una sola transacción. Una base vacía se restaura directamente; una inicialización parcial sin datos operativos se conserva con nombre `*_pre_restore_*` antes de crear el destino limpio.
- Si ya existen usuarios, vehículos u otros datos operativos, el instalador los conserva y continúa sin restaurar encima.
- `.env` permanece sellado por SHA-256; los puertos elegidos se escriben en `.env.runtime` sin alterar el paquete original.
- **Reparar** no borra volúmenes ni restaura de nuevo la base.
- Para una restauración deliberada desde cero se requiere conservar la instalación actual y usar otro `--project-name`; no elimine volúmenes manualmente.
- La base lógica está en `database/vinova.dump`; los roles preservados están en `database/roles.sql`. PostgreSQL crea idempotentemente el único rol de aplicación a partir del `.env` antes de restaurar.
- Los documentos operativos están en `storage/`; las evidencias QA históricas se conservan en `evidence/qa_reports/` y no se duplican en el volumen de ejecución.

## Diagnóstico frecuente

- **Docker no responde:** abra Docker Desktop y espere a que indique que el motor está en ejecución.
- **WSL incompleto:** ejecute el modo completo como administrador y reinicie solo cuando Windows lo solicite.
- **Contenedores Windows:** cambie Docker Desktop a contenedores Linux.
- **Puerto ocupado:** cierre el proceso si corresponde o deje que el instalador elija otro puerto.
- **Espacio insuficiente:** traslade la carpeta a una unidad NTFS/exFAT con espacio; no quite archivos del paquete.
- **Archivo dañado:** vuelva a copiar el paquete completo y ejecute **Verificar integridad**.
- **Servicios externos:** SRI, Sentry y otros proveedores permanecen desactivados o condicionados; Mailpit cubre el correo local de demostración sin salir a internet.

## Automatización

```text
python instalador.py verify
python instalador.py diagnose
python instalador.py install --no-browser
python instalador.py status
python instalador.py stop
python instalador.py start --no-browser
python instalador.py repair --no-browser
```

Todas las operaciones de despliegue usan imágenes cargadas localmente, `--no-build` y `--pull never`.

## Retomar UX/UI

El desarrollo visual permanece en la rama local `design/ux-ui-evolution`, checkpoint `47a70947`. Tras cerrar esta misión, cambie a esa rama únicamente en el repositorio de desarrollo; la carpeta portable no es un entorno de desarrollo.
