# F19 — Estado activo

## Estado inicial

- **Fase:** F19.1 completada; diseño del bloque F19.2–F19.9 en curso.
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

## Pruebas ejecutadas

Todavía ninguna prueba funcional: este checkpoint precede a los cambios de código. Se ejecutaron únicamente comprobaciones Git y búsquedas estáticas focalizadas.

## Pendientes inmediatos

1. Implementar modelos, restricciones, máquina de estados, servicios y selectores de `appointments`.
2. Añadir elegibilidad basada en contacto verificado y proveedor OTP configurable.
3. Integrar portal cliente, bandeja Staff, notificaciones y continuidad pública.
4. Ejecutar regresiones focales y crear el primer commit estable.

## Riesgos conocidos

- El test drive existente parece ser una operación interna del CRM, no un flujo público autenticado con disponibilidad transaccional y estados completos.
- La verificación por correo y teléfono puede depender de proveedores externos; no se declarará entrega real sin evidencia.
- Staff Access es una política especializada y no debe confundirse con un motor reutilizable de doble autorización.
- Las operaciones empresariales críticas necesitan inventario antes de integrarse para no alterar reglas ambiguas.

## Commits F19

Ninguno todavía.

## Próxima acción exacta

Crear el dominio `appointments` con migración, permisos, servicios transaccionales y pruebas de estados, ownership, alcance por sucursal y capacidad concurrente.
