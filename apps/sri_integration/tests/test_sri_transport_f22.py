"""ES: Regresiones del transporte SOAP, estados y RIDE del SRI F22.

EN: F22 SRI SOAP transport, state, and RIDE regressions.

El simulador HTTP corre en loopback y devuelve contratos SOAP conocidos. No se
contacta ningún servicio real del SRI ni se usa un certificado productivo.
"""

from __future__ import annotations

import io
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from django.core.exceptions import ValidationError
from pypdf import PdfReader

from apps.sri_integration.models import SriDocumentArtifact, SriElectronicDocument
from apps.sri_integration.ride import generate_ride
from apps.sri_integration.workflow import (
    refresh_document_authorization,
    sign_invoice_document,
    transmit_document_to_sri,
)

pytestmark = pytest.mark.django_db

RECEPTION_RECEIVED = """<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
<soap:Body><ns2:RespuestaRecepcionComprobante xmlns:ns2="http://ec.gob.sri.ws.recepcion">
<estado>RECIBIDA</estado><comprobantes><comprobante><claveAcceso>0</claveAcceso><mensajes/></comprobante></comprobantes>
</ns2:RespuestaRecepcionComprobante></soap:Body></soap:Envelope>"""

RECEPTION_REJECTED = """<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
<soap:Body><ns2:RespuestaRecepcionComprobante xmlns:ns2="http://ec.gob.sri.ws.recepcion">
<estado>DEVUELTA</estado><comprobantes><comprobante><claveAcceso>0</claveAcceso><mensajes>
<mensaje><identificador>35</identificador><mensaje>ARCHIVO NO CUMPLE ESTRUCTURA</mensaje><tipo>ERROR</tipo></mensaje>
</mensajes></comprobante></comprobantes></ns2:RespuestaRecepcionComprobante></soap:Body></soap:Envelope>"""

AUTHORIZATION_AUTHORIZED = """<RespuestaAutorizacionComprobante xmlns="http://ec.gob.sri.ws.autorizacion">
<claveAccesoConsultada>0</claveAccesoConsultada><numeroComprobantes>1</numeroComprobantes>
<autorizaciones><autorizacion><estado>AUTORIZADO</estado><numeroAutorizacion>0511202601179999999900120010020000000011234567818</numeroAutorizacion>
<fechaAutorizacion>2026-11-05T10:30:00-05:00</fechaAutorizacion><ambiente>PRUEBAS</ambiente>
<comprobante>&lt;factura/&gt;</comprobante><mensajes/></autorizacion></autorizaciones>
</RespuestaAutorizacionComprobante>"""

AUTHORIZATION_IN_PROCESS = """<RespuestaAutorizacionComprobante xmlns="http://ec.gob.sri.ws.autorizacion">
<claveAccesoConsultada>0</claveAccesoConsultada><numeroComprobantes>1</numeroComprobantes>
<autorizaciones><autorizacion><estado>EN PROCESO</estado><mensajes/></autorizacion></autorizaciones>
</RespuestaAutorizacionComprobante>"""

AUTHORIZATION_REJECTED = """<RespuestaAutorizacionComprobante xmlns="http://ec.gob.sri.ws.autorizacion">
<claveAccesoConsultada>0</claveAccesoConsultada><numeroComprobantes>1</numeroComprobantes>
<autorizaciones><autorizacion><estado>NO AUTORIZADO</estado><mensajes>
<mensaje><identificador>43</identificador><mensaje>FIRMA INVALIDA</mensaje><tipo>ERROR</tipo></mensaje>
</mensajes></autorizacion></autorizaciones>
</RespuestaAutorizacionComprobante>"""


class _SimulatorHandler(BaseHTTPRequestHandler):
    responses: dict[str, str] = {}

    def do_POST(self):  # noqa: N802 - http.server contract
        length = int(self.headers.get("Content-Length", "0"))
        self.rfile.read(length)
        body = self.responses.get(self.path, "").encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/xml; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):  # noqa: A002 - silence test server
        return


@pytest.fixture
def simulator():
    servers = []

    def start(*, reception: str, authorization: str):
        handler = type(
            "SimulatorHandler",
            (_SimulatorHandler,),
            {"responses": {"/recepcion": reception, "/autorizacion": authorization}},
        )
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        servers.append(server)
        return f"http://127.0.0.1:{server.server_address[1]}"

    yield start
    for server in servers:
        server.shutdown()
        server.server_close()


@pytest.fixture
def f22_signed_document(settings, f22_validated_document, f22_certificate, f22_admin):
    settings.VINOVA_SRI_SIGNING_PROVIDER = "p12_local"
    settings.VINOVA_SRI_SIGNATURE_ALGORITHM = "sha256"
    document, xml_bytes = f22_validated_document
    signed = sign_invoice_document(
        actor=f22_admin,
        document=document,
        xml_bytes=xml_bytes,
        certificate_bytes=f22_certificate["bytes"],
        password=f22_certificate["password"],
    )
    signed.refresh_from_db()
    return signed


def _enable_transport(settings, base_url: str):
    settings.VINOVA_SRI_TRANSPORT_PROVIDER = "sri_soap"
    settings.VINOVA_SRI_TRANSPORT_ALLOW_LOCAL_SIMULATOR = True
    settings.VINOVA_SRI_RECEPTION_URL = f"{base_url}/recepcion"
    settings.VINOVA_SRI_AUTHORIZATION_URL = f"{base_url}/autorizacion"


def test_transport_is_disabled_by_default(settings, f22_signed_document, f22_admin):
    settings.VINOVA_SRI_TRANSPORT_PROVIDER = "disabled"
    with pytest.raises(ValidationError, match="no está habilitado"):
        transmit_document_to_sri(actor=f22_admin, document=f22_signed_document)
    f22_signed_document.refresh_from_db()
    assert f22_signed_document.status == SriElectronicDocument.Status.SIGNED


def test_received_is_not_authorized(settings, simulator, f22_signed_document, f22_admin):
    _enable_transport(settings, simulator(reception=RECEPTION_RECEIVED, authorization=AUTHORIZATION_AUTHORIZED))
    document = transmit_document_to_sri(actor=f22_admin, document=f22_signed_document)
    document.refresh_from_db()
    assert document.status == SriElectronicDocument.Status.RECEIVED
    assert document.authorization_number == ""
    assert document.authorized_at is None
    assert document.artifacts.filter(kind=SriDocumentArtifact.Kind.RECEIPT_RESPONSE).exists()


def test_authorization_sets_evidence_and_enables_ride(settings, simulator, f22_signed_document, f22_admin):
    _enable_transport(settings, simulator(reception=RECEPTION_RECEIVED, authorization=AUTHORIZATION_AUTHORIZED))
    document = transmit_document_to_sri(actor=f22_admin, document=f22_signed_document)
    document = refresh_document_authorization(actor=f22_admin, document=document)
    document.refresh_from_db()
    assert document.status == SriElectronicDocument.Status.AUTHORIZED
    assert document.authorization_number == "0511202601179999999900120010020000000011234567818"
    assert document.authorized_at is not None
    ride = generate_ride(actor=f22_admin, document=document)
    pdf_payload = ride["pdf"].file.read()
    assert pdf_payload.startswith(b"%PDF")
    reader = PdfReader(io.BytesIO(pdf_payload))
    assert len(reader.pages) >= 1
    assert b"AUTORIZADO" in ride["html"].file.read()
    again = generate_ride(actor=f22_admin, document=document)
    assert again["pdf"].pk == ride["pdf"].pk


def test_in_process_does_not_authorize(settings, simulator, f22_signed_document, f22_admin):
    _enable_transport(
        settings, simulator(reception=RECEPTION_RECEIVED, authorization=AUTHORIZATION_IN_PROCESS)
    )
    document = transmit_document_to_sri(actor=f22_admin, document=f22_signed_document)
    document = refresh_document_authorization(actor=f22_admin, document=document)
    document.refresh_from_db()
    assert document.status == SriElectronicDocument.Status.AUTHORIZATION_PENDING
    assert document.authorization_number == ""
    assert document.authorized_at is None


def test_not_authorized_marks_rejected(settings, simulator, f22_signed_document, f22_admin):
    _enable_transport(
        settings, simulator(reception=RECEPTION_RECEIVED, authorization=AUTHORIZATION_REJECTED)
    )
    document = transmit_document_to_sri(actor=f22_admin, document=f22_signed_document)
    document = refresh_document_authorization(actor=f22_admin, document=document)
    document.refresh_from_db()
    assert document.status == SriElectronicDocument.Status.REJECTED
    assert document.last_error_code == "sri_not_authorized"


def test_reception_devuelta_marks_rejected(settings, simulator, f22_signed_document, f22_admin):
    _enable_transport(
        settings, simulator(reception=RECEPTION_REJECTED, authorization=AUTHORIZATION_AUTHORIZED)
    )
    document = transmit_document_to_sri(actor=f22_admin, document=f22_signed_document)
    document.refresh_from_db()
    assert document.status == SriElectronicDocument.Status.REJECTED
    assert document.last_error_code == "sri_reception_rejected"


def test_non_allowlisted_endpoint_is_blocked(settings, f22_signed_document, f22_admin):
    settings.VINOVA_SRI_TRANSPORT_PROVIDER = "sri_soap"
    settings.VINOVA_SRI_TRANSPORT_ALLOW_LOCAL_SIMULATOR = False
    settings.VINOVA_SRI_RECEPTION_URL = "https://example.com/recepcion"
    with pytest.raises(ValidationError, match="no está permitido"):
        transmit_document_to_sri(actor=f22_admin, document=f22_signed_document)
    f22_signed_document.refresh_from_db()
    assert f22_signed_document.status == SriElectronicDocument.Status.SIGNED
