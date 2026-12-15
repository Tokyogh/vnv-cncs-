# Estabilización final (consolidación técnica)

## 1. Alcance y estado Git
- **Rama / HEAD / Remoto:** `integration/lite-pro` en `48f3cb5f`, alineada con `origin/integration/lite-pro`.
- **Preservados sin modificación:** `AGENTS.md`, `VINOVA_CODEX_PATCH.zip`, `publicar_release_vinova.py` y `portable/` (incluidos todos sus artefactos).
- **Alcance consolidado:** integración de las correcciones previas de estabilización (OpenCode/Codex) con reparación de regresiones, unificación monetaria `es-EC`, coherencia de sucursales en documentos, auditoría multimedia, eliminación de consultas N+1 y limpieza de codificación.

## 2. Archivos modificados
- **Infraestructura común y filtros:** `apps/common/form_widgets.py`, `apps/common/templatetags/money.py`
- **Ventas y contabilidad:** `apps/sales/forms.py`, `apps/sales/models.py`, `apps/sales/services.py`, `static/js/sales.js`
- **Facturación comercial:** `apps/invoices/forms.py`, `apps/invoices/models.py`, `apps/invoices/services.py`, `apps/invoices/pdf.py`
- **Vehículos y visor 3D:** `apps/vehicles/forms.py`, `apps/vehicles/models.py`, `apps/vehicles/services.py`, `static/js/model_viewer.js`, `static/js/vinova.js` *(y retirada de `static/js/vehicle-detail.js` y de la etiqueta añadida en `templates/vehicles/detail.html`)*
- **Documentos privados:** `apps/documents/forms.py`, `apps/documents/services.py`, `apps/documents/views.py`
- **Citas, clientes, leads, portal y reportes:** `apps/appointments/forms.py`, `apps/customers/forms.py`, `apps/customers/selectors.py`, `apps/leads/forms.py`, `apps/leads/selectors.py`, `apps/portal/forms.py`, `apps/reports/forms.py`
- **Estilos:** `static/css/ui/components/header.css`
- **Documentación:** `docs/ESTABILIZACION_FINAL.md`

## 3. Problemas originales y causas raíz
1. **Facturación (`apps/invoices/forms.py`):** `InvoiceLineForm` instanciaba `FlexibleDecimalField` antes de que la clase fuera definida en el módulo, provocando `NameError` al importar el módulo; además la clase estaba duplicada respecto a `apps/sales/forms.py`.
2. **Moneda y contabilidad (`es-EC` vs JS/Django):**
   - `Number(value || 0)` en `static/js/sales.js` devolvía `NaN` o interpretaba erróneamente formatos `1.234,56`.
   - La primera versión de `FlexibleDecimalField` limpiaba caracteres arbitrarios (`"abc"` → `""` → `None` en campos opcionales), adivinaba entradas ambiguas de un solo separador con 3 dígitos (`"1.234"`, `"1,234"`), usaba `<input type="number">` (donde el navegador bloquea comas) y dejaba `None` en campos `ModelForm` no nulos (`vehicle_discount`, `tax_rate`, `discount_amount`), exponiendo `TypeError` en `model.clean()`.
   - Las cuantificaciones monetarias en ventas, facturación y `ec_money` usaban el redondeo por defecto (`ROUND_HALF_EVEN`) en lugar de `ROUND_HALF_UP`, y `recalculate_sale_totals` redondeaba `tax_rate` con `_money()` antes de dividir entre 100.
   - `SaleRecordForm.vehicle_price` era solo `readonly` en HTML, permitiendo manipulación en POST.
5. **IVA por línea en ventas vs facturación (`apps/sales/services.py`):** `recalculate_sale_totals` calculaba el IVA sobre el subtotal global con una sola cuantización (`_money(subtotal * rate / 100)`), mientras que la facturación calcula el IVA por línea individual (`InvoiceLine.calculate_totals()`) y lo suma. Esto producía discrepancias de centavos entre venta y factura cuando existían múltiples líneas o descuentos. Además, el IVA del vehículo no se incluía como concepto independiente en el cálculo del impuesto de venta.
6. **Formato monetario JavaScript (`static/js/sales.js`):** `roundMoney` usaba aritmética de punto flotante (`Math.round((value + Number.EPSILON) * 100) / 100`) con riesgo de pérdida de precisión; `money()` dependía de `Intl.NumberFormat("es-EC", {style: "currency"})` cuyo formato varía entre navegadores y no garantiza coincidencia exacta con el filtro Django `ec_money`.
7. **Formato monetario PDF (`apps/invoices/pdf.py`):** `_money` usaba formato estadounidense (`1,234.56`) en lugar del formato Ecuador obligatorio (`1.234,56`).
8. **Formulario simulador de financiamiento (`apps/vehicles/forms.py`):** `FinancingSimulatorForm` usaba `forms.DecimalField` con `NumberInput` para `down_payment` y `annual_rate`, lo que bloquea la entrada de comas en navegadores y no acepta formato Ecuador (`1.234,56`).
3. **Visor 3D (`static/js/model_viewer.js`, `templates/vehicles/detail.html`, `static/js/vinova.js`):**
   - `model_viewer.js` ejecutaba `new URL('.', MODEL_VIEWER_SRC)` pasando `/static/vendor/model-viewer/...` como URL base relativa, lanzando `TypeError` en `ensureLibrary()`.
   - El parche previo agregó `static/js/vehicle-detail.js` sin `{% load static %}` en `templates/vehicles/detail.html` (`TemplateSyntaxError` 500) y duplicó el listener que ya existía en `static/js/vinova.js` (`bootVehicleDetail`), provocando un doble toggle.
4. **Portal (`apps/portal/forms.py`):** `PortalVehicleRedeemForm.clean_code()` capturaba `ValidationError` sin importarlo de `django.core.exceptions` (`NameError` 500 ante códigos inválidos).
5. **Documentos (`apps/documents/forms.py`, `services.py`, `views.py`):** `PrivateDocumentForm` acotaba querysets de `customer`, `vehicle` y `sale`, pero no validaba coherencia de sucursal entre ellos y `branch`.
6. **Multimedia (`apps/vehicles/services.py`):** `upload_vehicle_media` registraba `"reused_resource": image_plan is None and bool(metadata["file_hash"])`, reportando `True` en todo archivo no-imagen (`video`, `model_3d`, `manual`) aunque se creara un recurso nuevo.
7. **Selectores y N+1 (`apps/vehicles/models.py`, `apps/customers/selectors.py`, `apps/leads/selectors.py`):** `Vehicle.selector_label` accede a `self.branch`, pero los selectores de clientes y leads no incluían `"branch"` en `select_related`.
8. **Citas (`apps/appointments/forms.py`):** `AppointmentBranchAssignmentForm` y `AppointmentSearchForm` inicializaban `branch` con `Customer.objects.none()`.
9. **Topbar notificaciones (`static/css/ui/components/header.css`):** faltaba límite de ancho relativo al viewport y color explícito en `.topbar-notification-panel`; además se había guardado el archivo con BOM UTF-8 y mojibake en comentarios.

## 4. Soluciones implementadas
- **Moneda y contabilidad:**
  - `FlexibleDecimalField` unificado en `apps/common/form_widgets.py` (`TextInput` con `inputmode="decimal"`, `localize=False`): acepta enteros (`1234`), formato Ecuador (`1.234,56`, `1.234.567,89`), decimal simple con coma o punto (`1234,56`, `1234.56`, `12,50`, `12.50`), miles consistentes con espacio (`1 234,56`) y miles US con decimal punto (`1,234.56`).
  - Rechaza explícitamente entradas ambiguas de un solo separador con 3 dígitos (`1.234`, `1,234`) con mensaje claro de formato esperado, así como caracteres no numéricos o agrupaciones malformadas.
  - Cuantización a 2 decimales con `ROUND_HALF_UP` en importes monetarios (`FlexibleDecimalField` con `quantize_to_scale=True`, `_money()`, `SaleLine.calculate_totals()`, `InvoiceLine.calculate_totals()`, `ec_money`); `tax_rate` conserva su precisión independiente (`quantize_to_scale=False`, cálculo con `Decimal(str(sale.tax_rate or 0))`).
  - `SaleRecordForm`, `SaleLineForm` e `InvoiceLineForm` asignan valores por defecto (`Decimal("0.00")` / `Decimal("15.00")`) cuando campos opcionales llegan vacíos, evitando `None` en `model.clean()`.
  - `SaleRecordForm.vehicle_price` deshabilitado (`disabled=True`, `required=False`) y calculado siempre en backend desde `vehicle.price` o la instancia persistida.
  - `static/js/sales.js` (`parseAmount` + `roundMoney`) usa exactamente las mismas reglas de parseo y redondeo por línea/impuesto que Django, sin adivinar formatos ambiguos ni bloquear el envío al backend.
  - `recalculate_sale_totals` calcula el IVA por línea (artículos y vehículo como concepto independiente) con `Decimal` y `ROUND_HALF_UP`, sumando los importes por línea, coincidiendo exactamente con `recalculate_invoice_totals` y `InvoiceLine.calculate_totals()`.
  - `apps/invoices/pdf.py` `_money` formatea en Ecuador (`1.234,56`) con `ROUND_HALF_UP`, consistente con el filtro `ec_money`.
  - `apps/vehicles/forms.py` `FinancingSimulatorForm` usa `FlexibleDecimalField` para `down_payment` (moneda, `quantize_to_scale=True`) y `annual_rate` (porcentaje, `quantize_to_scale=False`), aceptando formato Ecuador y preservando precisión de porcentajes.
- **Visor 3D:** `model_viewer.js` resuelve `MODEL_VIEWER_SRC` contra `window.location.href`; `vinova.js` centraliza la interacción del visor 3D (toggle `.is-active`, limpieza de estado y cierre al elegir miniatura) sin duplicar scripts en `templates/vehicles/detail.html`.
- **Portal:** importado `ValidationError` en `apps/portal/forms.py`.
- **Documentos:** creada `validate_private_document_branch_consistency()` en `apps/documents/services.py`, aplicada en `create_private_document`, `update_private_document`, `PrivateDocumentForm.clean()` y capturada explícitamente en `PrivateDocumentCreateView` y `PrivateDocumentUpdateView`.
- **Multimedia:** bandera booleana `reused_resource` explícita en `upload_vehicle_media` para limpieza segura en error y registro exacto en `audit_log`.
- **Selectores y citas:** `"branch"` añadido a `select_related` en `accessible_customer_vehicles_queryset` y `accessible_lead_vehicles_queryset`; `Branch.objects.none()` y preselección de sucursal única en `apps/appointments/forms.py`.
- **CSS:** `.topbar-notification-panel` con `max-width: calc(100vw - 2rem)` y `color: var(--text)`, sin BOM y con UTF-8 limpio.

## 5. Decisiones técnicas
- **Rechazo estricto de `1.234` y `1,234`:** se decidió no adivinar si un único punto o coma seguido de 3 dígitos representa miles o tres decimales; el usuario debe escribir `1.234,56` (o `1234,56` / `1234.56`). Esto garantiza interpretación idéntica entre JS y Django.
- **Conservación de `1,234.56` y decimal con punto simple (`1234.56`):** aunque el formato principal visible es Ecuador (`es-EC`), se mantienen entradas inequívocas con punto decimal y valores iniciales `localize=False` para compatibilidad con integraciones HTML5/APIs internas y edición de formularios.
- **Centralización sin refactorizaciones invasivas:** `FlexibleDecimalField` se ubicó en `apps/common/form_widgets.py` (módulo ya importado por los formularios) y la lógica del visor 3D se integró en `static/js/vinova.js` sin añadir dependencias ni alterar modelos.
- **Aritmética de centavos enteros en JavaScript:** `roundMoney` y `money` en `static/js/sales.js` usan conversión a centavos enteros (`Math.round(value * 100)`) y formato manual con punto de miles y coma decimal, evitando `Intl.NumberFormat` (variable por navegador) y aritmética de punto flotante.

## 6. Migraciones necesarias
- **Ninguna.** No se modificaron esquemas de modelos ni se crearon migraciones.

## 7. Riesgos y pendientes
- **Validación en tiempo de ejecución pendiente:** ningún cambio ha sido ejecutado contra PostgreSQL/Django/navegador debido a las restricciones de esta etapa.
- **Coherencia con cliente en documentos:** `validate_private_document_branch_consistency` valida coherencia de sucursales entre documento, cliente, vehículo y venta; no restringe asociar clientes sin sucursal asignada (`assigned_branch=None`), respetando el patrón multi-sucursal del resto de módulos.
- **IVA por línea en ventas:** el nuevo cálculo de impuesto por línea en `recalculate_sale_totals` aplica solo a operaciones nuevas o recalculadas; los registros históricos conservan los valores almacenados previamente sin recálculo retroactivo.
- **Paquete portable:** `portable/` no fue reconstruido ni modificado; los artefactos portables en `portable/` siguen correspondiendo al commit `3e96438e` / release `2.0.1`.

## 8. Pruebas NO ejecutadas
Por restricción explícita de la etapa, **no** se ejecutaron:
- `python manage.py check` ni migraciones.
- `pytest` (pruebas unitarias, integración, RBAC, concurrencia o contabilidad).
- Pruebas E2E en navegador (Playwright, Chromium, Firefox), incluyendo prueba visual del visor 3D, cálculo interactivo en ventas y panel de notificaciones.
- Linters (`ruff`), formateadores ni auditorías automáticas.
- Arranque ni verificación en Docker.
