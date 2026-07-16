# Manual del bot QA — Vinova Pro v1.0.1

## E2E dirigido

Windows:

```bat
scripts\qa-e2e.cmd documents
scripts\qa-e2e.cmd inventory accessibility
scripts\qa-e2e.cmd all
```

Linux/WSL:

```bash
./scripts/qa-e2e.sh documents
./scripts/qa-e2e.sh all
```

Escenarios permitidos: `public`, `auth`, `vehicles`, `customers`, `inventory`, `sales`, `documents`, `security`, `roles`, `accessibility` y `all`.

Los recorridos dirigidos usan fail-fast; `all` ejecuta los diez escenarios completos. La evidencia queda en `private/qa_reports/e2e-targeted-<fecha>/summary.json`.

## Perfil completo

```bat
scripts\qa-full.cmd
```

Dentro de Pytest general los diez E2E aparecen omitidos intencionalmente; después se ejecutan como bloque Playwright independiente.

## Release

```bat
scripts\qa-release.cmd
```

Release ejecuta Chromium, Firefox y WebKit, además de migraciones, seeds, Nginx, JavaScript y empaquetado limpio. Un resultado válido debe terminar con cero fallos y `release_ready=true`.

## Datos y aislamiento

El QA usa PostgreSQL y Redis temporales. No utiliza la base empresarial y no debe borrar volúmenes productivos. Los archivos de prueba se escriben en el runtime temporal QA.
