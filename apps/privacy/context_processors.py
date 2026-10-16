"""Contexto de consentimiento para plantillas públicas, Staff y portal.

Consent context for public, Staff, and portal templates.
"""

from apps.privacy.cookies import read_cookie_preferences


def cookie_preferences_context(request):
    preferences = read_cookie_preferences(request)
    return {
        "vinova_cookie_preferences": preferences,
        "vinova_cookie_consent_required": not preferences.decided,
    }
