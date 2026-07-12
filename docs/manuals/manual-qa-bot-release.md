# Manual del QA Bot y recorridos funcionales

## Perfiles

- `quick`: controles rápidos de código y configuración.
- `full`: añade pruebas completas y recorridos funcionales en Chromium.
- `release`: añade PostgreSQL temporal, controles de entrega y recorridos en Firefox/WebKit.

## Ejecución en Windows

```powershell
.\scripts\vinova-qa.ps1 -Profile full
```

El script muestra la causa real cuando Docker falla. No elimina volúmenes empresariales.

## Lectura del resultado

En `/dashboard/quality/` abre la ejecución y revisa:

- estado técnico;
- matriz funcional por módulo;
- navegadores ejecutados;
- fallos y paso exacto;
- descarga `Evidencia E2E`.

La evidencia contiene capturas y trazas. El perfil release también puede conservar videos.

## Qué sigue siendo humano

Revisa finalmente apariencia, claridad de textos, comodidad, coherencia comercial y adaptación a la operación de la empresa.
