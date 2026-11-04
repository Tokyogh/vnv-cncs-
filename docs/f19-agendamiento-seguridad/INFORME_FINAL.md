# F19 — Informe final de agendamiento y doble autorización

Fecha de cierre técnico local: 2026-11-03  
Rama: `integration/lite-pro`  
HEAD de implementación ejecutable: `0ebeeafe`

## Resultado

F19 queda implementada y verificada para continuar con beta controlada. Incluye
agendamiento comercial seguro, verificación de contacto, confirmación humana y
un motor reutilizable de doble autorización integrado al cambio global de Staff
Access. No se declara `PRODUCTION READY`: proveedores reales, dispositivos
físicos, capacidad sostenida, staging y ejecución beta humana permanecen como
gates externos.

## Entregables funcionales

- dominio `appointments`: tipos, disponibilidad, capacidad, solicitudes,
  historial, contacto, estados y vistas públicas/cliente/Staff;
- continuidad segura después de registro o login mediante destinos locales;
- activación por correo ampliada y OTP telefónico con hash, caducidad,
  intentos, reenvío limitado, consumo único e invalidación por cambio;
- dominio `approvals`: política, payload íntegro, quorum, decisiones,
  caducidad, separación de personas, revalidación y ejecución idempotente;
- integración del modo global de Staff Access con dos aprobaciones; reducción
  solo para políticas expresamente reducibles y con Owner reforzado;
- navegación, capacidades, permisos sembrados, notificaciones y auditoría;
- escenario E2E F19, once capturas sintéticas, mapa funcional y 19 casos beta.

## Defectos reproducidos y corregidos

| Defecto | Impacto | Corrección y evidencia |
|---|---|---|
| Registro público deshabilitado ofrecía “Crear cuenta” | El usuario terminaba en 404 | La vista consulta la política pública y el template no ofrece la acción; regresión del módulo incluida |
| `FOR UPDATE` con relaciones opcionales | PostgreSQL rechazaba confirmación y decisión crítica antes del lock | Bloqueo limitado a la fila principal mediante `OF self`; 25 pruebas de dominio pasan sobre PostgreSQL |
| Panel de aprobaciones visible vacío a Staff sin roles | Respuesta 200 impropia para una ruta interna | Acceso solo para solicitud propia, revisión autorizada o superusuario; D5 vuelve a pasar |
| Escenario E2E escribía dentro del código read-only | El runner Docker no podía guardar capturas | Artefactos dirigidos a `VINOVA_E2E_ARTIFACT_ROOT`; regeneración documental queda explícita y opt-in |
| Contratos de roles, capacidades y número de escenarios desactualizados | La suite integral detectaba divergencia | Snapshots alineados con permisos sembrados y el escenario 13 |

## Flujos verificados

1. Invitado descubre cita y conserva tipo, sucursal y vehículo en un `next`
   interno al registrarse o iniciar sesión.
2. El cliente verifica correo/teléfono, crea una solicitud pendiente y solo ve
   sus citas.
3. Staff registra contacto y confirma capacidad en su sucursal; solicitar no
   equivale a reservar ni confirmar.
4. Dos confirmaciones concurrentes disputan el último cupo y solo una gana.
5. Un cambio crítico queda pendiente tras la primera decisión y se ejecuta una
   sola vez al completar quorum con otra persona autorizada.
6. Owner visualiza políticas y no reduce una operación no reducible por debajo
   del mínimo.
7. Público, portal, Staff y Owner no presentan overflow a 320, 360, 375, 390,
   430, 768, 1024 y 1440 px en Chromium.

## Evidencia ejecutada

| Verificación | Resultado |
|---|---|
| Suite Python completa con settings de test | 2.743 aprobadas, 46 omitidas, 0 fallos; 122,94 s |
| Citas + aprobaciones en PostgreSQL 16 aislado | 25 aprobadas, 0 fallos; incluye dos carreras reales |
| F19 E2E con PostgreSQL, Redis y Chromium | 2 aprobadas, 0 fallos, 0 omitidas; 76,73 s |
| `manage.py check` | 0 incidencias |
| `makemigrations --check --dry-run` | sin drift |
| Ruff focal y `compileall` | aprobados |
| Gitleaks del bloque ejecutable staged | 0 hallazgos |
| Revisión visual automatizada | once capturas sintéticas; sin errores JS ni overflow detectados |

Las 46 omisiones de la suite local incluyen escenarios E2E y checks ligados a
infraestructura que se ejecutan por perfiles separados. Las dos carreras F19 se
ejecutaron expresamente sobre PostgreSQL y no se contabilizan como éxito en
SQLite.

## Seguridad y privacidad

- RBAC, scope de sucursal y ownership se aplican en backend y servicios;
- la cita ordinaria exige confirmación humana y capacidad transaccional;
- no se persiste OTP en claro ni se incluye en logs o capturas;
- el motor impide autoaprobación, decisión duplicada y ejecución sin quorum;
- permisos y contenido se revalidan inmediatamente antes de ejecutar;
- datos, empresa y contactos de la evidencia son sintéticos;
- no se modificó `web_carros/`, el instalador F18 ni el repositorio comercial.

## Límites y archivos aún por revisar

- entrega SMTP y webhook/SMS reales: configuración y prueba en staging;
- Safari iOS y Chrome Android físicos: revisión responsive pendiente;
- `installer/windows_demo/build.ps1` y
  `installer/windows_demo/runtime/Common.ps1`: la auditoría bilingüe conserva
  faltantes preexistentes, fuera del alcance F19;
- beta humana: los 19 casos permanecen en estado `pendiente`;
- capacidad sostenida, auditoría externa inmutable, TLS y operación de staging:
  gates separados.

Los cambios locales ajenos de `.gitignore`, `AGENTS.md` y la eliminación de
`docs/ui/reference-v2.png` se preservaron sin incluirlos en los commits F19.

## Conclusión

La implementación está preparada para el siguiente paso autorizado: beta
humana F19 y validación de proveedores en staging. No está preparada para una
declaración de producción ni para publicación/merge sin completar esos gates y
sin una instrucción expresa.
