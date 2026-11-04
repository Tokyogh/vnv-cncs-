# F20 — Estado activo

## Estado inicial

- **Fase:** F20.0 consolidación y F20.1 publicación segura en curso.
- **Rama:** `integration/lite-pro`.
- **HEAD inicial:** `7e8c779f491f4dd917d371a1dda66a0091b57dea`.
- **Upstream inicial:** siete commits por detrás del HEAD local y cero commits exclusivos remotos.
- **Cambios locales preexistentes:** `.gitignore`, `AGENTS.md` y eliminación de `docs/ui/reference-v2.png`.
- **Exclusiones:** `web_carros/`, comercial, instalador F18, main, merge y despliegue.

## Avances

- Leído el encargo F20 completo y verificados rama, remotos, upstream y estado.
- Auditado el rango pendiente: siete commits, sin cambios nuevos en
  `web_carros/` ni `nd.txt`, sin secretos detectados por Gitleaks y sin blobs
  ejecutables gigantes.
- Detectado que `nd.txt` ya estaba rastreado tanto en el HEAD local como en el
  remoto histórico. Se retiró solo del índice actual, conservando el archivo
  local ignorado y sin reescribir historial.
- Creado respaldo local ignorado del `AGENTS.md` previo a F20.
- Consolidada la versión compacta del propietario con SRI opcional, formato VNV
  real, línea base F16–F19 y rotación de credenciales históricas.

## Bloqueos y límites

- Las credenciales anotadas históricamente deben rotarse; un commit de borrado
  no elimina blobs de commits anteriores.
- El push F19 permanece condicionado a commitear el retiro de `nd.txt`, repetir
  Gitleaks y comprobar fast-forward.
- La referencia visual móvil no está disponible como imagen independiente en
  el contexto actual; la comparación exacta queda pendiente si no aparece un
  recurso accesible durante el inventario.

## Próxima acción

Revisar y commitear la consolidación F20.0 junto con el saneamiento del árbol,
repetir el gate de secretos y publicar por fast-forward en
`origin/integration/lite-pro` si continúa seguro.
