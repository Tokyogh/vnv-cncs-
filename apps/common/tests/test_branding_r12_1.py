"""ES: Protege la identidad visible, navegación y geometría autorizadas por R12.1.

EN: Protects the visible identity, navigation, and geometry authorized by R12.1.
"""

from pathlib import Path
import re


PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _source(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_active_templates_use_only_the_vinova_visible_brand():
    forbidden = re.compile(r"VINOVA\s+(?:PRO|PROFESSIONAL)\b", re.IGNORECASE)
    violations = []

    for path in (PROJECT_ROOT / "templates").rglob("*.html"):
        if forbidden.search(path.read_text(encoding="utf-8")):
            violations.append(str(path.relative_to(PROJECT_ROOT)))

    assert violations == []


def test_shared_brand_components_use_the_official_svg_once_without_copy():
    expected_asset = "img/branding/VINOVA.svg"
    assert expected_asset in _source("apps/common/templatetags/ui_assets.py")

    for relative_path in (
        "templates/base/public.html",
        "templates/base/base.html",
        "templates/components/sidebar.html",
        "templates/portal/base.html",
        "templates/accounts/login.html",
    ):
        source = _source(relative_path)
        assert 'ui_final_asset "brand-logo" as brand_logo' in source
        assert 'src="{{ brand_logo }}"' in source
        assert "{% else %}V{% endif %}" not in source


def test_public_primary_navigation_excludes_about_and_services_but_keeps_routes():
    source = _source("templates/base/public.html")
    primary_nav = source.split('<nav class="public-nav"', 1)[1].split("</nav>", 1)[0]
    footer = source.split('<footer class="public-footer">', 1)[1]
    routes = _source("apps/dashboard/urls.py")

    assert ">Nosotros<" not in primary_nav
    assert ">Servicios<" not in primary_nav
    assert "dashboard:about" in footer
    assert 'path("servicios/"' in routes
    assert 'path("nosotros/"' in routes


def test_measured_brand_geometry_and_navigation_shells_remain_fixed():
    header = _source("static/css/ui/components/header.css")
    sidebar = _source("static/css/ui/components/sidebar.css")
    drawer = _source("static/css/ui/components/drawer.css")
    portal = _source("static/css/ui/pages/portal/base.css")
    login = _source("static/css/ui/pages/login.css")

    assert "width: 209.11px;" in header
    assert "flex: 0 0 199px;" in sidebar
    assert "width: 125.72px;" in drawer
    assert "width: 133.03px;" in portal
    assert "width: min(371.95px, 100%);" in login
    assert "flex: 0 0 260px;" in portal


def test_active_staff_shell_has_no_release_badge_or_stability_label():
    active_shell = "\n".join(
        _source(path)
        for path in (
            "templates/base/base.html",
            "templates/components/sidebar.html",
            "templates/dashboard/adaptive.html",
        )
    )

    assert "v2.0.0 Stable" not in active_shell
    assert "preparación de release" not in active_shell.casefold()


def test_drawer_focus_prioritizes_close_control_before_linked_brand():
    source = _source("static/js/vinova.js")

    assert "drawer.querySelector('[data-drawer-close]')" in source
    assert "|| drawer.querySelector('a[href], button:not([disabled])')" in source
