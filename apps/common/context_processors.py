from django.conf import settings

from apps.common.modules import is_module_enabled


def optional_modules_context(request):
    user = getattr(request, "user", None)
    can_view_post_sales = bool(
        is_module_enabled("post_sales")
        and user
        and user.is_authenticated
        and (user.has_perm_code("post_sales.view") or user.has_perm_code("post_sales.manage"))
    )
    return {
        "vinova_product_version": settings.VINOVA_PRODUCT_VERSION,
        "optional_modules": {
            "post_sales": can_view_post_sales,
        },
        "portal_modules": {
            "post_sales": bool(
                is_module_enabled("post_sales")
                and user
                and user.is_authenticated
                and user.has_perm_code("portal.access")
            ),
        },
    }


def staff_shell_context(request):
    """Datos del shell interno: sucursal asignada y notificaciones sin leer.

    El conteo respeta los permisos del usuario y solo consulta cuando el módulo
    de notificaciones está habilitado; nunca expone datos de otras sucursales.
    """
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return {"staff_unread_notifications": 0, "staff_branch_label": None}

    branch = getattr(user, "branch", None)
    unread = 0
    if user.has_perm_code("notifications.view"):
        from apps.notifications.models import NotificationRecipient

        unread = NotificationRecipient.objects.filter(
            user=user,
            status=NotificationRecipient.DeliveryStatus.UNREAD,
        ).count()

    return {
        "staff_unread_notifications": unread,
        "staff_branch_label": getattr(branch, "name", None) if branch else None,
    }
