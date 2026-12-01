"""ES: Evidencia Chromium F19 para citas, contacto, Staff y aprobaciones criticas.

EN: F19 Chromium evidence for appointments, contact, Staff, and critical approvals.
"""

from __future__ import annotations

import os
from datetime import time, timedelta
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from django.conf import settings
from django.core import mail
from django.test import override_settings
from django.utils import timezone

from apps.accounts.contact_verification import mark_email_verified
from apps.accounts.models import PermissionCode, Role, User, UserRole
from apps.accounts.phone_verification import QA_OUTBOX
from apps.appointments.models import AppointmentAvailability, AppointmentRequest, AppointmentType
from apps.customers.models import Customer
from apps.enterprise.selectors import get_public_settings
from apps.notifications.models import CustomerNotificationPreference, NotificationDelivery
from apps.security_center.models import SecurityPolicy
from tests.e2e.helpers.assertions import assert_controls_are_labeled, assert_no_document_overflow
from tests.e2e.helpers.base import VinovaE2EBase

pytestmark = pytest.mark.e2e


@override_settings(VINOVA_NOTIFICATION_EMAIL_PROVIDER="django")
class TestF19SchedulingAndApprovals(VinovaE2EBase):
    """ES: Recorre interfaces reales con datos QA sinteticos. EN: Traverses real interfaces with synthetic QA data."""

    def setUp(self):
        super().setUp()
        QA_OUTBOX.clear()
        permission, _ = PermissionCode.objects.get_or_create(
            code="portal.access",
            defaults={"module": "portal", "name": "Acceso al portal"},
        )
        role = Role.objects.create(code="f19-client-e2e", name="Cliente F19 E2E")
        role.permissions.add(permission)
        self.client_user = User.objects.create_user(
            username="f19-client",
            email="f19-client@example.com",
            phone="0999999998",
            password=self.password,
        )
        UserRole.objects.create(user=self.client_user, role=role)
        self.client_customer = Customer.objects.create(
            first_name="Cliente",
            last_name="F19 Sintetico",
            email=self.client_user.email,
            phone=self.client_user.phone,
            province="Pichincha",
            city="Quito",
            account=self.client_user,
            assigned_branch=self.branch,
            status=Customer.Status.ACTIVE,
        )
        CustomerNotificationPreference.objects.create(
            customer=self.client_customer,
            email_enabled=True,
        )
        mark_email_verified(user=self.client_user)
        self.appointment_type = AppointmentType.objects.create(
            code="asesoria-f19",
            name="Asesoria comercial F19",
            description="Atencion comercial sintetica para evidencia automatizada.",
            duration_minutes=30,
            default_capacity=1,
        )
        local_start = timezone.localtime(timezone.now() + timedelta(days=3)).replace(
            hour=10,
            minute=0,
            second=0,
            microsecond=0,
        )
        self.preferred_start = local_start
        AppointmentAvailability.objects.create(
            branch=self.branch,
            appointment_type=self.appointment_type,
            weekday=local_start.weekday(),
            starts_at=time(9, 0),
            ends_at=time(17, 0),
            slot_minutes=30,
            capacity=1,
        )
        self.capture_root = Path(
            os.getenv("VINOVA_F19_MAP_ROOT", str(self.artifact_root / "functional-maps-f19"))
        )
        self.capture_root.mkdir(parents=True, exist_ok=True)
        public_settings = get_public_settings(self.company)
        public_settings.allow_client_registration = True
        public_settings.save(update_fields=["allow_client_registration", "updated_at"])
        self.console_errors = []
        self.page_errors = []
        self.page.on(
            "console",
            lambda message: self.record_console_error(self.console_errors, message),
        )
        self.page.on("pageerror", lambda error: self.page_errors.append(str(error)))

    def _capture(self, name):
        self.page.screenshot(path=str(self.capture_root / name), full_page=True, timeout=120_000)

    def _portal_login(self, next_path="/mi-cuenta/"):
        self.page.goto(f"{self.live_server_url}/accounts/login/?next={next_path}")
        self.page.locator("input[name='username']").fill(self.client_user.username)
        self.page.locator("input[name='password']").fill(self.password)
        self.page.get_by_role("button", name="Ingresar").click()
        # ES: Espera la redirección autenticada; WebKit puede declarar la
        # página de login ociosa antes de que comience la navegación del POST.
        # EN: Wait for the authenticated redirect; WebKit may report the login
        # page idle before the POST navigation has started.
        # ES: Compara el path real. Un glob también puede coincidir con el
        # parámetro `?next=` de la propia pantalla de login.
        # EN: Compare the actual path. A glob may also match the login page's
        # own `?next=` query parameter.
        self.page.wait_for_url(
            lambda url: urlsplit(url).path == next_path,
            wait_until="networkidle",
        )
        assert self.page.locator("input[name='username']").count() == 0
        self.page.wait_for_load_state("networkidle")

    def _reset_browser_session(self):
        self.context.clear_cookies(name=settings.SESSION_COOKIE_NAME)

    def _assert_responsive_current(self, label):
        """ES: Reabre la ruta en todos los anchos F19 y comprueba etiquetas. EN: Reopens the route at every F19 width and checks labels."""

        url = self.page.url
        for width in (320, 360, 375, 390, 430, 768, 1024, 1440):
            viewport = {"width": width, "height": 844 if width < 768 else 900}
            self.page.set_viewport_size(viewport)
            response = self.page.goto(url, wait_until="networkidle")
            assert response is not None and response.status == 200
            assert_no_document_overflow(self.page, label, viewport)
            assert_controls_are_labeled(self.page, label)

    def test_f19_context_contact_request_staff_confirmation_and_responsive(self):
        discover = (
            f"/citas/?type={self.appointment_type.code}&branch={self.branch.pk}"
            f"&vehicle={self.vehicle.public_slug}"
        )
        response = self.page.goto(f"{self.live_server_url}{discover}", wait_until="networkidle")
        assert response is not None and response.status == 200
        assert self.page.get_by_role("heading", name="Solicita una cita con el equipo de VINOVA").is_visible()
        self._capture("f19-01-agendamiento-publico.png")
        self._assert_responsive_current("/citas/")

        public_actions = self.page.locator("#main-content")
        register_href = public_actions.get_by_role(
            "link", name="Crear cuenta", exact=True
        ).get_attribute("href")
        assert "next=" in register_href and "mi-cuenta%2Fcitas%2Fnueva" in register_href
        self.page.goto(f"{self.live_server_url}{register_href}", wait_until="networkidle")
        self._capture("f19-02-registro-contextual.png")
        self.page.go_back(wait_until="networkidle")

        login_link = public_actions.get_by_role(
            "link", name="Iniciar sesión", exact=True
        )
        href = login_link.get_attribute("href")
        assert "next=" in href and "mi-cuenta%2Fcitas%2Fnueva" in href
        login_link.click()
        self.page.wait_for_url("**/accounts/login/**")
        self._capture("f19-02b-invitado-continuidad.png")
        self.page.locator("input[name='username']").fill(self.client_user.username)
        self.page.locator("input[name='password']").fill(self.password)
        self.page.get_by_role("button", name="Ingresar").click()
        self.page.wait_for_url("**/mi-cuenta/citas/nueva/**")
        assert self.page.locator("select[name='appointment_type']").input_value() == str(self.appointment_type.pk)
        assert self.page.locator("select[name='branch']").input_value() == str(self.branch.pk)
        assert self.page.locator("select[name='vehicle']").input_value() == str(self.vehicle.pk)
        self._capture("f19-03-contexto-recuperado.png")

        self.page.goto(f"{self.live_server_url}/mi-cuenta/verificacion/telefono/", wait_until="networkidle")
        self.page.get_by_role("button", name="Solicitar").click()
        # ES: La respuesta vuelve a la misma URL; espera el formulario que
        # solo aparece después de crear y entregar el desafío.
        # EN: The response returns to the same URL; wait for the form that is
        # rendered only after the challenge is created and delivered.
        self.page.locator("input[name='code']").wait_for(state="visible")
        assert QA_OUTBOX and QA_OUTBOX[-1]["phone"].endswith("99999998")
        self._capture("f19-04-verificacion-contacto.png")
        self.page.locator("input[name='code']").fill(QA_OUTBOX[-1]["code"])
        self.page.get_by_role("button", name="Confirmar c").click()
        self.page.wait_for_url("**/mi-cuenta/perfil/")

        self.page.goto(f"{self.live_server_url}/mi-cuenta/citas/", wait_until="networkidle")
        self._capture("f19-05-mis-citas.png")
        self.page.goto(f"{self.live_server_url}/mi-cuenta/citas/nueva/", wait_until="networkidle")
        self.page.locator("select[name='appointment_type']").select_option(str(self.appointment_type.pk))
        self.page.locator("select[name='branch']").select_option("")
        self.page.locator("select[name='vehicle']").select_option("")
        self.page.locator("input[name='preferred_start']").fill(self.preferred_start.strftime("%Y-%m-%dT%H:%M"))
        self.page.locator("textarea[name='customer_notes']").fill("Deseo revisar opciones comerciales sinteticas.")
        # ES: El comodín de la URL también coincide con `/nueva/`; espera el
        # POST para no consultar la base antes de que WebKit navegue al detalle.
        # EN: The URL wildcard also matches `/nueva/`; wait for the POST so the
        # database is not queried before WebKit navigates to the detail page.
        with self.page.expect_navigation(wait_until="networkidle"):
            self.page.get_by_role("button", name="Enviar solicitud").click()
        appointment = AppointmentRequest.objects.get(customer=self.client_customer)
        assert appointment.status == AppointmentRequest.Status.PENDING
        assert appointment.branch is None
        assert self.page.get_by_text("Pendiente", exact=True).first.is_visible()
        assert [message.subject for message in mail.outbox] == ["Solicitud de cita recibida"]
        self._capture("f19-06-solicitud-pendiente.png")

        self._assert_responsive_current("/mi-cuenta/citas/detalle")

        self._reset_browser_session()
        self.login(self.admin)
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.goto(f"{self.live_server_url}/dashboard/citas/{appointment.pk}/", wait_until="networkidle")
        assert_no_document_overflow(self.page, "/dashboard/citas/detalle", {"width": 390, "height": 844})
        assert_controls_are_labeled(self.page, "/dashboard/citas/detalle")
        self._capture("f19-07-panel-staff.png")
        self._assert_responsive_current("/dashboard/citas/detalle")
        self.page.locator("select[name='branch']").select_option(str(self.branch.pk))
        # ES: WebKit puede resolver wait_for_load_state sobre el documento
        # actual antes de que el POST inicie; sincroniza explícitamente con la
        # navegación producida por el formulario.
        # EN: WebKit may resolve wait_for_load_state against the current
        # document before the POST starts; explicitly synchronize with the
        # navigation produced by the form.
        with self.page.expect_navigation(wait_until="networkidle"):
            self.page.get_by_role("button", name="Guardar sucursal").click()
        appointment.refresh_from_db()
        assert appointment.branch == self.branch
        # ES: La confirmación también envía un POST; espera su navegación
        # antes de consultar el estado persistido.
        # EN: Confirmation also submits a POST; await its navigation before
        # reading the persisted status.
        with self.page.expect_navigation(wait_until="networkidle"):
            self.page.get_by_role("button", name="Confirmar cita").click()
        appointment.refresh_from_db()
        assert appointment.status == AppointmentRequest.Status.CONFIRMED
        assert [message.subject for message in mail.outbox] == [
            "Solicitud de cita recibida",
            "Sucursal definida para tu solicitud",
            "Cita confirmada",
        ]
        deliveries = NotificationDelivery.objects.filter(
            recipient__notification__dedup_key__startswith=f"appointment:{appointment.pk}:"
        )
        assert deliveries.count() == 3
        assert set(deliveries.values_list("status", flat=True)) == {NotificationDelivery.Status.ACCEPTED}
        assert not deliveries.filter(delivered_at__isnull=False).exists()
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.reload_page(wait_until="networkidle")
        self._capture("f19-08-confirmacion-humana.png")

        self._reset_browser_session()
        self._portal_login("/mi-cuenta/citas/")
        self.page.goto(f"{self.live_server_url}/mi-cuenta/citas/{appointment.public_id}/", wait_until="networkidle")
        assert self.page.get_by_text("Confirmada", exact=True).first.is_visible()
        assert not self.console_errors, self.console_errors
        assert not self.page_errors, self.page_errors

    def test_f19_critical_request_and_owner_configuration_ui(self):
        self.login(self.admin)
        policy = SecurityPolicy.current()
        self.page.goto(f"{self.live_server_url}/dashboard/security/policy/", wait_until="networkidle")
        self.page.locator("select[name='staff_access_mode']").select_option(SecurityPolicy.StaffAccessMode.MONITOR)
        self.page.locator("textarea[name='staff_access_change_reason']").fill(
            "Validacion E2E sintetica del flujo de doble autorizacion."
        )
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.get_by_role("button", name="Guardar").click()
        self.page.wait_for_url("**/dashboard/approvals/*/")
        policy.refresh_from_db()
        assert policy.staff_access_mode == SecurityPolicy.StaffAccessMode.OFF
        assert self.page.get_by_text("Quorum congelado").is_visible()
        assert_no_document_overflow(self.page, "/dashboard/approvals/detalle", {"width": 390, "height": 844})
        assert_controls_are_labeled(self.page, "/dashboard/approvals/detalle")
        self._capture("f19-09-aprobacion-critica.png")
        self._assert_responsive_current("/dashboard/approvals/detalle")

        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.goto(f"{self.live_server_url}/dashboard/approvals/policies/", wait_until="networkidle")
        assert self.page.get_by_role("heading", name="Pol").first.is_visible()
        assert_no_document_overflow(self.page, "/dashboard/approvals/policies", {"width": 390, "height": 844})
        assert_controls_are_labeled(self.page, "/dashboard/approvals/policies")
        self._capture("f19-10-configuracion-owner.png")
        self._assert_responsive_current("/dashboard/approvals/policies")
        assert not self.console_errors, self.console_errors
        assert not self.page_errors, self.page_errors
