# Mapa funcional F20 — consolidación

Fecha de evidencia: 2026-11-04.

## Evidencia visual

![Onboarding por sucursal](capturas/f20-01-onboarding-sucursal.png)

La captura procede del recorrido Chromium real, con base PostgreSQL temporal y
datos sintéticos. Ruta: `/dashboard/company/onboarding/`. No contiene datos
personales ni credenciales.

| Elemento | Origen y transformación | Autorización | Actualización |
|---|---|---|---|
| Selector de sucursal | `Branch`; restringido a las sedes accesibles | `branches.manage` y scope | administración de sucursales |
| Progreso operativo | ocho condiciones calculadas por `apps.dashboard.services` | mismo alcance de lectura | cada módulo responsable |
| Requisitos pendientes | estado derivado, no un campo editable | el botón no sustituye el permiso destino | vehículo, inventario, ventas, facturación, etc. |
| SRI | requisito opcional y separado del porcentaje | flag global, activación de empresa y `sri.manage` | centro empresarial |

## Flujos F20 trazados

```text
evento de negocio
  → aviso interno
  → preferencia y destino revalidados
  → entrega externa idempotente
  → proveedor deshabilitado/QA
  → callback HMAC para estado final
```

```text
archivo privado
  → cuarentena opt-in
  → huella + validadores
  → ClamAV loopback opcional
  → CDR requerido y ausente: fallo cerrado
  → descarga solo si queda liberado
```

```text
factura interna
  → configuración SRI global + empresa
  → reserva transaccional de secuencial
  → clave de acceso
  → XML sin firma ni validar
  → firma/transporte/autorización: no implementados
```

Los selectores de inteligencia de inventario reutilizan `BranchStock`,
`InventoryItem` y `StockMovement`. La antigüedad usa la fecha registrada; la
rotación usa salidas confirmadas. No existe un coste vehicular apto para inferir
margen y no se crea uno. El simulador financiero usa `Decimal`, precio vigente
y amortización francesa, sin persistir aprobación ni condiciones comerciales.

## Matriz responsive

`tests/e2e/test_14_f20_responsive.py` recorrió 16 rutas en 320, 360, 375, 390,
430, 768, 1024 y 1440 px: 128 combinaciones y 72 capturas. Verificó HTTP 200,
overflow, etiquetas, targets táctiles, foco y errores JavaScript. El defecto de
overflow hallado en notificaciones a 320 px quedó corregido.

La evidencia completa permanece en `private/qa_reports/` porque son artefactos
voluminosos de QA. Esta captura seleccionada se conserva como mapa actualizable;
el resultado técnico está en [responsive F20](../f20/08-responsive-integral.md).

## Límites

- La aceptación estética humana sigue pendiente.
- El correo fue verificado con el backend de QA; no con SMTP real.
- ClamAV daemon y CDR externos no fueron ejecutados.
- SRI no firma ni transmite comprobantes.
