# Vinova Pro v0.23.2.6 — Estabilización E2E final y responsive

Esta versión corrige exclusivamente los cuatro hallazgos que quedaron después de ejecutar el perfil `full` de v0.23.2.5:

1. la confirmación de solicitud pública se valida mediante URL de éxito, persistencia del lead y elementos accesibles estables;
2. el botón de inventario utiliza el nombre explícito «Guardar artículo»;
3. el documento E2E usa un PDF ficticio permitido en lugar de un archivo `.txt` rechazado correctamente por seguridad;
4. los filtros internos se apilan y contienen correctamente en pantallas de 390 píxeles.

La prueba responsive ahora incluye la lista de elementos que provocan desbordamiento para facilitar futuros diagnósticos.

No se relajan permisos, validadores de archivos ni reglas del catálogo. No se añaden migraciones, módulos ni cambios empresariales.
