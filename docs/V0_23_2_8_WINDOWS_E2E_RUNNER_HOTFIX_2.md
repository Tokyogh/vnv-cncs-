# Hotfix 2 del runner E2E dirigido en Windows

Corrige la interpretación de `test_05,test_10` por `cmd.exe`.

En determinados entornos, CMD divide el texto por la coma y expone:

- `%1 = test_05`
- `%2 = test_10`

El wrapper ahora recorre todos los argumentos, reconoce `chromium`, `firefox` y `webkit` por nombre, y vuelve a unir los IDs de prueba. El script PowerShell incluye además una recuperación defensiva para wrappers anteriores.

No requiere reconstruir Docker porque ambos archivos se ejecutan en el host Windows.
