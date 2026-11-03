# F19 — Estado activo

## Estado inicial

- **Fase:** F19.2–F19.9 implementadas en primer bloque estable; F19.10 en curso.
- **Rama:** `integration/lite-pro`.
- **HEAD inicial:** `77233a1d53717bdcead05b5d231c1658c936b37d`.
- **Remoto de desarrollo autorizado:** `origin` → `https://github.com/Tokyogh/vnv-cncs-.git`.
- **Remoto comercial presente, fuera de alcance:** `comercial` → `https://github.com/Tokyogh/vinova-concesionarias.git`.
- **Cambios locales preexistentes que deben preservarse:** `.gitignore`, `AGENTS.md` y eliminación local de `docs/ui/reference-v2.png`.
- **F18:** instalador Windows registrado en el commit inicial; no se reconstruye ni modifica en F19.

## Alcance y bloque activo

F19 implementa agendamiento comercial seguro, verificación de contacto y doble autorización reutilizable. El bloque activo es el inventario focalizado de capacidades existentes para decidir qué reutilizar sin repetir auditorías integrales.

Quedan explícitamente fuera de alcance:

- `web_carros/`, que permanece como referencia de solo lectura;
- `installer/windows_demo/` y la reconstrucción de F18;
- el repositorio comercial y cualquier publicación;
- `nd.txt`, datos personales, credenciales históricas y datos reales;
- merge, despliegue, force push o reescritura de historial.

## Avances

- Verificados rama, HEAD, remotos y estado local antes de actuar.
- Identificados componentes candidatos a reutilización en `leads`, `post_sales`, `notifications`, `security_center`, `enterprise`, `accounts` y `audit`.
- Confirmada la existencia de un test drive interno asociado a leads y de Staff Access adaptativo con aprobación específica.
- Iniciada la clasificación obligatoria: **EXISTE Y FUNCIONA**, **PARCIAL**, **NO EXISTE** o **REQUIERE PROVEEDOR**.
- Publicado `01-informe-reutilizacion.md` con evidencias, brechas y decisiones de arquitectura.
- Decidido reutilizar cuentas, notificaciones, auditoría, RBAC y sucursales; crear dominios independientes `appointments` y `approvals`.
- Implementado el dominio `appointments` con tipos, disponibilidad, capacidad, solicitudes, historial y contactos humanos.
- Añadida máquina de estados explícita, confirmación transaccional y bloqueo lógico PostgreSQL por sucursal/tipo/día.
- Integrados descubrimiento público, continuidad segura tras login/registro, portal «Mis citas», bandeja Staff y configuración por sucursal.
- Añadida verificación telefónica OTP: hash, expiración, intentos, reenvíos limitados, invalidación por cambio y proveedor deshabilitado por defecto.
- Reutilizada y ampliada la activación por correo con estado de entrega, reenvío uniforme anti-enumeración, rotación y límite temporal.
- Integradas notificaciones internas idempotentes para cliente y Staff.

## Pruebas ejecutadas

- `pytest apps/appointments/tests apps/accounts/tests/test_contact_verification_f19.py apps/accounts/tests/test_client_access.py apps/portal/tests`: **87 aprobadas, 2 omitidas**, 0 fallos.
- `manage.py check`: 0 incidencias.
- `makemigrations --check --dry-run`: sin drift antes de la extensión de entrega de correo; las migraciones nuevas se generaron explícitamente.
- Ruff focal y `compileall`: aprobados en la pasada previa; se repiten antes del commit.

## Pendientes inmediatos

1. Ejecutar gates estáticos finales y cerrar el commit estable de agendamiento/contacto.
2. Implementar el motor reutilizable `approvals` con quorum, integridad de contenido, expiración y ejecución idempotente.
3. Inventariar e integrar operaciones críticas seleccionadas, empezando por el cambio global de Staff Access.
4. Ampliar documentación, responsive/E2E y evidencia visual.

## Riesgos conocidos

- El test drive existente parece ser una operación interna del CRM, no un flujo público autenticado con disponibilidad transaccional y estados completos.
- La verificación por correo y teléfono puede depender de proveedores externos; no se declarará entrega real sin evidencia.
- Staff Access es una política especializada y no debe confundirse con un motor reutilizable de doble autorización.
- Las operaciones empresariales críticas necesitan inventario antes de integrarse para no alterar reglas ambiguas.

## Commits F19

Ninguno todavía.

## Próxima acción exacta

Crear el dominio `approvals` y sus pruebas de independencia, quorum, modificación material, caducidad, permisos concurrentes y ejecución atómica.
