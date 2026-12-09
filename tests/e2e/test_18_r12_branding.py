"""ES: Verifica el logotipo oficial y la geometría responsive de R12.1.

EN: Verifies the official logo and responsive geometry introduced by R12.1.
"""

from __future__ import annotations

import pytest

from apps.accounts.models import PermissionCode, Role, User, UserRole
from apps.customers.models import Customer
from tests.e2e.helpers.assertions import assert_no_document_overflow
from tests.e2e.helpers.base import VinovaE2EBase


pytestmark = pytest.mark.e2e

VIEWPORTS = (
    (320, 640),
    (390, 844),
    (768, 1024),
    (1024, 768),
    (1366, 768),
    (1440, 900),
    (1920, 1080),
)
OFFICIAL_LOGO = "/static/img/branding/VINOVA.svg"


def _box(page, selector: str) -> dict[str, float]:
    box = page.locator(selector).first.bounding_box()
    assert box is not None, f"No se pudo medir {selector}"
    return box


def _assert_close(actual: float, expected: float, tolerance: float = 0.75) -> None:
    assert abs(actual - expected) <= tolerance, (actual, expected)


def _assert_logo(page, selector: str) -> None:
    image = page.locator(selector).first
    assert image.is_visible()
    assert image.get_attribute("src").endswith(OFFICIAL_LOGO)
    natural_size = image.evaluate("element => [element.naturalWidth, element.naturalHeight]")
    assert natural_size[0] > 0
    assert natural_size[1] > 0
    assert image.evaluate("element => getComputedStyle(element).objectFit") == "contain"
    image_box = image.bounding_box()
    container_box = image.locator("xpath=..").bounding_box()
    assert image_box is not None
    assert container_box is not None
    assert 2.9 <= image_box["width"] / image_box["height"] <= 3.1
    assert image_box["height"] <= container_box["height"] + 0.75
    assert image_box["width"] <= container_box["width"] + 0.75


class TestOfficialBrandR121(VinovaE2EBase):
    def setUp(self):
        super().setUp()
        permission, _ = PermissionCode.objects.get_or_create(
            code="portal.access",
            defaults={"module": "portal", "name": "Acceso al portal"},
        )
        role = Role.objects.create(code="portal-r12", name="Cliente portal R12")
        role.permissions.add(permission)
        self.portal_user = User.objects.create_user(
            username="portal-r12",
            email="portal-r12@example.com",
            password=self.password,
        )
        UserRole.objects.create(user=self.portal_user, role=role)
        Customer.objects.create(
            first_name="Cliente",
            last_name="R12",
            email=self.portal_user.email,
            account=self.portal_user,
            assigned_branch=self.branch,
            status=Customer.Status.ACTIVE,
        )

    def test_r12_official_logo_navigation_and_responsive_geometry(self):
        evidence_root = self.artifact_root / "r12-official-brand"

        for width, height in VIEWPORTS:
            viewport = {"width": width, "height": height}
            self.page.set_viewport_size(viewport)
            self.page.goto(f"{self.live_server_url}/", wait_until="load")
            assert_no_document_overflow(self.page, "/", viewport)
            _assert_logo(self.page, ".public-brand img")
            _assert_close(_box(self.page, ".public-brand")["width"], 209.11)
            _assert_close(_box(self.page, ".public-header")["height"], 64 if width <= 1180 else 85)
            primary_navigation = self.page.locator(".public-nav").inner_text()
            assert "Nosotros" not in primary_navigation
            assert "Servicios" not in primary_navigation
            assert self.page.locator(".public-header-search").count() == 0
            assert self.page.locator(".hero-actions .btn svg").count() == 2
            assert self.page.locator(".public-brand").get_attribute("href") == "/"

            if (width, height) in ((390, 844), (768, 1024), (1440, 900)):
                surface_dir = evidence_root / f"{width}x{height}"
                surface_dir.mkdir(parents=True, exist_ok=True)
                self.page.screenshot(path=str(surface_dir / "public-home.png"), full_page=True)

            if (width, height) == (1440, 900):
                self.page.goto(f"{self.live_server_url}/vehicles/", wait_until="load")
                assert_no_document_overflow(self.page, "/vehicles/", viewport)
                _assert_logo(self.page, ".public-brand img")
                self.page.screenshot(path=str(surface_dir / "catalog.png"), full_page=True)

            self.page.goto(f"{self.live_server_url}/accounts/login/", wait_until="load")
            assert_no_document_overflow(self.page, "/accounts/login/", viewport)
            _assert_logo(self.page, ".login-brand img")
            login_brand = _box(self.page, ".login-brand")
            _assert_close(login_brand["height"], 48)
            assert login_brand["width"] <= 371.96
            assert self.page.locator(".login-brand").get_attribute("href") == "/"

            if (width, height) in ((390, 844), (1440, 900)):
                surface_dir = evidence_root / f"{width}x{height}"
                surface_dir.mkdir(parents=True, exist_ok=True)
                self.page.screenshot(path=str(surface_dir / "login.png"), full_page=True)

        self.login()
        for width, height in VIEWPORTS:
            viewport = {"width": width, "height": height}
            self.page.set_viewport_size(viewport)
            self.page.goto(f"{self.live_server_url}/dashboard/", wait_until="load")
            assert_no_document_overflow(self.page, "/dashboard/", viewport)
            if width > 900:
                _assert_close(_box(self.page, ".sidebar")["width"], 240)
                _assert_close(_box(self.page, ".sidebar-brand-link")["width"], 199)
                _assert_logo(self.page, ".sidebar-brand-link img")
                assert self.page.locator(".sidebar-brand-link").get_attribute("href") == "/"
            else:
                _assert_close(_box(self.page, ".staff-mobile-brand")["width"], 125.72)
                _assert_logo(self.page, ".staff-mobile-brand img")

            if (width, height) in ((390, 844), (1440, 900)):
                surface_dir = evidence_root / f"{width}x{height}"
                surface_dir.mkdir(parents=True, exist_ok=True)
                self.page.screenshot(path=str(surface_dir / "staff.png"), full_page=True)
                if (width, height) == (1440, 900):
                    self.page.goto(f"{self.live_server_url}/dashboard/inventory/", wait_until="load")
                    assert_no_document_overflow(self.page, "/dashboard/inventory/", viewport)
                    _assert_logo(self.page, ".sidebar-brand-link img")
                    self.page.screenshot(path=str(surface_dir / "inventory.png"), full_page=True)

        self.context.clear_cookies()
        self.page.goto(f"{self.live_server_url}/accounts/login/")
        self.page.locator("input[name='username']").fill(self.portal_user.username)
        self.page.locator("input[name='password']").fill(self.password)
        self.page.get_by_role("button", name="Ingresar").click()
        self.page.wait_for_url(f"{self.live_server_url}/mi-cuenta/")
        for width, height in VIEWPORTS:
            viewport = {"width": width, "height": height}
            self.page.set_viewport_size(viewport)
            self.page.goto(f"{self.live_server_url}/mi-cuenta/", wait_until="load")
            assert_no_document_overflow(self.page, "/mi-cuenta/", viewport)
            if width > 980:
                _assert_close(_box(self.page, ".portal-sidebar")["width"], 260)
                _assert_close(_box(self.page, ".portal-sidebar-brand > a")["width"], 133.03)
                _assert_logo(self.page, ".portal-sidebar-brand img")
                assert self.page.locator(".portal-sidebar-brand > a").get_attribute("href") == "/mi-cuenta/"

            if (width, height) in ((390, 844), (1440, 900)):
                surface_dir = evidence_root / f"{width}x{height}"
                surface_dir.mkdir(parents=True, exist_ok=True)
                self.page.screenshot(path=str(surface_dir / "portal.png"), full_page=True)
