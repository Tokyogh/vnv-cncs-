# Estabilizacion funcional integral

Fecha de cierre tecnico: 2026-12-09  
Rama: `integration/lite-pro`

## Registro compacto de incidencias

### Integridad comercial y garaje

- Causa: la entrega digital podia existir sin comprador autorizado ni contexto comercial, y ventas/canje no compartian un bloqueo sobre la unidad.
- Correccion: el codigo toma la venta confirmada y su comprador; fuera de venta exige destinatario y justificacion. Venta, titularidad y canje serializan la unidad, rechazan duplicados y preservan historial. El catalogo excluye titularidad activa y la vista interna distingue publicacion, estado comercial y propietario.
- Regresion: generacion, expiracion, revocacion, destinatario, doble canje, venta duplicada, concurrencia PostgreSQL y acceso documental por propietario.
- Estado: corregido. El comando de integridad solo reporta inconsistencias historicas; no inventa ni modifica ventas.

### Venta rapida y clientes sin cuenta

- Causa: el formulario dependia de un expediente preexistente y no resolvia identidades de forma consistente.
- Correccion: busqueda por nombre, identificacion o correo, alta manual dentro del flujo, precarga desde vehiculo/codigo y lineas sin vehiculo para articulos o servicios. La resolucion de identidad tiene interfaz opcional y permanece manual cuando no hay proveedor configurado.
- Regresion: reutilizacion del cliente, identificacion unica, totales, stock, confirmacion e idempotencia.
- Estado: corregido; no se agrego proveedor ficticio ni alcance SRI.

### Notificaciones, dashboards y RBAC

- Causa: destinatarios mezclados, seleccion limitada a la pagina visible y metricas financieras demasiado amplias para facturacion.
- Correccion: audiencias separadas, busqueda efectiva, seleccion individual/multiple/global con filtros, conteos y confirmacion masiva. Los selectores de dashboard aplican permisos, usuario y sucursal; ventas, documentos, cobros e ingresos permanecen diferenciados.
- Regresion: destinatarios paginados, deduplicacion, clientes con/sin vehiculos, rol facturador y aislamiento de indicadores.
- Estado: corregido.

### Citas y formularios

- Causa: los tipos activos dependian indebidamente de disponibilidad y el formulario mostraba pasos ficticios y selectores invasivos.
- Correccion: servicios activos independientes del calendario, busqueda unificada para servicio/sucursal/vehiculo, estados vacios explicitos, validacion contextual y redireccion de Staff al panel autorizado.
- Regresion: servicios sin horario, sucursales no publicas, navegacion Staff, teclado y responsive.
- Estado: corregido.

### Cuentas, Brevo y contrasenas

- Causa: SMTP no tenia un perfil Brevo explicito y las ayudas de contrasena no procedian de la politica real.
- Correccion: perfil seleccionable `VINOVA_EMAIL_TRANSPORT=brevo` con host, puerto, TLS, login y remitente requeridos; Mailpit sigue siendo la alternativa local. Los requisitos en vivo proceden de `SecurityPolicy` y validadores Django; backend conserva la decision final, CSRF y rate limiting.
- Regresion: registro, invitacion, recuperacion, cambio de contrasena y endpoint de requisitos.
- Estado: integracion implementada. Envio real pendiente porque no existe `BREVO_SMTP_KEY` en el entorno; no se almaceno ni imprimio una credencial.

#### Cierre Brevo del 10 de diciembre de 2026

- Django y Celery reutilizan un unico adaptador SMTP con `Message-ID` opaco,
  reintentos acotados, deduplicacion y registro sin direcciones ni secretos.
- Activacion, reenvio y recuperacion usan `VINOVA_PUBLIC_BASE_URL`; el perfil
  Brevo rechaza origen ausente, HTTP, loopback o red privada para no enviar
  enlaces `localhost`.
- Las notificaciones transaccionales de facturas, documentos y eventos del
  cliente crean entregas persistentes e idempotentes cuando su preferencia de
  correo esta habilitada. `accepted` y `delivered` permanecen separados.
- El generador portable puede sellar la clave y el origen desde el entorno en
  una entrega privada; Mailpit sigue siendo independiente y predeterminado. La
  clave no entra al repositorio, al ZIP fuente ni a las imagenes.
- Prueba real: la conexion TLS alcanzo Brevo, pero el servidor rechazo la
  autenticacion con codigo SMTP `525`. No se acepto ningun correo y no se afirma
  entrega. Se requiere una clave SMTP activa del propietario para repetir el
  gate externo.

### Portal, rendimiento y portabilidad

- Causa: overflow de la ficha, marca que salia del portal, escritura de sesion en cada GET y etiquetas portable obsoletas.
- Correccion: contenedores e imagenes responsive, marca al hub privado, actividad de sesion con refresco acotado, etiquetas `lite-pro-current`, transporte Mailpit sellado y validacion de revision OCI contra el commit de release. Los Dockerfiles conservan base por digest y actualizan paquetes sin revisiones APK retiradas.
- Regresion: matriz Chromium movil/tablet/escritorio, presupuesto SQL, instalador, restauracion transaccional, preservacion de datos y gates estaticos de release.
- Estado: codigo e instalador corregidos; no se tocaron los volumenes ni el stack portable anterior.

## Evidencia del candidato

- Pytest integral: `3038 passed, 67 skipped` en 176.79 s. Los skips corresponden a E2E ejecutados por runner dedicado y condiciones de plataforma documentadas.
- Pytest focalizado de las incidencias finales: `81 passed`; revalidacion de codificacion/sesion/rendimiento: `13 passed`.
- PostgreSQL real, concurrencia venta/canje: `2 passed`.
- Playwright Chromium aislado: venta `1 passed`; repeticion final portal y F20 responsive `3 passed`.
- Portable: `repository_install_selftest.py` 8/8 e `installer_selftest.py` 13/13.
- Calidad: Ruff sin hallazgos; tres archivos JavaScript con sintaxis valida; Django check sin incidencias; `makemigrations --check --dry-run` sin cambios.
- Release estatico estricto: 9/9 verificaciones; Compose estandar y portable validos.

## Pendientes y limites

- La entrega real Brevo permanece bloqueada por el rechazo SMTP `525`; tambien
  falta definir el origen HTTPS publico definitivo para probar activacion y
  recuperacion desde un dispositivo externo.
- La aceptacion empresarial, beta humana y VINOVA LAB intensivo requieren autorizacion separada.
- Las pruebas locales demuestran el candidato tecnico; no equivalen a certificacion externa ni por si solas declaran produccion lista.
