# Hotfix Windows del runner E2E dirigido — Vinova Pro v0.23.2.8

Este hotfix no modifica la versión funcional ni la base de datos.

## Problema

Windows PowerShell 5.1 podía interpretar `test_05,test_10` como dos argumentos al invocar un script con `-File`. El segundo valor terminaba enlazado al parámetro `Browser`, por lo que la validación fallaba antes de iniciar Docker y no se generaba `summary.json`.

## Solución

- `vinova-e2e.cmd` transporta tests y navegador mediante variables de entorno.
- `vinova-e2e.ps1` valida manualmente ambos valores después de iniciar el script.
- Cualquier fallo anterior a Playwright genera un `summary.json` de arranque en `private/qa_reports/e2e-targeted-<fecha>/`.
- No es necesario reconstruir `qa_runner`, porque el cambio está en scripts del host.

## Uso

```bat
scripts\vinova-e2e.cmd test_05,test_10
```

Luego, cuando ambos escenarios pasen:

```bat
scripts\vinova-qa.cmd full
```
