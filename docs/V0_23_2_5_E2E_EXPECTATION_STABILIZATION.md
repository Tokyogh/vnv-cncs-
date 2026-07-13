# Vinova Pro v0.23.2.5 — Estabilización de expectativas E2E

## Objetivo

Esta versión corrige únicamente la capa de pruebas funcionales E2E pendiente en v0.23.2.4. No modifica el comportamiento empresarial del login ni relaja las reglas del catálogo público.

## Corrección del login E2E

El helper anterior exigía la ruta histórica `/accounts/profile/` después de iniciar sesión. El comportamiento real para usuarios internos autorizados es entrar por `/dashboard/`.

El helper ahora valida un contrato funcional estable:

- la ruta pertenece al área `/dashboard/`;
- el contenido principal interno está visible;
- la navegación interna está visible;
- la acción de cierre de sesión está disponible;
- el formulario de acceso ya no está presente.

La aplicación no fue modificada para satisfacer una expectativa antigua.

## Corrección del catálogo público E2E

El selector público exige que un vehículo:

- no esté eliminado;
- esté en estado `Disponible`;
- tenga `published_at` informado.

El vehículo ficticio `Tunland QA` ya cumplía estado, precio y slug público, pero no estaba marcado como publicado. La preparación E2E ahora asigna `published_at=timezone.now()` y conserva las reglas reales del catálogo.

## Regresiones cubiertas

Se añadieron pruebas que verifican:

- que el helper no vuelva a depender de `/accounts/profile/`;
- que valide elementos reales de una sesión interna autenticada;
- que el vehículo ficticio del catálogo cumpla la regla real de publicación;
- que Django y OpenAPI declaren la versión 0.23.2.5.

## Alcance

- Sin migraciones.
- Sin cambios en modelos.
- Sin cambios en datos empresariales.
- Sin nuevos módulos.
- Sin Postventa.
- Sin avance a v1.0.
