# F21 — Antivirus y CDR

Fecha de verificación: 2026-11-04.

## ClamAV real

Se añadió una composición QA independiente con el contenedor oficial de
ClamAV fijado por digest:

Referencias primarias: [protocolo clamd](https://docs.clamav.net/manual/Usage/ClamdProtocol.html)
y [contenedor oficial](https://docs.clamav.net/manual/Installing/Docker.html).

```text
clamav/clamav:stable
sha256:6d87c712e3391e13c1ba6e05dfb074d4b1ddb5a6834b23bb9da990d2a4ef042a
```

El único puerto publicado fue `127.0.0.1:3310`. Tras actualizar y verificar su
base, el daemon informó:

```text
ClamAV 1.5.4 / firmas 28173 / 2026-11-03
health: healthy
```

La prueba viva ejercitó el adaptador `INSTREAM` de VINOVA con:

- archivo de texto sintético limpio: `CLEAN`;
- patrón estándar EICAR ensamblado en memoria: `INFECTED`;
- ninguna muestra de malware real.

También se añadió una clasificación explícita para
`INSTREAM size limit exceeded`: error cerrado, no transitorio y sin liberar el
archivo. La suite combinada F20/F21 obtuvo 11 pruebas aprobadas; la repetición
viva focal obtuvo 2 aprobadas. Al finalizar se detuvo y eliminó el contenedor y
la red del stack F21; quedó únicamente el volumen local de firmas para futuras
ejecuciones reproducibles.

## Política conservada

- el análisis sigue OFF por defecto para no reclasificar silenciosamente el
  histórico;
- habilitar inspección sin motor mantiene la cuarentena;
- el cliente ClamAV solo acepta loopback;
- el hash se revalida antes de escanear;
- una detección rechaza; una caída del motor no libera;
- el portal y las descargas consultan el estado final;
- los artefactos internos usan una marca de confianza separada y auditable.

## CDR

**NO IMPLEMENTADO / BLOQUEADO POR PROVEEDOR.** No se encontró ni autorizó un
motor CDR compatible y homologado para los tipos de archivo de VINOVA. El
sistema no presenta antivirus como CDR: si
`VINOVA_FILE_CDR_REQUIRED=true`, un resultado antivirus limpio termina en error
`cdr_provider_unavailable` y el archivo permanece bloqueado.

## Cobertura pendiente

Las validaciones existentes cubren extensión, estructura, tamaño, MIME,
traversal, ZIP bomb y cuarentena. Falta una campaña viva específica del daemon
con archivos corruptos y archivos comprimidos anidados de varios formatos; no
se confunde esa cobertura pendiente con la comprobación real limpia/EICAR ya
ejecutada.
