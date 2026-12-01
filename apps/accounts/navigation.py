"""ES: Construye la navegación contextual de cuenta desde permisos efectivos.

EN: Builds contextual account navigation from effective permissions.
"""

from __future__ import annotations

from django.urls import reverse


def public_account_menu_items(user) -> tuple[dict[str, str], ...]:
    """ES: Devuelve solo destinos pertinentes al área efectiva del usuario.

    EN: Returns only destinations relevant to the user's effective area.
    """

    if not user or not getattr(user, "is_authenticated", False):
        return ()
    if user.can_access_internal_panel:
        return (
            {
                "label": "Área de trabajo",
                "url": reverse("dashboard:staff_home"),
                "css_class": "public-workspace-link",
            },
        )
    if user.can_access_portal:
        return (
            {
                "label": "Mi perfil",
                "url": reverse("portal:profile"),
                "css_class": "",
            },
            {
                "label": "Configuración",
                "url": reverse("portal:settings"),
                "css_class": "",
            },
        )
    return (
        {
            "label": "Mi perfil",
            "url": reverse("accounts:profile"),
            "css_class": "",
        },
    )
