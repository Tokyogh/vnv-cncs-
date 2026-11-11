"""ES: Este módulo especifica regresiones ejecutables para el dominio de pruebas integrales.

EN: This module specifies executable regressions for the cross-domain tests domain.

Contexto existente / Existing context:
Regression coverage for DRF negotiation hardening in the security domain.
"""

from __future__ import annotations

import io
import json

import pytest
from rest_framework.exceptions import ParseError
from rest_framework.parsers import JSONParser

from apps.api.models import APIClient, APIScope
from apps.api.services import issue_api_client_token

LEADS_URL = "/api/v1/integrations/leads/"

# Codecs que transforman bytes en lugar de decodificar texto; «zip» es un alias
# registrado de zlib_codec, por lo que también verifica la resolución de alias.
BYTE_TRANSFORM_CODECS = ["zlib_codec", "bz2_codec", "base64_codec", "uu_codec", "hex_codec", "zip"]


@pytest.fixture
def api_token(django_user_model):
    # ES: Cliente API con superusuario de servicio y sin sucursal: la autenticación
    # no consume el cuerpo de la solicitud y la prueba llega intacta a la
    # negociación de contenidos de DRF.
    # EN: API client with a superuser service user and no branch: authentication
    # does not consume the request body and the test reaches DRF content
    # negotiation untouched.
    user = django_user_model.objects.create_user(
        username="negotiation-admin",
        email="negotiation-admin@example.com",
        password="Passw0rd!2345",
        is_staff=True,
        is_superuser=True,
    )
    api_client = APIClient.objects.create(
        name="Endurecimiento de negociación",
        service_user=user,
        branch=None,
        allowed_ip_networks="127.0.0.1/32",
    )
    scopes = []
    for code in ("api:read", "leads:write"):
        scope, _ = APIScope.objects.get_or_create(
            code=code,
            defaults={"name": code, "description": "Alcance de regresión"},
        )
        scopes.append(scope)
    api_client.scopes.set(scopes)
    return issue_api_client_token(api_client, actor=user)


def _auth(token):
    return {"HTTP_AUTHORIZATION": f"Bearer {token}"}


# ES: GHSA-33wh-fxxf-88vv: un Accept gigante debe truncarse/limitarse de forma
# acotada y nunca provocar un 500 o un procesamiento no acotado.
# EN: GHSA-33wh-fxxf-88vv: a giant Accept header must be truncated/capped in a
# bounded way and never cause a 500 or unbounded processing.
@pytest.mark.django_db
def test_oversized_accept_header_with_repeated_tokens_is_bounded(client, api_token):
    huge_accept = "application/json, " * 700
    response = client.get("/api/v1/meta/", HTTP_ACCEPT=huge_accept, **_auth(api_token))
    assert response.status_code in (200, 406)


@pytest.mark.django_db
def test_giant_single_accept_token_is_not_acceptable(client, api_token):
    giant = "application/" + "x" * 20000
    response = client.get("/api/v1/meta/", HTTP_ACCEPT=giant, **_auth(api_token))
    assert response.status_code == 406


# ES: GHSA-3547-9m27-7rxg: un charset de bytes-a-bytes en Content-Type permite
# descompresión no acotada tras el límite de tamaño de subida; DRF debe
# rechazarlo antes de decodificar el cuerpo. Se verifica a nivel de parser
# (el cliente de pruebas de Django no puede transportar estos charsets).
# EN: GHSA-3547-9m27-7rxg: a bytes-to-bytes charset in Content-Type allows
# unbounded decompression after the upload size limit; DRF must refuse it
# before decoding the body. Verified at the parser level (Django's test client
# cannot transport these charsets).
@pytest.mark.parametrize("charset", BYTE_TRANSFORM_CODECS)
def test_non_text_charset_is_refused_before_decoding(charset):
    with pytest.raises(ParseError) as excinfo:
        JSONParser().parse(io.BytesIO(b'{"full_name": "Prueba Charset"}'), parser_context={"encoding": charset})
    assert str(excinfo.value) == f'Unsupported charset "{charset}" in request Content-Type header.'


@pytest.mark.django_db
def test_text_charset_is_still_honoured_end_to_end(client, api_token):
    # ES: Control positivo: un charset textual válido debe seguir decodificándose
    # correctamente en todo el flujo HTTP (cliente y servidor).
    # EN: Positive control: a valid text charset must still decode correctly
    # through the whole HTTP flow (client and server).
    payload = {
        "full_name": "Prueba Unicode",
        "email": "utf16@example.com",
        "phone": "0991112233",
        "city": "Guayaquil",
        "province": "Guayas",
        "message": "Solicita información",
        "consent_data_processing": True,
    }
    response = client.post(
        LEADS_URL,
        data=json.dumps(payload),
        content_type="application/json; charset=utf-16",
        HTTP_IDEMPOTENCY_KEY="charset-text-utf16-regression",
        **_auth(api_token),
    )
    assert response.status_code == 201


# ES: Endurecimiento 3.18.x de la negociación: un Content-Type de más de 256
# caracteres se rechaza con 415 sin intentar seleccionar el parser.
# EN: 3.18.x negotiation hardening: a Content-Type longer than 256 characters is
# refused with 415 without attempting to select a parser.
@pytest.mark.django_db
def test_overlong_content_type_is_refused(client, api_token):
    overlong = "application/json; boundary=" + "a" * 300
    response = client.post(
        LEADS_URL,
        data=b'{"full_name": "Prueba Larga", "phone": "0991112233"}',
        content_type=overlong,
        HTTP_IDEMPOTENCY_KEY="content-type-overlong-regression",
        **_auth(api_token),
    )
    assert response.status_code == 415
