# Release notes — Vinova Pro v0.23.2.5

- Alinea el helper de login E2E con la entrada interna real bajo `/dashboard/`.
- Verifica autenticación mediante contenido principal, navegación interna, salida disponible y ausencia del formulario de login.
- Publica correctamente el vehículo ficticio `Tunland QA` dentro de la base aislada de pruebas.
- Mantiene intactas las reglas del catálogo público: solo vehículos disponibles y publicados.
- Añade pruebas de regresión para las dos correcciones.
- Actualiza versión, assets, Docker, OpenAPI, Sentry, documentación y empaquetado.
- Mantiene PostgreSQL y Redis QA aislados, `/ms-playwright` y temporales fuera de `/app`.
- No añade migraciones ni modifica datos empresariales.
