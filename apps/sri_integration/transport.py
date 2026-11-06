"""ES: Cliente SOAP restringido para recepción y autorización del SRI.

EN: Restricted SOAP client for SRI reception and authorization.

Solo se permiten los hosts oficiales del SRI sobre HTTPS o un simulador loopback
habilitado explícitamente para QA. El proveedor permanece deshabilitado por
defecto. No se siguen redirecciones y los errores no exponen secretos.

Only official SRI hosts over HTTPS or an explicitly enabled loopback simulator
for QA are allowed. The provider stays disabled by default. Redirects are not
followed and errors do not expose secrets.
"""

from __future__ import annotations

import base64
import ipaddress
from dataclasses import dataclass, field
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

from django.conf import settings
from django.core.exceptions import ValidationError
from lxml import etree

from apps.sri_integration.models import SriConfiguration

SOAP_ENV_NS = "http://schemas.xmlsoap.org/soap/envelope/"
RECEPTION_NS = "http://ec.gob.sri.ws.recepcion"
AUTHORIZATION_NS = "http://ec.gob.sri.ws.autorizacion"
OFFICIAL_HOSTS = {"celcer.sri.gob.ec", "cel.sri.gob.ec"}
MAX_RESPONSE_BYTES = 10 * 1024 * 1024

TEST_RECEPTION_URL = "https://celcer.sri.gob.ec/comprobantes-electronicos-ws/RecepcionComprobantesOffline"
TEST_AUTHORIZATION_URL = "https://celcer.sri.gob.ec/comprobantes-electronicos-ws/AutorizacionComprobantesOffline"
PRODUCTION_RECEPTION_URL = "https://cel.sri.gob.ec/comprobantes-electronicos-ws/RecepcionComprobantesOffline"
PRODUCTION_AUTHORIZATION_URL = "https://cel.sri.gob.ec/comprobantes-electronicos-ws/AutorizacionComprobantesOffline"


@dataclass(frozen=True)
class SriMessage:
    """ES: Mensaje normalizado del SRI. EN: Normalized SRI message."""

    identifier: str = ""
    message: str = ""
    additional_info: str = ""
    message_type: str = ""


@dataclass(frozen=True)
class ReceptionResult:
    """ES: Resultado de recepción; RECIBIDA no equivale a autorización.

    EN: Reception result; RECEIVED is not equivalent to authorization.
    """

    status: str
    received: bool
    messages: list[SriMessage] = field(default_factory=list)
    raw_xml: bytes = b""


@dataclass(frozen=True)
class AuthorizationResult:
    """ES: Resultado de autorización con evidencia oficial.

    EN: Authorization result with official evidence.
    """

    status: str
    authorization_number: str = ""
    authorized_at_raw: str = ""
    authorized_xml: str = ""
    messages: list[SriMessage] = field(default_factory=list)
    raw_xml: bytes = b""


class _NoRedirect(HTTPRedirectHandler):
    """ES: Convierte una redirección en error para evitar SSRF.

    EN: Turns a redirect into an error to prevent SSRF.
    """

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url, code, "redirect_blocked", headers, fp)


def _parser() -> etree.XMLParser:
    return etree.XMLParser(resolve_entities=False, no_network=True, recover=False, huge_tree=False)


def _is_loopback(host: str) -> bool:
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return host.casefold() == "localhost"


def _validate_endpoint(url: str) -> None:
    """ES: Aplica allowlist estricta antes de cualquier conexión.

    EN: Applies a strict allowlist before any connection.
    """

    parsed = urlparse(url)
    if parsed.username or parsed.password:
        raise ValidationError("El endpoint SRI no admite credenciales embebidas.")
    if parsed.scheme == "https" and parsed.hostname in OFFICIAL_HOSTS:
        return
    if (
        settings.VINOVA_SRI_TRANSPORT_ALLOW_LOCAL_SIMULATOR
        and parsed.scheme in {"http", "https"}
        and parsed.hostname
        and _is_loopback(parsed.hostname)
    ):
        return
    raise ValidationError("El endpoint SRI no está permitido por la política de transporte.")


def _endpoint(kind: str, environment: str) -> str:
    if environment == SriConfiguration.Environment.PRODUCTION:
        default = PRODUCTION_RECEPTION_URL if kind == "reception" else PRODUCTION_AUTHORIZATION_URL
    else:
        default = TEST_RECEPTION_URL if kind == "reception" else TEST_AUTHORIZATION_URL
    override = (
        settings.VINOVA_SRI_RECEPTION_URL if kind == "reception" else settings.VINOVA_SRI_AUTHORIZATION_URL
    )
    return (override or default).strip()


def _require_enabled() -> None:
    if settings.VINOVA_SRI_TRANSPORT_PROVIDER != "sri_soap":
        raise ValidationError("El transporte SRI no está habilitado en esta instalación.")


def _post(url: str, payload: bytes) -> bytes:
    _validate_endpoint(url)
    request = Request(
        url,
        data=payload,
        headers={
            "Content-Type": "text/xml; charset=utf-8",
            "SOAPAction": '""',
            "Accept": "text/xml",
        },
        method="POST",
    )
    opener = build_opener(_NoRedirect)
    try:
        with opener.open(request, timeout=settings.VINOVA_SRI_TRANSPORT_TIMEOUT) as response:
            body = response.read(MAX_RESPONSE_BYTES + 1)
    except HTTPError as exc:
        raise ValidationError(f"El SRI respondió con error HTTP {exc.code}.") from exc
    except (TimeoutError, URLError, OSError) as exc:
        raise ValidationError("El servicio del SRI no está disponible temporalmente.") from exc
    if len(body) > MAX_RESPONSE_BYTES:
        raise ValidationError("La respuesta del SRI excede el tamaño permitido.")
    return body


def _local(element, name: str):
    """ES: Busca el primer descendiente por nombre local (ignora prefijo).

    EN: Finds the first descendant by local name (prefix-agnostic).
    """

    matches = element.xpath(f".//*[local-name()='{name}']")
    return matches[0] if matches else None


def _messages(parent) -> list[SriMessage]:
    result = []
    for mention in parent.xpath(".//*[local-name()='mensaje']"):
        result.append(
            SriMessage(
                identifier=(_local(mention, "identificador").text or "").strip() if _local(mention, "identificador") is not None else "",
                message=(_local(mention, "mensaje").text or "").strip() if _local(mention, "mensaje") is not None else "",
                additional_info=(
                    (_local(mention, "informacionAdicional").text or "").strip()
                    if _local(mention, "informacionAdicional") is not None
                    else ""
                ),
                message_type=(
                    (_local(mention, "tipo").text or "").strip()
                    if _local(mention, "tipo") is not None
                    else ""
                ),
            )
        )
    return result


def _parse_xml(body: bytes) -> etree._Element:
    try:
        return etree.fromstring(body, _parser())
    except etree.XMLSyntaxError as exc:
        raise ValidationError("El SRI devolvió una respuesta XML inválida.") from exc


def send_reception(xml_bytes: bytes, *, environment: str) -> ReceptionResult:
    """ES: Envía el XML firmado al servicio de recepción del SRI.

    EN: Sends signed XML to the SRI reception service.
    """

    _require_enabled()
    if not xml_bytes:
        raise ValidationError("No hay XML firmado para enviar al SRI.")
    encoded = base64.b64encode(xml_bytes).decode("ascii")
    envelope = (
        f'<?xml version="1.0" encoding="UTF-8"?>'
        f'<soapenv:Envelope xmlns:soapenv="{SOAP_ENV_NS}" xmlns:ec="{RECEPTION_NS}">'
        f"<soapenv:Header/>"
        f"<soapenv:Body><ec:validarComprobante><xml>{encoded}</xml></ec:validarComprobante></soapenv:Body>"
        f"</soapenv:Envelope>"
    ).encode("utf-8")
    raw = _post(_endpoint("reception", environment), envelope)
    root = _parse_xml(raw)
    status_element = _local(root, "estado")
    status = (status_element.text or "").strip() if status_element is not None else ""
    if not status:
        raise ValidationError("El SRI no devolvió un estado de recepción reconocible.")
    return ReceptionResult(
        status=status,
        received=status == "RECIBIDA",
        messages=_messages(root),
        raw_xml=raw,
    )


def query_authorization(access_key: str, *, environment: str) -> AuthorizationResult:
    """ES: Consulta autorización por clave de acceso; EN PROCESO no autoriza.

    EN: Queries authorization by access key; EN PROCESO does not authorize.
    """

    _require_enabled()
    if not access_key.isdigit() or len(access_key) != 49:
        raise ValidationError("La clave de acceso SRI debe tener 49 dígitos.")
    envelope = (
        f'<?xml version="1.0" encoding="UTF-8"?>'
        f'<soapenv:Envelope xmlns:soapenv="{SOAP_ENV_NS}" xmlns:ec="{AUTHORIZATION_NS}">'
        f"<soapenv:Header/>"
        f"<soapenv:Body><ec:autorizacionComprobante>"
        f"<claveAccesoComprobante>{access_key}</claveAccesoComprobante>"
        f"</ec:autorizacionComprobante></soapenv:Body>"
        f"</soapenv:Envelope>"
    ).encode("utf-8")
    raw = _post(_endpoint("authorization", environment), envelope)
    root = _parse_xml(raw)
    authorization = _local(root, "autorizacion")
    if authorization is None:
        # ES: Sin bloque de autorización, el documento no está autorizado.
        # EN: Without an authorization block, the document is not authorized.
        return AuthorizationResult(status="", messages=_messages(root), raw_xml=raw)
    status_element = _local(authorization, "estado")
    status = (status_element.text or "").strip() if status_element is not None else ""
    number_element = _local(authorization, "numeroAutorizacion")
    number = (number_element.text or "").strip() if number_element is not None else ""
    if status == "AUTORIZADO" and not number:
        # ES: La ficha 2.34 indica que offline la clave de acceso es el número.
        # EN: Ficha 2.34 states that offline the access key is the number.
        number = access_key
    date_element = _local(authorization, "fechaAutorizacion")
    authorized_at_raw = (date_element.text or "").strip() if date_element is not None else ""
    xml_element = _local(authorization, "comprobante")
    authorized_xml = (xml_element.text or "").strip() if xml_element is not None else ""
    return AuthorizationResult(
        status=status,
        authorization_number=number if status == "AUTORIZADO" else "",
        authorized_at_raw=authorized_at_raw if status == "AUTORIZADO" else "",
        authorized_xml=authorized_xml if status == "AUTORIZADO" else "",
        messages=_messages(authorization),
        raw_xml=raw,
    )


def describe_transport() -> dict:
    """ES: Estado no sensible del transporte para diagnóstico.

    EN: Non-sensitive transport state for diagnostics.
    """

    return {
        "provider": settings.VINOVA_SRI_TRANSPORT_PROVIDER,
        "timeout": settings.VINOVA_SRI_TRANSPORT_TIMEOUT,
        "local_simulator": settings.VINOVA_SRI_TRANSPORT_ALLOW_LOCAL_SIMULATOR,
        "test_reception_host": urlparse(TEST_RECEPTION_URL).hostname,
        "test_authorization_host": urlparse(TEST_AUTHORIZATION_URL).hostname,
    }
