# Cómo actualizar la biblioteca responsive

## 1. Regenerar inventario

Desde la raíz del repositorio:

```powershell
python scripts/f21_interface_inventory.py
```

Revise el diff. Una ruta dinámica permanece `BLOCKED` hasta que una fixture
sintética proporcione sus parámetros; no reemplace el estado manualmente.

## 2. Ejecutar la navegación F21

Con el stack QA aislado disponible:

```powershell
scripts\qa-e2e.cmd f21
```

El runner crea un directorio fechado en `private/qa_reports/`. El subdirectorio
`chromium/responsive-f21/` contiene las capturas y `execution.json`. No use una
base real, no habilite proveedores externos y no copie credenciales a la
evidencia.

Incorpore luego los resultados a la matriz, indicando el `execution.json`
concreto:

```powershell
python scripts/f21_merge_responsive_results.py `
  private/qa_reports/<ejecucion>/chromium/responsive-f21/execution.json
```

Revise el diff: el merge no convierte rutas sin fixture en `PASS` ni publica
la ruta privada de la evidencia.

## 3. Interpretar los estados

- `PASS`: la URL exacta respondió 200 y superó las aserciones automáticas.
- `FAIL`: hubo respuesta inesperada o una aserción verificable falló.
- `NOT_APPLICABLE`: no existe pantalla independiente o la navegación redirigió.
- `NOT_EXECUTED`: pantalla estable todavía no recorrida.
- `BLOCKED`: falta un identificador sintético, módulo o precondición controlada.

Después de cada ejecución, conserve el resumen, hash SHA-256 del paquete de
evidencia y defectos reproducibles. Una captura visual nunca demuestra por sí
sola autorización, persistencia, accesibilidad completa ni corrección del flujo.

Para empaquetar la colección completa, comprima únicamente el subdirectorio
`responsive-f21`, guarde el ZIP bajo `private/qa_reports/` y calcule su hash con
`Get-FileHash -Algorithm SHA256`. No añada el ZIP a Git.
