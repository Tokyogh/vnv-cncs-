# Vinova Pro - Correccion Nginx R4

Corrige el error de arranque:

```text
invalid rate "rate=${NGINX_LOGIN_RATE}"
```

## Causa

Las plantillas Nginx usaban `NGINX_LOGIN_RATE` y `NGINX_LOGIN_BURST`, pero el `envsubst` del entrypoint no incluia esas variables. Por eso Nginx recibia el texto literal y reiniciaba continuamente.

## Cambios

- Sustituye explicitamente `NGINX_LOGIN_RATE` y `NGINX_LOGIN_BURST`.
- Valida el formato de rate y burst antes de generar la configuracion.
- Detiene el arranque con un mensaje claro si queda una variable `NGINX_*` sin resolver.
- Desactiva por defecto el socket de control de Gunicorn, que no se utiliza y producia un aviso al intentar escribir en `/home/vinova/.gunicorn` con filesystem de solo lectura.
- Cambia la revision del bot a `20260717-r4` para forzar una reconstruccion automatica de las imagenes.

## Instalacion

```powershell
.\INSTALAR-NGINX-R4.bat "C:\Users\elias\OneDrive\Escritorio\vinova-cns+"
```

Luego, desde la raiz del proyecto:

```powershell
.\PROBAR-STAGING.bat -SkipBuild
```

El bot ignorara `-SkipBuild` una sola vez al detectar la revision nueva y reconstruira las imagenes de aplicacion y Nginx.

## Reversion

```powershell
.\REVERTIR-NGINX-R4.bat "C:\Users\elias\OneDrive\Escritorio\vinova-cns+"
```

## Pruebas locales

- Renderizado `envsubst`: aprobado, `rate=120r/m` y `burst=60`.
- Variables Nginx pendientes: ninguna.
- Sintaxis shell: aprobada.
- Gunicorn `--check-config`: aprobado.
- Ruff: aprobado.
- Django check: aprobado.
- Pytest: **267 aprobadas, 10 omitidas, 0 fallidas**.
