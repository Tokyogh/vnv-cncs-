# Checkpoint — VINOVA Portable

Propósito: mantener un punto de reanudación verificable para la estabilización y distribución offline de la versión de sustentación. Alcance: infraestructura, instalador, respaldos, prueba aislada y publicación de `integration/lite-pro`. Audiencia: propietario y responsables técnicos de VINOVA.

## Estado

- Versión estable original: `98c1c026337b90f14a33d4369b9f5c1edeaccc3e` (R14.3), idéntica a `origin/integration/lite-pro` al iniciar la misión.
- UX/UI preservada: rama local `design/ux-ui-evolution`, checkpoint `47a70947604c182fcfa39e7c9d47d453792a8445`, árbol limpio antes de suspenderla.
- Bloque actual: estabilización de imágenes e implementación del instalador portable.
- Corrección de infraestructura: `bf855b283682995f67bbd2168605d53d718f60df`.

## Avances verificados

- Reproducido el fallo real de Alpine: los índices ofrecen `libcrypto3/libssl3 3.5.10-r0` y rechazan las revisiones `3.5.9` fijadas.
- PostgreSQL, Redis y Nginx construyen secuencialmente y sin caché tras retirar exclusivamente los pines de revisión APK mutables; las imágenes base continúan fijadas por digest.
- Compose portable separado, sin `build`, con `pull_policy: never`, ocho servicios y volúmenes aislados.
- Instalador Python estándar con menú, CLI, integridad, importación de imágenes, restauración única, healthchecks, diagnóstico, reparación y reanudación.
- Lanzador BAT y guía de laboratorio implementados.
- Autopruebas del instalador: 5 aprobadas.

## Persistencia y almacenamiento

- PostgreSQL activo: aproximadamente 170 MiB en volumen; se exportará mediante `pg_dump` custom y `pg_dumpall --globals-only`.
- Redis activo: aproximadamente 60 MiB; se conservará AOF/RDB antes de iniciar el stack aislado.
- `private/qa_reports`: aproximadamente 12,5 GiB de evidencia histórica comprimida. Se conservará en el paquete como evidencia separada mediante enlaces físicos locales para no duplicar almacenamiento; no se cargará automáticamente al volumen operativo.
- Documentos privados operativos y multimedia: se restaurarán en volúmenes nuevos.

## Riesgos y límites actuales

- Quedan aproximadamente 16 GiB libres en `C:`; cada artefacto grande debe estimarse antes de generarlo.
- La certificación será local y aislada sobre el motor Docker existente, no una certificación en otra computadora.
- Docker Desktop y WSL2 funcionan en este equipo; las políticas administrativas del colegio solo pueden diagnosticarse, no simularse de forma destructiva.

## Próxima acción exacta

Construir la imagen productiva de aplicación sin caché, exportar respaldos e imágenes, generar el paquete definitivo, ejecutar instalación aislada con otro proyecto/puertos/volúmenes, comparar datos y completar pruebas funcionales y de seguridad proporcionales.
