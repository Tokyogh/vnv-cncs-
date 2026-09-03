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
        }
    }
