# Vinova Pro v0.9 — Documentos, multimedia y uploads

## Objetivo

Esta versión agrega la base empresarial para gestionar archivos reales dentro de Vinova Pro sin mezclarlos con `/static/`.

El módulo cubre dos necesidades distintas:

1. **Recursos reutilizables**: imágenes, logos, manuales, modelos 3D y recursos públicos o internos que pueden reutilizarse en catálogo, vehículos o material comercial.
2. **Documentos privados**: contratos, facturas, comprobantes, garantías, documentos de cliente, documentos vehiculares y archivos confidenciales que deben descargarse solo por rutas protegidas.

## Rutas internas nuevas

```txt
/dashboard/documents/
/dashboard/documents/upload/
/dashboard/documents/catalog-data/
/dashboard/documents/assets/
/dashboard/documents/assets/upload/
/dashboard/documents/<id>/
/dashboard/documents/<id>/download/
```

## API REST nueva

```txt
/api/document-categories/
/api/documents/
/api/documents/metrics/
/api/reusable-assets/
/api/reusable-assets/metrics/
```

## Uploads de vehículos

La ficha interna de vehículo ahora permite cargar multimedia desde:

```txt
/dashboard/vehicles/<id>/
```

Tipos soportados:

- Imagen principal
- Imagen de galería
- Modelo 3D
- Imagen fallback
- Video
- Manual

Estos archivos quedan asociados a `VehicleResource` y `VehicleMedia`, usando validación de extensión, tamaño máximo, hash SHA-256 y auditoría.

## Seguridad documental

Los documentos privados usan `PrivateMediaStorage`, que guarda archivos en:

```txt
PRIVATE_STORAGE_ROOT=private
```

No se sirven directamente por `/static/` ni por `/media/`. Se descargan mediante una vista protegida:

```txt
/dashboard/documents/<id>/download/
```

La descarga exige permiso:

```txt
documents.download_private
```

Cada descarga registra auditoría con usuario, documento, hash y tamaño.

## Permisos nuevos

```txt
documents.view
documents.manage
documents.download_private
```

Se incorporaron al seed de roles:

- Administrador general: acceso total.
- Administrador de sucursal: gestión documental completa.
- Gerente comercial: ver y descargar documentos.
- Vendedor: ver biblioteca documental.
- Facturación: gestionar y descargar documentos.
- Asesor postventa: ver y descargar documentos.
- Auditor: ver documentos.

## Comando demo nuevo

```bash
python manage.py seed_demo_documents
```

Crea:

- categorías documentales;
- un contrato demo privado;
- un recurso público reutilizable;
- una imagen demo asociada al primer vehículo si todavía no tiene multimedia.

Los datos demo siguen siendo **multimarca**. El sistema no queda amarrado a Foton ni a una compañía específica.

## Validación realizada

```bash
python manage.py check
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.settings.test pytest -q
```

Resultado esperado:

```txt
System check identified no issues
No changes detected
34 passed
```

También se validaron rutas principales y API con usuario superadmin.
