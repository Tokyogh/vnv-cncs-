"""ES: Regresiones RCT para GA4, consentimiento, CSP y superficies privadas.

EN: RCT regressions for GA4, consent, CSP, and private surfaces.
"""

from __future__ import annotations

import pytest
from django.conf import settings
from django.core.exceptions import ValidationError
from django.urls import reverse

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.audit.models import AuditLog
from apps.companies.models import Company
from apps.enterprise.forms import AnalyticsSettingsForm
from apps.enterprise.models import CompanyPublicSettings
from apps.privacy.cookies import encode_cookie_preferences


pytestmark = pytest.mark.django_db


@pytest.fixture
def company():
    return Company.objects.create(
        legal_name="Vinova Analytics QA S.A.",
        commercial_name="Vinova Analytics QA",
        ruc="1799999999001",
        is_active=True,
    )


@pytest.fixture
def enterprise_admin(django_user_model):
    user = django_user_model.objects.create_user(
        username="ga4-admin",
        email="ga4-admin@example.com",
        password="x",
    )
    permission = PermissionCode.objects.create(
        module="enterprise",
        code="enterprise.manage",
        name="Administrar empresa",
    )
    role = Role.objects.create(code="ga4_admin", name="Administrador GA4", level=5)
    role.permissions.add(permission)
    UserRole.objects.create(user=user, role=role)
    return user


def _grant_analytics_consent(client):
    client.cookies[settings.VINOVA_COOKIE_CONSENT_NAME] = encode_cookie_preferences(
        preferences=False,
        analytics=True,
        external_media=False,
    )


def _configure_ga4(company, **overrides):
    values = {
        "ga4_enabled": True,
        "ga4_measurement_id": "G-PSW1MY7HB4",
        "ga4_allowed_events": ["page_view", "view_item"],
    }
    values.update(overrides)
    return CompanyPublicSettings.objects.create(company=company, **values)


def test_ga4_is_off_by_default_even_with_analytics_consent(client, company):
    CompanyPublicSettings.objects.create(company=company)
    _grant_analytics_consent(client)

    response = client.get(reverse("dashboard:home"))

    assert response.status_code == 200
    assert b'name="vinova-ga4"' not in response.content
    assert b"/static/js/ga4.js" not in response.content
    assert "googletagmanager.com" not in response["Content-Security-Policy"]


@pytest.mark.parametrize("analytics", [False, None])
def test_ga4_requires_prior_explicit_consent(client, company, analytics):
    _configure_ga4(company)
    if analytics is not None:
        client.cookies[settings.VINOVA_COOKIE_CONSENT_NAME] = encode_cookie_preferences(
            preferences=False,
            analytics=analytics,
            external_media=False,
        )

    response = client.get(reverse("dashboard:home"))

    assert b'name="vinova-ga4"' not in response.content
    assert b"/static/js/ga4.js" not in response.content
    assert "googletagmanager.com" not in response["Content-Security-Policy"]


def test_ga4_loads_only_the_validated_tag_and_minimal_csp_on_public_page(client, company):
    _configure_ga4(company)
    _grant_analytics_consent(client)

    response = client.get(reverse("dashboard:home"))

    body = response.content.decode()
    csp = response["Content-Security-Policy"]
    assert response.status_code == 200
    assert "/static/js/ga4.js" in body
    assert 'name="vinova-ga4" content="G-PSW1MY7HB4"' in body
    assert 'data-events="page_view,view_item"' in body
    assert "https://www.googletagmanager.com" in csp
    assert "https://*.google-analytics.com" in csp
    assert "doubleclick.net" not in csp
    assert "googlesyndication.com" not in csp


def test_ga4_is_absent_for_authenticated_staff_and_private_surfaces(
    client,
    company,
    enterprise_admin,
):
    _configure_ga4(company)
    _grant_analytics_consent(client)
    client.force_login(enterprise_admin)

    public_response = client.get(reverse("dashboard:home"))
    private_response = client.get(reverse("enterprise:analytics"))

    for response in (public_response, private_response):
        assert b'name="vinova-ga4"' not in response.content
        assert b"/static/js/ga4.js" not in response.content
        assert "googletagmanager.com" not in response["Content-Security-Policy"]


def test_ga4_form_rejects_invalid_or_missing_measurement_id(company):
    instance = CompanyPublicSettings(company=company)
    invalid = AnalyticsSettingsForm(
        data={
            "ga4_enabled": "on",
            "ga4_measurement_id": "G-INVALID<script>",
            "ga4_allowed_events": ["page_view"],
        },
        instance=instance,
    )
    missing = AnalyticsSettingsForm(
        data={"ga4_enabled": "on", "ga4_measurement_id": "", "ga4_allowed_events": []},
        instance=instance,
    )

    assert not invalid.is_valid()
    assert "ga4_measurement_id" in invalid.errors
    assert not missing.is_valid()
    assert "ga4_measurement_id" in missing.errors


def test_model_rejects_unknown_ga4_event(company):
    item = CompanyPublicSettings(
        company=company,
        ga4_enabled=True,
        ga4_measurement_id="G-PSW1MY7HB4",
        ga4_allowed_events=["page_view", "purchase"],
    )

    with pytest.raises(ValidationError):
        item.full_clean()


def test_ga4_api_rejects_unknown_events_and_invalid_identifier(
    client,
    company,
    enterprise_admin,
):
    configured = CompanyPublicSettings.objects.create(company=company)
    client.force_login(enterprise_admin)

    unknown_event = client.patch(
        f"/api/company-public-settings/{configured.pk}/",
        {"ga4_allowed_events": ["page_view", "purchase"]},
        content_type="application/json",
    )
    invalid_id = client.patch(
        f"/api/company-public-settings/{configured.pk}/",
        {"ga4_enabled": True, "ga4_measurement_id": "G-INVALID"},
        content_type="application/json",
    )

    assert unknown_event.status_code == 400
    assert invalid_id.status_code == 400
    configured.refresh_from_db()
    assert configured.ga4_enabled is False
    assert configured.ga4_measurement_id == ""


def test_authorized_ga4_configuration_is_audited(client, company, enterprise_admin):
    CompanyPublicSettings.objects.create(company=company)
    client.force_login(enterprise_admin)

    response = client.post(
        reverse("enterprise:analytics"),
        {
            "ga4_enabled": "on",
            "ga4_measurement_id": "g-psw1my7hb4",
            "ga4_allowed_events": ["page_view", "appointment_request"],
        },
    )

    configured = CompanyPublicSettings.objects.get(company=company)
    assert response.status_code == 302
    assert configured.ga4_enabled is True
    assert configured.ga4_measurement_id == "G-PSW1MY7HB4"
    assert configured.ga4_allowed_events == ["page_view", "appointment_request"]
    assert AuditLog.objects.filter(
        user=enterprise_admin,
        action="enterprise.ga4.update",
        object_id=str(configured.pk),
    ).exists()
