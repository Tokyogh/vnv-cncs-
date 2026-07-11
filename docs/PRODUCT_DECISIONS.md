# Decisiones de producto

Vinova Pro debe ser formal y corporativo, pero las fichas de vehículos pueden ser más llamativas: galería tipo slide, modal amplio, 3D opcional, fallback con imagen y partes visuales como motor, transmisión, suspensión, interior, seguridad y tecnología.

## v0.14 — Decisiones Enterprise Control Center

- Vinova Pro no será multi-tenant. Cada empresa tendrá su propia instalación, dominio, base de datos, archivos privados, configuración y credenciales.
- El modelo `Company` representa la empresa dueña de la instalación, no un tenant SaaS.
- La configuración importante debe poder editarse desde un panel visual cuando sea una tarea normal de operación empresarial.
- SRI se prepara arquitectónicamente, pero no se declara integración oficial completa sin datos reales, certificado, pruebas y validación tributaria.
- La clave real del certificado no debe guardarse en texto plano. La versión base usa una referencia a secreto seguro.
- Las aprobaciones son configurables para evitar frenar ventas normales. Acciones críticas pueden requerir aprobación según política.
- El asistente/chatbot futuro deberá respetar permisos y no mostrar acciones internas a clientes o usuarios no autorizados.
