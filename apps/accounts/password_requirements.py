"""ES: Expone criterios de contraseña derivados de validadores reales.

EN: Exposes password criteria derived from the actual validators.
"""

from __future__ import annotations

import re

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import get_default_password_validators
from django.core.exceptions import ValidationError

from apps.security_center.models import SecurityPolicy


def evaluate_password_requirements(password: str, *, attributes: dict | None = None) -> list[dict]:
    """Return live hints; normal form validation remains the final authority."""

    password = (password or "")[:256]
    attributes = attributes or {}
    policy = SecurityPolicy.current()
    validators = get_default_password_validators()
    minimums = [
        validator.min_length
        for validator in validators
        if validator.__class__.__name__ == "MinimumLengthValidator"
    ]
    minimum_length = max([policy.min_password_length, *minimums])
    requirements = [
        {
            "code": "length",
            "label": f"Al menos {minimum_length} caracteres",
            "valid": len(password) >= minimum_length,
        }
    ]
    composition = (
        ("uppercase", "Una letra mayúscula", policy.require_uppercase, r"[A-ZÁÉÍÓÚÑ]"),
        ("lowercase", "Una letra minúscula", policy.require_lowercase, r"[a-záéíóúñ]"),
        ("digit", "Un número", policy.require_digit, r"\d"),
        ("symbol", "Un símbolo", policy.require_symbol, r"[^\w\s]"),
    )
    requirements.extend(
        {"code": code, "label": label, "valid": bool(re.search(pattern, password))}
        for code, label, enabled, pattern in composition
        if enabled
    )

    user = get_user_model()(
        username=str(attributes.get("username", ""))[:150],
        email=str(attributes.get("email", ""))[:254],
        first_name=str(attributes.get("first_name", ""))[:150],
        last_name=str(attributes.get("last_name", ""))[:150],
    )
    labels = {
        "UserAttributeSimilarityValidator": ("similarity", "No se parece a tus datos personales"),
        "CommonPasswordValidator": ("common", "No es una contraseña común"),
        "NumericPasswordValidator": ("numeric", "No contiene únicamente números"),
    }
    for validator in validators:
        descriptor = labels.get(validator.__class__.__name__)
        if descriptor is None:
            continue
        try:
            validator.validate(password, user=user)
        except ValidationError:
            valid = False
        else:
            valid = bool(password)
        requirements.append({"code": descriptor[0], "label": descriptor[1], "valid": valid})
    return requirements
