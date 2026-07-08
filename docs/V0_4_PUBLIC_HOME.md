# Vinova Pro v0.4 Public Home

## Objetivo

Separar claramente la experiencia pública tipo concesionaria del área interna empresarial.

## Cambios principales

- `/` ahora es la portada pública de la concesionaria.
- `/dashboard/` es el dashboard interno y requiere permiso `dashboard.view`.
- `/vehicles/` es catálogo público sin login y solo muestra vehículos disponibles.
- `/accounts/profile/` muestra el perfil sin sidebar administrativo para usuarios comunes.
- El menú de staff, usuarios, roles, empresas, sucursales, reportes y auditoría queda solo en plantillas internas protegidas por permisos.
- El login redirige al dashboard interno si el usuario tiene permisos operativos; si no, redirige al perfil.

## Decisión de producto

Vinova Pro tendrá dos capas visuales:

1. Capa pública: presentación de concesionaria, catálogo, atención y sucursales.
2. Capa interna: dashboard, usuarios, roles, empresas, sucursales, inventario, ventas, facturación, reportes y auditoría.

Esto mantiene la lógica comercial de Vinova Lite, pero con una interfaz nueva, formal y preparada para empresas reales.
