# F20 — Informe final de consolidación

Fecha de cierre local: 2026-11-04. Rama: `integration/lite-pro`.

## Veredicto

F20 queda cerrado como candidato para **beta controlada**, con el perfil QA
`full` aprobado sobre PostgreSQL aislado y Chromium. No es una declaración
`PRODUCTION READY`: proveedores externos, SRI oficial, CDR/ClamAV reales,
staging, revisión jurídica, beta humana y los gates de release continúan
pendientes.

## Entregables funcionales

- comunicaciones externas separadas de la bandeja interna, idempotentes, con
  preferencias revalidadas, reintentos y callbacks HMAC anti-replay;
- eventos de citas conectados a correo QA sin confundir aceptación con entrega
  ni correo con contacto humano;
- cuarentena opt-in, huella, liberación cerrada y adaptador ClamAV solo
  loopback; CDR exigido sin proveedor falla cerrado;
- onboarding calculado por sucursal y simulador financiero no persistente en
  `Decimal`, conectado al CRM existente;
- antigüedad/rotación vehicular y margen potencial de repuestos calculados
  exclusivamente desde datos registrados;
- base SRI opcional y OFF por defecto: configuración por empresa, secuencia
  transaccional, clave de 49 dígitos y XML local sin firma ni validación;
- matriz responsive de 16 rutas × 8 anchos, corrección del overflow de
  notificaciones a 320 px y mapa funcional con captura real;
- documentación canónica, guía SRI, guía beta y checkpoint actualizados.

WhatsApp real, firma XAdES, XSD oficial, transporte/autorización SRI, RIDE y
precios de mercado externos **no se implementaron ni se simularon como éxito**.

## Defectos reproducidos durante el gate

El primer perfil `full` produjo 12 fallos Python y 2 E2E. Se redujeron a estas
causas y se corrigieron antes de repetir el gate:

1. PostgreSQL rechazaba `FOR UPDATE` sobre relaciones anulables de entregas y
   cuarentena. El lock ahora cubre solo la fila propietaria y las relaciones se
   leen dentro de la misma transacción.
2. La analítica consultaba la marca del modelo una vez por vehículo al construir
   la etiqueta. Se usan las relaciones precargadas y la página volvió al
   presupuesto de 45 consultas o menos.
3. Dos regresiones del QA aún esperaban 13 escenarios y la expresión anterior
   de overflow. Se actualizaron a los 14 escenarios reales y a la exclusión
   explícita del drawer fuera de pantalla.
4. La matriz de roles esperaba 200 en SRI por tener permiso, aunque el módulo
   estaba OFF. Ahora prueba 404 para todos los roles cuando el flag está
   desactivado; RBAC no atraviesa el gate modular.

Prueba focal posterior: 37 pruebas PostgreSQL aprobadas. Repetición E2E de
roles y F19: 4 aprobadas en 214,87 s.

## Gate integral final

Comando:

```powershell
scripts\vinova-qa.cmd full
```

Resultado del reporte local
`private/qa_reports/qa-7368a7565d1f4ed3a040fef5a892e11b.json`:

| Paso | Resultado |
|---|---:|
| Perfil completo | 9 aprobados, 0 advertencias, 0 fallos |
| Pytest PostgreSQL | 2.791 aprobadas, 38 omitidas, 2 advertencias esperadas |
| E2E Chromium | 37 aprobadas, 0 fallos, 0 omitidas |
| Duración total | 1.181,658 s |
| Base | PostgreSQL aislado, no retenido |

Las dos advertencias proceden del test negativo que usa deliberadamente el
host inválido `database.example.invalid` para comprobar rechazo de una
configuración de staging. No representan una conexión productiva fallida.

El perfil también aprobó Ruff, `manage.py check`, drift de migraciones,
readiness estático, smoke, OpenAPI y `pip check`. Los contenedores temporales se
eliminaron al terminar.

## Seguridad y publicación

- cada bloque staged fue escaneado con Gitleaks sin hallazgos;
- `web_carros/` no fue modificado;
- `nd.txt` no se reincorporó; los secretos que estuvieron en su historial deben
  rotarse aunque el archivo ya no esté en el árbol actual;
- `.gitignore` y la eliminación local de `docs/ui/reference-v2.png` se
  preservaron fuera de los commits F20;
- no se tocó la copia comercial, `main`, el instalador F18 ni despliegue.

## Pendientes externos

- SMTP/WhatsApp y callbacks reales con proveedor aprobado;
- daemon ClamAV, CDR homologado y almacenamiento candidato;
- paquete XSD oficial, firma XAdES, ambiente de pruebas SRI, autorización y
  RIDE;
- perfil `release` cross-browser, staging, DNS/TLS, restore y capacidad;
- revisión tributaria/jurídica, aprobación visual y beta humana.

Estos pendientes impiden declarar producción, pero no bloquean el siguiente
paso controlado de integración o beta sobre la rama autorizada.
