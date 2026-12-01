"""ES: Este módulo implementa el componente context processors para el dominio de infraestructura compartida.

EN: This module implements the context processors component for the common domain.

Contexto existente / Existing context:
Template context providers for the common domain.
"""

from django.conf import settings
from django.db.models import Q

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
        "vinova_static_asset_version": settings.VINOVA_STATIC_ASSET_VERSION,
        "optional_modules": {
            "post_sales": can_view_post_sales,
            "sri": bool(
                is_module_enabled("sri")
                and user
                and user.is_authenticated
                and user.has_perm_code("sri.manage")
            ),
        },
        "portal_modules": {
            "post_sales": bool(
                is_module_enabled("post_sales")
                and user
                and user.is_authenticated
                and user.has_perm_code("portal.access")
            ),
        },
        "public_modules": {
            "parts_catalog": bool(settings.VINOVA_PUBLIC_PARTS_CATALOG_ENABLED),
        },
    }


def public_account_navigation_context(request):
    """ES: Resuelve el menú público según permisos efectivos y contexto.

    EN: Resolves the public account menu from effective permissions and context.
    """

    from apps.accounts.navigation import public_account_menu_items

    return {
        "public_account_menu_items": public_account_menu_items(
            getattr(request, "user", None)
        )
    }


def staff_shell_context(request):
    """Datos del shell interno: sucursal asignada y notificaciones sin leer.

    El conteo respeta los permisos del usuario y solo consulta cuando el módulo
    de notificaciones está habilitado; nunca expone datos de otras sucursales.
    """
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return {
            "staff_unread_notifications": 0,
            "staff_recent_notifications": (),
            "portal_unread_notifications": 0,
            "portal_recent_notifications": (),
            "staff_branch_label": None,
        }

    branch = getattr(user, "branch", None)
    unread = 0
    staff_recent = ()
    if user.has_perm_code("notifications.view"):
        from apps.notifications.models import NotificationMessage, NotificationRecipient

        staff_inbox = NotificationRecipient.objects.filter(
            user=user,
            notification__is_deleted=False,
            notification__status=NotificationMessage.Status.SENT,
        ).exclude(status=NotificationRecipient.DeliveryStatus.ARCHIVED)
        unread = staff_inbox.filter(status=NotificationRecipient.DeliveryStatus.UNREAD).count()
        staff_recent = tuple(
            staff_inbox.select_related("notification").order_by("-notification__sent_at", "-created_at")[:6]
        )

    portal_unread = getattr(request, "portal_unread_notifications", 0)
    portal_recent = ()
    portal_customer = getattr(request, "portal_customer", None)
    if portal_customer is not None:
        from apps.notifications.models import NotificationMessage, NotificationRecipient

        owned = Q(
            recipient_type=NotificationRecipient.RecipientType.CUSTOMER,
            customer=portal_customer,
        )
        if portal_customer.account_id:
            owned |= Q(
                recipient_type=NotificationRecipient.RecipientType.USER,
                user_id=portal_customer.account_id,
            )
        portal_inbox = NotificationRecipient.objects.filter(
            owned,
            notification__is_deleted=False,
            notification__status=NotificationMessage.Status.SENT,
        ).exclude(status=NotificationRecipient.DeliveryStatus.ARCHIVED)
        portal_recent = tuple(
            portal_inbox.select_related("notification").order_by("-notification__sent_at", "-created_at")[:6]
        )

    if portal_customer is not None and not hasattr(request, "portal_unread_notifications"):
        annotated_count = getattr(portal_customer, "portal_unread_count", None)
        if annotated_count is not None:
            portal_unread = annotated_count
        else:
            portal_unread = portal_inbox.filter(status=NotificationRecipient.DeliveryStatus.UNREAD).count()

    return {
        "staff_unread_notifications": unread,
        "staff_recent_notifications": staff_recent,
        "portal_unread_notifications": portal_unread,
        "portal_recent_notifications": portal_recent,
        "staff_branch_label": getattr(branch, "name", None) if branch else None,
    }
