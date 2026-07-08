# Vinova Pro v0.4.2 - Hotfix de estilos públicos

## Objetivo
Corregir la versión `v0.4.1`, donde la portada pública cargaba HTML pero no tenía estilos suficientes para las clases nuevas de la interfaz pública.

## Cambios aplicados
- Se agregaron estilos completos para la portada pública tipo concesionaria:
  - `public-header`
  - `public-brand`
  - `public-nav`
  - `public-hero`
  - `public-hero-card`
  - `public-section`
  - `public-grid`
  - `process-grid`
  - `branch-public-grid`
  - `catalog-hero`
  - `public-toolbar`
  - `public-footer`
- Se añadió cache busting en `base/public.html` y `base/base.html` con `?v=0.4.2` para evitar que el navegador use CSS viejo.
- Se mantiene la separación entre:
  - `/` portada pública.
  - `/vehicles/` catálogo público.
  - `/dashboard/` panel interno protegido.
  - `/accounts/profile/` perfil del usuario.

## Nota local
Si la página siguiera saliendo sin estilos, revisar que el `.env` local tenga:

```env
DEBUG=True
```

y reiniciar Docker. En desarrollo, Django sirve `/static/` correctamente con `DEBUG=True`.
