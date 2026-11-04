# F20 — Cuarentena y seguridad de archivos

## Alcance implementado

Las cargas administradas de `PrivateDocument` y `ReusableAsset` conservan sus
validadores de extensión, estructura, tamaño y contenido. Cuando
`VINOVA_FILE_INSPECTION_REQUIRED=true`, además crean una
`FileSecurityInspection` pendiente y quedan bloqueadas hasta obtener estado
`clean`.

El pipeline comprueba:

1. que el SHA-256 no cambió desde la carga;
2. antivirus mediante adaptador permitido;
3. CDR cuando la política lo exige;
4. estado final antes de mostrar el archivo al portal o liberar una descarga.

Las facturas PDF generadas dentro del backend reciben un registro explícito
`internal-generated`; no se aplica esa excepción a archivos cargados por una
persona. Un documento de cliente no dispara el aviso de publicación hasta que
la inspección concluye limpia.

## Proveedores y límites

| Componente | Estado |
|---|---|
| `memory` | simulación determinista solo para pruebas autorizadas |
| ClamAV `INSTREAM` | adaptador implementado; restringido a `localhost`/loopback |
| daemon ClamAV real | no ejecutado en esta fase; requiere infraestructura QA |
| CDR | sin proveedor homologado; si se exige, falla cerrado |

Configuración segura inicial:

- `VINOVA_FILE_INSPECTION_REQUIRED=false` para no reclasificar silenciosamente
  el histórico existente;
- `VINOVA_FILE_ANTIVIRUS_PROVIDER=disabled`;
- `VINOVA_FILE_ALLOW_SIMULATED_SCANNER=false`;
- `VINOVA_FILE_CDR_REQUIRED=false`.

Activar `VINOVA_FILE_INSPECTION_REQUIRED` sin habilitar un antivirus produce un
estado de error y mantiene la cuarentena. El host ClamAV no admite destinos de
red, con lo cual la configuración no funciona como cliente SSRF genérico.

## Evidencia

- 45 pruebas aprobadas y 1 omitida en documentos, portal y facturas;
- cobertura de falta de inspección, archivo limpio, marcador sintético,
  antivirus desactivado, CDR obligatorio ausente, artefacto interno y visibilidad
  del portal;
- `manage.py check`, migraciones y Ruff sin errores.

No se afirma desinfección CDR ni prueba con firmas reales de malware. Las otras
cargas de imágenes, importaciones y certificados siguen usando validación de
contenido y permanecen como superficies a integrar gradualmente si la política
empresarial exige inspección antivirus para ellas.
