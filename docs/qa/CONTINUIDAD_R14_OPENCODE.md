# Continuidad R14 para OpenCode

## Propósito, alcance y audiencia

Este checkpoint operativo registra la ejecución de la misión R14 en VINOVA PRO para que OpenCode pueda continuar sin repetir R13 ni reconstruir decisiones ya verificadas. Está dirigido al propietario y al siguiente agente técnico. R14 se limita al refinamiento visual y funcional autorizado, datos sintéticos aislados, BI, QA focalizada y preparación de la demostración; no constituye autorización productiva.

## R14.3 — cierre de defectos visuales y funcionales reincidentes

- **Bloque:** hover global, acceso QA, menú público autenticado y visualización BI.
- **Estado:** cierre técnico local completado y verificado sobre la composición habitual con PostgreSQL poblado. No es una certificación integral ni autoriza producción.
- **Fecha:** 2026-12-02, zona `America/Guayaquil`.
- **HEAD base observado al reanudar:** `3fdf01e13f2d42e5fc4017263b2e141fc090a157`, ya sincronizado con `origin/integration/lite-pro` mediante un commit externo al agente.
- **Commit técnico focalizado:** `3ae432ed` (`fix(analytics): cerrar regresiones visuales R14.3`).
- **Hover P0:** la causa era la combinación de especificidad de `a:hover` frente al color normal de `.btn-primary` y una URL de asset fija que permitía CSS obsoleto en caché. La regla final `.btn.btn-primary:hover` fija color y fondo en claro/oscuro, y `buttons.css` se sirve como `?v=2.0.0-r14.3`. Chromium real confirmó opacidad `1`, visibilidad `visible`, filtro `none` y texto estable: claro `rgb(255,255,255)` sobre fondos `rgb(0,107,199)`/`rgb(0,87,168)`; oscuro `rgb(6,18,31)` sobre `rgb(61,149,224)`/`rgb(99,170,234)`.
- **Acceso QA P0:** la causa del 429 reincidente era una única cuota por IP compartida por los ocho perfiles y una respuesta 429 de texto plano. Se mantienen límites reales con cuota por perfil y cuota global antiaabuso, página 429 integrada y recuperación selectiva mediante `reset_qa_profile_rate_limit --client-ip ... --profile ...`; la regresión demuestra que no vacía Redis ni elimina cuotas ajenas. Los ocho perfiles reales devolvieron HTTP 200; siete entraron a `/dashboard/` y Cliente a `/mi-cuenta/`, sin 429.
- **Menú de cuenta P0:** Cliente muestra exactamente `Mi perfil`, `Configuración` y `Cerrar sesión`; Vendedor, Administrador general y Superadmin muestran `Área de trabajo` y `Cerrar sesión`. El cierre conserva POST y CSRF; RBAC y destinos se resuelven en backend.
- **BI P1:** el DOM anterior contenía estructuras gráficas, pero estaban desplazadas bajo bloques extensos y el origen de leads no era una dona aprobada. La cabecera actual presenta filtros primarios compactos, filtros avanzados plegables, seis KPI y cuatro gráficos visibles: ventas mensuales, ventas por sucursal, origen de leads y embudo comercial. Los datos proceden del PostgreSQL existente; no se generaron registros en R14.3.
- **Hallazgo de datos reales:** PostgreSQL contenía nueve orígenes y la paleta visual cubría ocho. La dona conserva los totales agrupando desde el octavo origen en `Otros`: ocho segmentos visibles, 1.500 leads totales y leyenda completa; el detalle tabular sigue mostrando cada origen por separado.
- **Responsive y filtros:** cuatro gráficos, seis KPI, un punto mensual, una sucursal, ocho segmentos de dona y ocho etapas de embudo renderizados con HTTP 200. Cero overflow a 320, 360, 375, 390, 430, 768, 1024 y 1440 px; filtro `previous_quarter` + agrupación trimestral aplicado por query string; cero errores de consola.
- **Pruebas focalizadas:** 62 PASS backend (acceso QA, menú, rate limit, dashboard y BI); 17 PASS en regresión BI antes del cierre conjunto; Playwright Chromium BI 1 PASS; hover 1 PASS en Chromium, Firefox y WebKit; Django Check 0 incidencias; Ruff PASS; auditor bilingüe estricto PASS; `git diff --check` PASS. El auditor sólo informa que `descargar.py` e `iniciar.py`, archivos del propietario fuera del bloque, no tienen encabezado.
- **Evidencia:** `run/r14.3/live/analytics-light-1440.png`, `analytics-dark-1440.png`, `analytics-light-320.png`, `analytics-filtered-1440.png`, `hover-*-before.png`, `hover-*-after.png`, `menu-*.png`; evidencia E2E por motor en `run/r14.3/e2e/{chromium,firefox,webkit}/`.
- **Riesgo crítico ajeno al commit focalizado:** el commit externo `3fdf01e1` incluyó y publicó `.env`, `.env.staging`, `backups/vinova.dump` y `private/qa_credentials.txt`, además de cambios del propietario. No se reescribió historial ni se eliminaron archivos. Borrarlos del árbol actual no revoca la exposición: se requiere autorización separada para rotación, retiro del seguimiento y eventual saneamiento coordinado del historial remoto.
- **Bloqueos reservados:** revisión visual manual del propietario, pruebas humanas por roles, beta, aceptación empresarial/jurídica, VINOVA LAB intensivo, remediación del historial sensible y cualquier despliegue productivo.
- **Próxima acción exacta:** rotar las credenciales expuestas y acordar una remediación de Git con todos los consumidores del remoto antes de considerar cualquier candidato de release; después realizar la revisión manual reservada de las capturas R14.3.

## R14.2 — consolidación en PostgreSQL habitual

- **Bloque actual:** cierre técnico local y publicación del candidato R14.2.
- **Estado:** completado en PostgreSQL `local-qa`; carga aditiva, BI, recorridos visuales, recuperación e idempotencia verificadas. No constituye autorización productiva.
- **HEAD inicial R14.2:** `e28d95ca423e7d2c8d933e4a1a3032377390ff47`.
- **Commits técnicos R14.2 antes de este checkpoint:** `15bbdd90`, `52badd65`, `80e9be41` y `5f18bd58`.
- **Instalación identificada:** composición local `vinova-cns`, Django `config.settings.local`, PostgreSQL 16.16, base `vinova_pro`, host interno `db`, volumen `vinova-cns_postgres_data`, `DEBUG=True`, entorno `local-qa`, SRI desactivado y acceso QA local habilitado.
- **Respaldo previo:** `C:\Users\elias\VINOVA_BACKUPS\R14_2\vinova_pro_pre_r14_2_20261201-043353.dump`, 1.309.355 bytes, SHA-256 `3D7F58503A7CE7EB723ECD388CA6A80D6F729B33DBC498872F58783025F6B56D`.
- **Restauración verificada:** dos restauraciones aisladas satisfactorias; Django Check 0 incidencias, 108 migraciones, 117 tablas y cero FK sin validar. Se compararon hashes de las filas originales en 116 tablas con id numérico y 88 claves originales de `django_session`: cero diferencias. Las bases aisladas se eliminaron; el respaldo externo se conserva.
- **Punto de recuperación:** detener servicios que escriban, crear una base aislada o vacía autorizada y ejecutar `pg_restore --exit-on-error --no-owner --no-privileges`; nunca restaurar automáticamente sobre la base habitual.
- **Inventario inicial:** 122 usuarios, 19 sucursales, 9 clientes, 6 vehículos, 3 leads, 5 operaciones comerciales, 1 pago, 10 ítems, 13 movimientos, 0 citas y 60 interacciones; cero registros con marcador `R14-SYNTHETIC`.
- **Generador:** `seed_demo_bi` conserva DEMO/LAB y admite `local-qa` únicamente con `--allow-local-qa`, PostgreSQL, `DEBUG=True`, host local autorizado, nombre exacto confirmado y SRI apagado.
- **Carga sintética aditiva:** 1.000 clientes, 800 vehículos, 1.500 leads, 700 cotizaciones, 300 reservas, 400 ventas confirmadas, 600 pagos, 300 repuestos, 2.134 movimientos, 500 citas y 1.500 interacciones. Totales finales: 1.009 clientes, 806 vehículos, 1.503 leads, 1.405 operaciones, 601 pagos, 310 ítems, 2.147 movimientos, 500 citas y 1.560 interacciones.
- **Integridad e idempotencia:** segunda ejecución idéntica sin duplicados; 100 unidades disponibles, 300 reservadas y 400 vendidas; cero enlaces inválidos de venta/pago/stock, cero identificadores sintéticos duplicados, cero FK inválidas y cero documentos o artefactos SRI. Fechas de venta entre 2025-06-09 y 2026-12-01.
- **BI verificado:** rango 2025-06-01 a 2026-12-01 con 1.503 leads, 1.560 interacciones y 400 ventas; 19 periodos no vacíos, 5 sucursales visibles con 400 ventas, 15 asesores, 8 filas de embudo, 8 estados operativos y 3 tipos de operación.
- **UX verificada:** inicio sin bloque institucional duplicado, sección completa en `/nosotros/`, hero de citas responsive, branding oscuro sin caja blanca, tema del portal accesible en móvil y catálogo sin marcadores técnicos. Chromium real sobre PostgreSQL cubrió 12 capturas, 320/390/768/1024/1440 px, modal de vehículo, Staff, inventario, reportes, BI y portal, sin overflow ni errores de consola.
- **Pruebas del bloque:** generador 10 PASS; regresión backend ampliada 105 PASS; focales previas 24 PASS; E2E Chromium final 6 PASS en una ejecución; Ruff PASS; Django Check 0 incidencias; auditor bilingüe estricto PASS; `git diff --check` PASS.
- **Limpieza:** retirados el lanzador `scripts/start_r14_demo.ps1` y el DEMO SQLite obsoleto `vinova-r14-demo`; no había proceso ni listener activo. Se eliminaron 269 archivos temporales y se recuperaron 28.201.522 bytes. El respaldo PostgreSQL externo y los volúmenes habituales se preservaron.
- **Bloqueos reservados:** revisión manual del propietario, pruebas humanas por roles, beta real, aceptación empresarial/jurídica, VINOVA LAB intensivo y cualquier despliegue productivo siguen sin autorización.
- **Siguiente acción:** revisión manual reservada del candidato local ya publicado; no regenerar datos ni restaurar el respaldo salvo recuperación expresamente autorizada.

## Estado actual

- **Bloque:** cierre R14.2 sobre instalación habitual.
- **Estado:** PostgreSQL local-qa poblado, BI visual y perfil verificados; DEMO aislado retirado y pendientes P1/P2 no bloqueantes documentados.
- **Inicio:** 2026-12-01, zona `America/Guayaquil`.
- **Repositorio:** `C:\Users\elias\OneDrive\Escritorio\vinova-cns+`.
- **Rama:** `integration/lite-pro`.
- **HEAD inicial:** `3aa89817dc9e5dc0adce1879fe5ff0397964f926`.
- **HEAD técnico previo al checkpoint final:** `5708898a` (`feat(bi): completar visualizacion y reportes R14`).
- **Upstream:** `origin/integration/lite-pro`.
- **Remoto autorizado:** `origin` → `https://github.com/Tokyogh/vnv-cncs-.git`.
- **Logo oficial confirmado:** `static/img/branding/VINOVA.svg` (existente; no modificar).
- **R13:** no repetir. La evidencia reportada permanece histórica y no se atribuye a R14.

## Cambios locales del propietario que deben preservarse

Estado observado antes de R14:

- `.gitignore` modificado.
- `AGENTS.md` modificado.
- `docs/ui/reference-v2.png` eliminado localmente.
- `VINOVA_IMAGENES_TESIS/` sin seguimiento.
- `descargar.py` sin seguimiento.
- `iniciar.py` sin seguimiento.

No incluir estos cambios en commits R14 salvo que el propietario los haya puesto expresamente dentro del alcance y se revise el diff exacto. Nunca usar `git add -A`.

## Componentes y rutas relevantes

- Botones y foco: `static/css/ui/components/buttons.css`, `forms.css`, `header.css`.
- Branding: `static/css/ui/components/brand.css`, `sidebar.css`, `templates/base/public.html`, `templates/base/base.html`, `templates/components/sidebar.html`, `templates/portal/base.html`, `templates/accounts/login.html`.
- Inicio: `templates/dashboard/public_home.html`, `static/css/ui/pages/home.css`.
- Portal cliente: `templates/portal/base.html`, `static/css/ui/pages/portal/base.css`.
- Perfil cliente: `templates/portal/profile.html`, `static/css/ui/pages/portal/profile.css`, `static/js/portal.js`, `apps/portal/views.py`, `apps/accounts/forms.py`, `apps/accounts/views.py`.
- Regresiones: `tests/e2e/test_02_auth.py`, `test_11_portal.py`, `test_18_r12_branding.py`.
- Generador DEMO/BI: `apps/analytics/management/commands/seed_demo_bi.py`, `apps/analytics/management/__init__.py`, `apps/analytics/management/commands/__init__.py`.
- Regresiones DEMO/BI: `apps/analytics/tests/test_seed_demo_bi.py`, `apps/analytics/tests/test_sales_analytics_r7.py`.

## Diagnóstico y decisiones técnicas

1. Los botones compartidos no tenían transición ni foco propio y el estado activo desplazaba el componente. Se centralizaron color, fondo, borde, foco, disabled y active sin traslación ni cambio de dimensiones.
2. Los wrappers de búsqueda aplicaban un anillo mientras el input global podía heredar otro. Las búsquedas globales redundantes se eliminaron de Staff y portal; los endpoints y filtros contextuales permanecen. El input interno restante evita un segundo `box-shadow`.
3. El SVG oficial se conserva byte a byte. El contraste se aporta mediante una superficie clara discreta del contenedor; no se aplican filtros al SVG. La sidebar Staff siempre es oscura, por lo que su shell recibe contraste incluso bajo tema claro.
4. Staff y portal enlazan la marca con `{% url 'dashboard:home' %}`; público y login ya usaban esa ruta. Los dashboards locales conservan enlaces propios en la navegación.
5. El hero oscuro usaba `brightness(.78)` sobre toda la fotografía. Se elevó a `.94` y se añadió un gradiente localizado sólo detrás del texto; los CTA conservaron destinos y recibieron iconos SVG pequeños.
6. La base DEMO fue identificada positivamente en el directorio temporal de OpenCode; usa SQLite independiente, entorno `demo`, SRI OFF y proveedores simulados de prueba.
7. `Mi perfil` reutiliza `PortalCustomerProfileForm`, `AvatarUploadForm` y los endpoints existentes. No se cambiaron modelos, identidad, ownership, formatos, tamaño ni dimensiones permitidas.
8. La vista previa de avatar usa `FileReader` y una URL `data:` compatible con la CSP existente. Una primera implementación con `blob:` fue rechazada por la regresión CSP y se sustituyó sin ampliar `connect-src` ni debilitar seguridad.
9. La sidebar cliente usa una superficie celeste uniforme en claro y un gradiente azul sobrio en oscuro; el avatar superior conserva enlace directo a `portal:profile`.
10. El generador `seed_demo_bi` exige entorno `demo`/`lab`, SRI desactivado, coincidencia exacta del NAME activo y rechaza nombres productivos. Acepta bases SQLite efímeras en memoria exclusivamente para pruebas automatizadas.
11. La idempotencia se apoya en identificadores deterministas y el marcador `R14-SYNTHETIC`. Los conteos finales se recalculan desde la base para que una segunda ejecución no altere la salida.
12. Las operaciones que comprometen vehículos excluyen unidades reservadas o vendidas y registran las unidades comprometidas para evitar doble asignación al ampliar la escala.
13. La regresión `test_sales_aggregates_respect_states_history_and_branch_scope` era dependiente de la fecha: usaba `now - 2 días` aunque el filtro consultaba el mes actual. Se fijaron las fechas de historial al inicio del periodo; la expectativa de conversión no se modificó.

## Fases

| Fase | Estado | Resultado / siguiente verificación |
|---|---|---|
| Reconocimiento | Completado | Repo, rama, HEAD, remoto, cambios locales, logo y evidencia R13 verificados selectivamente. |
| P0 visual global | Completado | Botones/foco, branding, búsqueda redundante, navbar, hero y headers corregidos. Django check, Ruff y 4 recorridos E2E finales PASS; capturas reales inspeccionadas. |
| P1 portal/perfil | Completado | Perfil horizontal/compacto, responsive, vista previa/estado de carga, contacto, verificación y seguridad; sidebar/tema refinados. Backend y navegación preservados. |
| P1 DEMO/BI | Completado | SQLite aislado verificado y reparado; 3 gráficos BI, filtros, reportes, responsive y consola comprobados con datos persistidos. |
| P2 | Pendiente | Vehículos, Swagger, listados, inactividad y evidencias, sólo en estado verificable. |

## Pruebas y comandos

Ejecutados al inicio:

```powershell
git rev-parse --show-toplevel
git branch --show-current
git rev-parse HEAD
git remote -v
git status --short --branch
```

Resultado: repositorio y rama autorizados; HEAD R13 exacto; cambios locales del propietario presentes. Las pruebas focalizadas se registrarán con comando, resultado y alcance después de cada bloque.

Pruebas P0 ejecutadas:

```powershell
$env:VINOVA_QA_PROFILE_LOGIN_ENABLED='False'
$env:DJANGO_SETTINGS_MODULE='config.settings.test'
python manage.py check --settings=config.settings.test
python -m ruff check tests/e2e/test_02_auth.py tests/e2e/test_11_portal.py tests/e2e/test_18_r12_branding.py
$env:VINOVA_E2E_ACTIVE='1'
python -m pytest -q tests/e2e/test_02_auth.py::TestAuthenticationAndNavigation::test_02b_staff_shell_sidebar_topbar tests/e2e/test_11_portal.py::TestClientPortal::test_portal_responsive_keyboard_accessibility_and_module_gate -s
```

Resultados: Django 0 issues; Ruff PASS; E2E Chromium 2 passed en 76,71 s. El 404 de `/mi-cuenta/servicios/` es el gate contractual esperado del módulo deshabilitado. Capturas inspeccionadas en `run/r14/p0-e2e/`; se confirmó la necesidad de reforzar el contenedor claro del logo en la sidebar Staff y se aplicó antes de la siguiente corrida.

Regresión ampliada:

```powershell
python -m pytest -q tests/e2e/test_02_auth.py::TestAuthenticationAndNavigation::test_02c_staff_executive_summary tests/e2e/test_18_r12_branding.py::TestOfficialBrandR121::test_r12_official_logo_navigation_and_responsive_geometry -s
python -m pytest -q tests/e2e/test_02_auth.py::TestAuthenticationAndNavigation::test_02c_staff_executive_summary -s
```

Resultado final: branding/hero responsive 1 PASS y hover/focus del CTA administrativo 1 PASS. La primera ejecución del test de hover falló porque la aserción buscaba el CTA dentro de su propio destino `/dashboard/admin/`; se corrigió la regresión para verificarlo en `/dashboard/`, donde el botón existe contractualmente, sin modificar código productivo para ocultar el fallo. Capturas inspeccionadas en `run/r14/p0-branding/`: logo Staff legible sobre superficie clara, header sin colisiones, navbar sin lupa, CTA con iconos y responsive sin desbordamiento en los anchos cubiertos (320, 390, 768, 1024, 1366, 1440 y 1920 px).

Pruebas de perfil:

```powershell
python -m pytest -q apps/portal/tests/test_portal.py::test_profile_updates_only_allowed_contact_fields apps/portal/tests/test_portal.py::test_dashboard_activity_and_breadcrumbs_are_private_and_accessible apps/accounts/tests/test_avatar.py::test_profile_renders_avatar_image_and_fallback apps/accounts/tests/test_avatar.py::test_invalid_upload_keeps_previous_avatar
python -m pytest -q tests/e2e/test_11_portal.py::TestClientPortal::test_portal_responsive_keyboard_accessibility_and_module_gate -s
```

Resultado: backend 4 PASS en 64,98 s; E2E Chromium final 1 PASS en 64,98 s. La primera corrida E2E detectó y bloqueó la URL `blob:` por CSP; la solución final con `FileReader` pasó sin errores de consola. La CSP vigente ya admite `data:` en `img-src` y no fue modificada. La regresión ampliada añadió rechazo de tipo inválido, mensaje accesible, vista previa válida, modo oscuro y captura `profile-dark.png`. Capturas generadas en `run/r14/profile-final/chromium/`; las comprobaciones automáticas confirmaron ausencia de desbordamiento, etiquetas, errores de consola, errores JavaScript y errores HTTP inesperados a 390×844 y 1440×900. Este modelo no dispone de entrada visual de imagen, por lo que la revisión humana de capturas permanece como tarea reservada al propietario.

Verificaciones de cierre del bloque:

```powershell
$env:VINOVA_QA_PROFILE_LOGIN_ENABLED='False'
$env:DJANGO_SETTINGS_MODULE='config.settings.test'
python manage.py check --settings=config.settings.test
python -m ruff check tests/e2e/test_11_portal.py apps/portal/tests/test_portal.py apps/accounts/tests/test_avatar.py
python scripts/audit_bilingual_documentation.py --strict
git diff --check
```

Resultado: Django check 0 issues; Ruff PASS; auditor bilingüe estricto PASS con 690 módulos Python, 210 símbolos complejos, 240 HTML, 54 CSS, 8 JS y cero secciones internas ausentes; `git diff --check` PASS.

Pruebas del generador DEMO/BI:

```powershell
$env:VINOVA_QA_PROFILE_LOGIN_ENABLED='False'
$env:DJANGO_SETTINGS_MODULE='config.settings.test'
python -m pytest -q apps/analytics/tests/test_seed_demo_bi.py
python -m pytest -q apps/analytics/tests/test_sales_analytics_r7.py::test_sales_aggregates_respect_states_history_and_branch_scope
python -m pytest -q apps/analytics/tests
python -m ruff check apps/analytics/management apps/analytics/tests/test_seed_demo_bi.py apps/analytics/tests/test_sales_analytics_r7.py
python manage.py check --settings=config.settings.test
python scripts/audit_bilingual_documentation.py --strict
git diff --check
```

Resultado: 5 regresiones nuevas PASS en 42,13 s; prueba de conversión aislada PASS en 52,21 s tras corregir la fecha del fixture; suite `apps/analytics/tests` 31 PASS en 37,92 s; Ruff PASS; Django 0 issues; auditor estricto PASS; `git diff --check` PASS con única advertencia informativa de LF→CRLF en el fixture modificado. No se pobló ninguna base real.

## Evidencia histórica del entorno DEMO retirado

- Los commits recuperados y ya publicados eran `91fa0215` (perfil) y `20991431` (generador inicial). Ninguno incluyó archivos del propietario.
- Los cambios que seguían sin commit eran correcciones del generador, sus regresiones, una regresión de reportes y el fallback de filas por estado/acción.
- Base aislada usada históricamente: `C:\Users\elias\AppData\Local\Temp\opencode\vinova-r14-demo\demo.sqlite3`; quedó eliminada al cerrar R14.2 y nunca perteneció al repositorio.
- Conteos verificados: 1.000 clientes, 800 vehículos, 1.500 leads, 700 cotizaciones, 300 reservas, 400 ventas confirmadas, 596 pagos internos, 300 repuestos, 2.120 movimientos, 500 citas y 1.500 interacciones.
- Estados de unidades reparados desde la causa: 100 disponibles, 300 reservadas y 400 vendidas. La diferencia 500/290/10 provenía de ampliar una siembra previa sin enlazar unidades a operaciones sintéticas ya existentes.
- Fechas de ventas distribuidas entre junio de 2025 y diciembre de 2026. La reparación conserva cierres y pagos coherentes con la fecha de creación.
- Chromium autenticado: administrador, reportes, reporte de ventas y analítica HTTP 200; tres gráficos BI poblados, filtro de sucursal y rango temporal operativos; anchos 320, 390, 768, 1024 y 1440 sin overflow; cero errores de consola.
- Las capturas se inspeccionaron en la ruta temporal `vinova-r14-demo\visual`; quedaron retiradas junto al DEMO después de consolidar la evidencia vigente en PostgreSQL.
- Perfil: `FileReader`/`data:` compatible con CSP, avatar, guardado, validaciones, dark mode, enlace y responsive cerrados por el commit `91fa0215`; CSP global no fue ampliada.

## Inicio habitual para revisión R14.2

El arranque R14 aislado por SQLite y puerto 8765 quedó retirado después de consolidar y verificar PostgreSQL. Para revisión local se usa exclusivamente la composición habitual `vinova-cns` y el acceso QA local ya configurado; no ejecutar nuevamente `seed_demo_bi` porque los datos R14.2 son persistentes e idempotentes.

## Pruebas finales recuperadas

- `apps/analytics/tests` + reportes + dashboard focal: 40 PASS en 69,40 s.
- Filtros temporales después de corregir anchos localizados: 5 PASS en 63,11 s.
- Django Check: 0 issues. Ruff: PASS. Auditor bilingüe estricto: PASS (692 módulos Python, 240 HTML, 54 CSS, 8 JS). `git diff --check`: PASS con avisos informativos LF→CRLF.
- Playwright Chromium DEMO final: 4 rutas, 3 gráficos, 5 anchos responsive, filtro de sucursal y cero errores de consola; capturas revisadas visualmente.

## Riesgos y bloqueos

- El DEMO SQLite temporal ya fue retirado; la revisión depende ahora del PostgreSQL habitual y de conservar su respaldo verificado externo.
- Los importes se presentan a dos decimales, pero los cálculos y `Decimal` almacenados no fueron alterados.
- Persisten validaciones reservadas: revisión manual del propietario, beta humana, aceptación empresarial/jurídica y cualquier despliegue productivo.
- No declarar `PRODUCTION READY`; esta evidencia corresponde a un candidato local autenticado.

## Próxima acción exacta

Realizar la revisión reservada sobre la composición habitual. Después, continuar únicamente pendientes reales de P1/P2: gestión multimedia de vehículos, Swagger en blanco, paginación de reportes largos, menús redundantes e inactividad segura. No reabrir P0 ni regenerar la base sin necesidad.

## Instrucciones obligatorias para continuidad

- Continuar desde este checkpoint; no reiniciar R14 ni repetir R13.
- No reconstruir diseños aprobados ni modificar `static/img/branding/VINOVA.svg`.
- No tocar `web_carros/`, `C:\VINOVA-COMERCIAL`, bases productivas, secretos o evidencias privadas.
- No usar Git destructivo, no debilitar seguridad y no inventar resultados.
- Mantener los datos sintéticos identificables en PostgreSQL local-qa y completar pendientes en el orden P0 → P1 → P2.
