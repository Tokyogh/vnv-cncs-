# Vinova Pro v0.4.1 - Hotfix portada pública

## Corrección aplicada

Se corrigió `templates/dashboard/public_home.html`, que tenía un bloque `{% block content %}` sin cierre `{% endblock %}` y causaba:

```text
TemplateSyntaxError at /
Unclosed tag on line 3: 'block'. Looking for one of: endblock.
```

## Alcance

No cambia la base de datos ni requiere migraciones nuevas.

## Rutas a probar

- `/`
- `/vehicles/`
- `/accounts/profile/`
- `/dashboard/`
- `/accounts/users/`
- `/companies/`
- `/branches/`
- `/admin/`

## Comandos sugeridos

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py check
docker compose up
```

Si ya aplicaste v0.4, esta versión solo reemplaza archivos y corrige la plantilla rota.
