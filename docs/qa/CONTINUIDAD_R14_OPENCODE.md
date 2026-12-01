# Continuidad R14 para OpenCode

## Propósito, alcance y audiencia

Este checkpoint operativo registra la ejecución de la misión R14 en VINOVA PRO para que OpenCode pueda continuar sin repetir R13 ni reconstruir decisiones ya verificadas. Está dirigido al propietario y al siguiente agente técnico. R14 se limita al refinamiento visual y funcional autorizado, datos sintéticos aislados, BI, QA focalizada y preparación de la demostración; no constituye autorización productiva.

## Estado actual

- **Bloque:** P1 DEMO/BI — generador sintético.
- **Estado:** implementación y pruebas focalizadas completadas; población de una base real pendiente.
- **Inicio:** 2026-12-01, zona `America/Guayaquil`.
- **Repositorio:** `C:\Users\elias\OneDrive\Escritorio\vinova-cns+`.
- **Rama:** `integration/lite-pro`.
- **HEAD inicial:** `3aa89817dc9e5dc0adce1879fe5ff0397964f926`.
- **HEAD actual:** `91fa0215b403b30333a2b6d81dee867ad91a49a2` (`feat(portal): remodelar mi perfil con vista previa segura`, ya publicado).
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
6. Los datos DEMO no se ejecutarán hasta identificar de forma positiva la base y demostrar que es un entorno local aislado, sin SRI ni proveedores externos.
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
| P1 DEMO/BI | En curso | Generador protegido, idempotente y escalable implementado con regresiones; pendiente identificar base DEMO/LAB real, poblarla y validar paneles BI con datos. |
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

## Riesgos y bloqueos

- No existe todavía evidencia de que una base activa sea DEMO/LAB; queda prohibido poblarla hasta verificarla.
- El generador quedó validado contra la base efímera de pruebas, no contra una instalación DEMO real ni con escala `full`.
- La inspección visual humana de capturas no está disponible en este modelo; las comprobaciones son automáticas y la aceptación visual humana sigue reservada.
- Los cambios locales preexistentes requieren staging selectivo; el bloque DEMO/BI aún no está commiteado.
- No declarar `PRODUCTION READY`; validaciones humanas, externas, empresariales y jurídicas permanecen reservadas.

## Próxima acción exacta

Verificar de forma positiva la base DEMO/LAB activa, su NAME exacto, el entorno y SRI OFF. Solo entonces ejecutar `seed_demo_bi` con la escala autorizada, validar los paneles BI con los datos generados y actualizar este checkpoint; no publicar cambios sin revisión selectiva del diff.

Comandos exactos de continuidad:

```powershell
git status --short --branch
git log -5 --oneline
git diff --check
python manage.py check --settings=config.settings.test
python -m ruff check <archivos Python modificados>
python scripts/audit_bilingual_documentation.py --strict
python manage.py seed_demo_bi --scale <tiny|small|medium|full> --seed 20261201 --months 18 --confirm-demo-target <NAME>
$env:VINOVA_QA_PROFILE_LOGIN_ENABLED='False'
$env:DJANGO_SETTINGS_MODULE='config.settings.test'
$env:VINOVA_E2E_ACTIVE='1'
python -m pytest -q tests/e2e/test_11_portal.py::TestClientPortal::test_portal_responsive_keyboard_accessibility_and_module_gate -s
```

## Instrucciones obligatorias para continuidad

- Continuar desde este checkpoint; no reiniciar R14 ni repetir R13.
- No reconstruir diseños aprobados ni modificar `static/img/branding/VINOVA.svg`.
- No tocar `web_carros/`, `C:\VINOVA-COMERCIAL`, bases productivas, secretos o evidencias privadas.
- No usar Git destructivo, no debilitar seguridad y no inventar resultados.
- Mantener los datos DEMO aislados y completar pendientes en el orden P0 → P1 → P2.
