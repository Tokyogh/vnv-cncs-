# VINOVA PRO DEMO para Windows

Este paquete instala una demostración local y autocontenida de VINOVA PRO. No requiere Python, PostgreSQL, Redis, Celery, Docker, WSL, Git, VS Code ni conexión a Internet en el equipo de presentación.

## Requisitos

- Windows 10 1809 o posterior, de 64 bits.
- Al menos 3 GB libres durante la instalación.
- Un usuario con permiso para instalar aplicaciones en su propio perfil.
- Un navegador web moderno ya incluido o instalado en Windows.

## Instalación

1. Ejecute `VINOVA-PRO-DEMO-Setup.exe`.
2. Siga el asistente gráfico. La primera inicialización puede tardar varios minutos.
3. El instalador crea e inicia PostgreSQL, el servicio RESP compatible, Celery y la aplicación web, todos limitados a `127.0.0.1`.
4. Abra el acceso directo **VINOVA PRO DEMO**.
5. Abra **Credenciales de demostración** desde el menú Inicio. Ese archivo se genera localmente y no forma parte del instalador ni de Git.

## Abrir y cerrar

- **Iniciar VINOVA PRO DEMO** abre los servicios y el navegador.
- **Cerrar VINOVA PRO DEMO** detiene tareas, cola y base de datos de forma ordenada.
- **Verificar VINOVA PRO DEMO** comprueba base de datos, cola, worker, HTTP y datos sintéticos.
- Los datos se conservan al cerrar y volver a abrir.

## Seguridad de la demostración

- La aplicación, PostgreSQL y Garnet escuchan exclusivamente en loopback.
- Las claves se generan aleatoriamente durante la instalación y permanecen en el perfil local del usuario.
- Se mantienen autenticación, RBAC, CSRF y validaciones del backend.
- El correo usa un backend en memoria y no sale del equipo.
- El worker no consume colas de webhooks, backups ni QA.
- No se incluyen `nd.txt`, `web_carros/`, historial Git, bases reales ni archivos personales.

## Funciones que requieren Internet

La instalación, el arranque, el login y los módulos cargados para la presentación funcionan sin Internet. Mapas externos, enlaces web, proveedores cloud, correo SMTP, Sentry y entregas de webhooks no se configuran para esta demo.

## Desinstalación

Use **Aplicaciones instaladas** de Windows. El desinstalador detiene primero los procesos y pregunta si desea borrar también la base y los datos sintéticos locales.

Este paquete es para demostración local. No constituye un despliegue productivo ni una certificación de seguridad.
