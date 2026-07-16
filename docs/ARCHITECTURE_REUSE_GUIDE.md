# Guía de reutilización arquitectónica

Reutilizar conceptos maduros de Vinova Pro: separación por apps, servicios/selectors, permisos granulares, auditoría, almacenamiento privado, tareas Celery, API documentada, Docker Compose, healthchecks y smoke tests.

No copiar datos, secretos, migraciones ni módulos completos sin revisar su contexto. Las capacidades compartidas deben exponerse mediante contratos versionados y documentación. Postventa debe conservar límites de dominio propios para evitar convertir Vinova Pro en un monolito sin control.
