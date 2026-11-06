"""ES: Firma XAdES-BES local y verificación criptográfica independiente.

EN: Local XAdES-BES signing and independent cryptographic verification.

La firma permanece deshabilitada por defecto y solo opera con un certificado
cargado desde almacenamiento privado. La verificación vuelve a parsear el XML
serializado y comprueba digests y firma sin confiar en el firmador.

Signing stays disabled by default and operates only with a certificate loaded
from private storage. Verification re-parses the serialized XML and checks
digests and signature without trusting the signer.

Limitación conocida / Known limitation:
- El SRI puede exigir algoritmos o una política de firma concretos; la
  validación oficial contra el servicio del SRI sigue siendo un gate externo.
- The SRI may require specific algorithms or a signature policy; official
  validation against the SRI service remains an external gate.
"""

from __future__ import annotations

import base64
import hashlib
from datetime import datetime

from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.serialization import Encoding, pkcs12
from django.core.exceptions import ValidationError
from django.utils import timezone
from lxml import etree

DS_NS = "http://www.w3.org/2000/09/xmldsig#"
XADES_NS = "http://uri.etsi.org/01903/v1.3.2#"
C14N_METHOD = "http://www.w3.org/TR/2001/REC-xml-c14n-20010315"
ENVELOPED_TRANSFORM = f"{DS_NS}enveloped-signature"
SIGNED_PROPERTIES_TYPE = "http://uri.etsi.org/01903#SignedProperties"

_ALGORITHMS = {
    "sha1": (hashes.SHA1(), f"{DS_NS}sha1", f"{DS_NS}rsa-sha1"),
    "sha256": (hashes.SHA256(), f"{DS_NS}sha256", f"{DS_NS}rsa-sha256"),
}


def _parser() -> etree.XMLParser:
    """ES: Parser sin entidades, sin red y sin recuperación.

    EN: Parser without entities, network, or recovery.
    """

    return etree.XMLParser(resolve_entities=False, no_network=True, recover=False, huge_tree=False)


def _canonicalize(element) -> bytes:
    return etree.tostring(element, method="c14n", exclusive=False, with_comments=False)


def _b64_digest(element, algorithm: str) -> str:
    hasher = hashlib.sha1() if algorithm == "sha1" else hashlib.sha256()
    hasher.update(_canonicalize(element))
    return base64.b64encode(hasher.digest()).decode("ascii")


def _b64_digest_bytes(payload: bytes, algorithm: str) -> str:
    hasher = hashlib.sha1() if algorithm == "sha1" else hashlib.sha256()
    hasher.update(payload)
    return base64.b64encode(hasher.digest()).decode("ascii")


def load_pkcs12(certificate_bytes: bytes, password: str | None):
    """ES: Carga clave y certificado PKCS#12 sin exponer la contraseña.

    EN: Loads the PKCS#12 key and certificate without exposing the password.
    """

    if not certificate_bytes:
        raise ValidationError("No hay certificado SRI configurado.")
    password_bytes = password.encode("utf-8") if password else None
    try:
        key, cert, _additional = pkcs12.load_key_and_certificates(certificate_bytes, password_bytes)
    except Exception as exc:  # noqa: BLE001 - boundary must not leak secrets
        raise ValidationError("No fue posible abrir el certificado SRI con la clave indicada.") from exc
    if key is None or cert is None:
        raise ValidationError("El certificado SRI no contiene clave privada y certificado utilizables.")
    if not isinstance(key, rsa.RSAPrivateKey):
        raise ValidationError("El certificado SRI debe usar una clave RSA para XAdES.")
    return key, cert


def _signature_algorithm(algorithm: str):
    normalized = (algorithm or "sha1").lower()
    if normalized not in _ALGORITHMS:
        raise ValidationError("Algoritmo de firma SRI no soportado.")
    return _ALGORITHMS[normalized]


def _certificate_digest(cert: x509.Certificate, algorithm: str) -> str:
    der = cert.public_bytes(Encoding.DER)
    return _b64_digest_bytes(der, algorithm)


def _build_signature_tree(*, access_key: str, cert: x509.Certificate, algorithm: str):
    """ES: Construye el esqueleto XAdES-BES con digests pendientes.

    EN: Builds the XAdES-BES skeleton with pending digests.
    """

    digest_hash, digest_method, signature_method = _signature_algorithm(algorithm)
    signature_id = f"Signature-{access_key}"
    reference_id = f"Reference-{access_key}"
    properties_id = f"SignedProperties-{access_key}"
    signature = etree.Element(f"{{{DS_NS}}}Signature", nsmap={"ds": DS_NS, "etsi": XADES_NS})
    signature.set("Id", signature_id)
    signed_info = etree.SubElement(signature, f"{{{DS_NS}}}SignedInfo")
    etree.SubElement(signed_info, f"{{{DS_NS}}}CanonicalizationMethod", Algorithm=C14N_METHOD)
    etree.SubElement(signed_info, f"{{{DS_NS}}}SignatureMethod", Algorithm=signature_method)
    document_reference = etree.SubElement(
        signed_info, f"{{{DS_NS}}}Reference", Id=reference_id, URI="#comprobante"
    )
    transforms = etree.SubElement(document_reference, f"{{{DS_NS}}}Transforms")
    etree.SubElement(transforms, f"{{{DS_NS}}}Transform", Algorithm=ENVELOPED_TRANSFORM)
    etree.SubElement(transforms, f"{{{DS_NS}}}Transform", Algorithm=C14N_METHOD)
    etree.SubElement(document_reference, f"{{{DS_NS}}}DigestMethod", Algorithm=digest_method)
    document_digest = etree.SubElement(document_reference, f"{{{DS_NS}}}DigestValue")
    properties_reference = etree.SubElement(
        signed_info,
        f"{{{DS_NS}}}Reference",
        URI=f"#{properties_id}",
        Type=SIGNED_PROPERTIES_TYPE,
    )
    etree.SubElement(properties_reference, f"{{{DS_NS}}}DigestMethod", Algorithm=digest_method)
    properties_digest = etree.SubElement(properties_reference, f"{{{DS_NS}}}DigestValue")
    signature_value = etree.SubElement(signature, f"{{{DS_NS}}}SignatureValue")
    key_info = etree.SubElement(signature, f"{{{DS_NS}}}KeyInfo", Id=f"KeyInfo-{access_key}")
    x509_data = etree.SubElement(key_info, f"{{{DS_NS}}}X509Data")
    certificate_element = etree.SubElement(x509_data, f"{{{DS_NS}}}X509Certificate")
    certificate_element.text = base64.b64encode(cert.public_bytes(Encoding.DER)).decode("ascii")
    object_element = etree.SubElement(signature, f"{{{DS_NS}}}Object", Id=f"Object-{access_key}")
    qualifying = etree.SubElement(
        object_element, f"{{{XADES_NS}}}QualifyingProperties", Target=f"#{signature_id}"
    )
    signed_properties = etree.SubElement(
        qualifying, f"{{{XADES_NS}}}SignedProperties", Id=properties_id
    )
    signature_properties = etree.SubElement(
        signed_properties, f"{{{XADES_NS}}}SignedSignatureProperties"
    )
    signing_time = etree.SubElement(signature_properties, f"{{{XADES_NS}}}SigningTime")
    signing_certificate = etree.SubElement(signature_properties, f"{{{XADES_NS}}}SigningCertificate")
    cert_element = etree.SubElement(signing_certificate, f"{{{XADES_NS}}}Cert")
    cert_digest = etree.SubElement(cert_element, f"{{{XADES_NS}}}CertDigest")
    etree.SubElement(cert_digest, f"{{{DS_NS}}}DigestMethod", Algorithm=digest_method)
    cert_digest_value = etree.SubElement(cert_digest, f"{{{DS_NS}}}DigestValue")
    cert_digest_value.text = _certificate_digest(cert, algorithm)
    issuer_serial = etree.SubElement(cert_element, f"{{{XADES_NS}}}IssuerSerial")
    issuer_name = etree.SubElement(issuer_serial, f"{{{DS_NS}}}X509IssuerName")
    issuer_name.text = cert.issuer.rfc4514_string()
    serial_number = etree.SubElement(issuer_serial, f"{{{DS_NS}}}X509SerialNumber")
    serial_number.text = str(cert.serial_number)
    data_object_properties = etree.SubElement(
        signed_properties, f"{{{XADES_NS}}}SignedDataObjectProperties"
    )
    data_object_format = etree.SubElement(
        data_object_properties,
        f"{{{XADES_NS}}}DataObjectFormat",
        ObjectReference=f"#{reference_id}",
    )
    mime_type = etree.SubElement(data_object_format, f"{{{XADES_NS}}}MimeType")
    mime_type.text = "text/xml"
    return {
        "signature": signature,
        "signed_info": signed_info,
        "document_digest": document_digest,
        "properties_digest": properties_digest,
        "signing_time": signing_time,
        "signature_value": signature_value,
        "signed_properties": signed_properties,
        "digest_hash": digest_hash,
        "signature_method": signature_method,
        "certificate": cert,
    }


def sign_xml(
    xml_bytes: bytes,
    *,
    certificate_bytes: bytes,
    password: str | None,
    algorithm: str = "sha1",
    signing_time: datetime | None = None,
) -> bytes:
    """ES: Firma el comprobante y devuelve XML firmado serializado.

    EN: Signs the receipt and returns serialized signed XML.
    """

    if not xml_bytes:
        raise ValidationError("No hay XML SRI para firmar.")
    key, cert = load_pkcs12(certificate_bytes, password)
    root = etree.fromstring(xml_bytes, _parser())
    document_c14n = _canonicalize(root)
    access_key = root.findtext("infoTributaria/claveAcceso") or ""
    if not access_key:
        raise ValidationError("El XML SRI no contiene clave de acceso.")

    parts = _build_signature_tree(access_key=access_key, cert=cert, algorithm=algorithm)
    # ES: La firma se inserta antes de calcular digests para que la
    # canonicalización de SignedProperties use el mismo contexto de namespaces
    # que verá el verificador.
    # EN: The signature is inserted before computing digests so SignedProperties
    # canonicalization uses the same namespace context the verifier will see.
    root.append(parts["signature"])
    parts["document_digest"].text = _b64_digest_bytes(document_c14n, algorithm)
    local_time = signing_time or timezone.localtime(timezone.now())
    parts["signing_time"].text = local_time.isoformat()
    parts["properties_digest"].text = _b64_digest(parts["signed_properties"], algorithm)

    signed_info_c14n = _canonicalize(parts["signed_info"])
    signature_bytes = key.sign(signed_info_c14n, padding.PKCS1v15(), parts["digest_hash"])
    parts["signature_value"].text = base64.b64encode(signature_bytes).decode("ascii")
    return etree.tostring(root, encoding="UTF-8", xml_declaration=True)


def _find(element, namespace: str, local_name: str):
    return element.find(f".//{{{namespace}}}{local_name}")


def verify_xml_signature(xml_bytes: bytes) -> bool:
    """ES: Verificación independiente de digests y firma XAdES.

    EN: Independent verification of XAdES digests and signature.
    """

    parser = _parser()
    root = etree.fromstring(xml_bytes, parser)
    signature = _find(root, DS_NS, "Signature")
    if signature is None:
        raise ValidationError("El XML SRI no contiene firma.")
    signed_info = signature.find(f"{{{DS_NS}}}SignedInfo")
    signature_value = signature.findtext(f"{{{DS_NS}}}SignatureValue")
    key_info = signature.find(f"{{{DS_NS}}}KeyInfo")
    certificate_text = key_info.findtext(f".//{{{DS_NS}}}X509Certificate")
    if signed_info is None or not signature_value or not certificate_text:
        raise ValidationError("La firma SRI está incompleta.")
    try:
        cert = x509.load_der_x509_certificate(base64.b64decode(certificate_text))
    except Exception as exc:  # noqa: BLE001 - normalize invalid certificate
        raise ValidationError("El certificado de la firma no es válido.") from exc

    signature_method = signed_info.find(f"{{{DS_NS}}}SignatureMethod")
    method_uri = signature_method.get("Algorithm") if signature_method is not None else ""
    if method_uri.endswith("rsa-sha1"):
        algorithm, digest_hash = "sha1", hashes.SHA1()
    elif method_uri.endswith("rsa-sha256"):
        algorithm, digest_hash = "sha256", hashes.SHA256()
    else:
        raise ValidationError("Método de firma SRI no soportado.")

    root_without_signature = etree.fromstring(xml_bytes, parser)
    detached_signature = _find(root_without_signature, DS_NS, "Signature")
    detached_signature.getparent().remove(detached_signature)

    references = signed_info.findall(f"{{{DS_NS}}}Reference")
    document_reference = next((item for item in references if item.get("URI") == "#comprobante"), None)
    properties_reference = next(
        (item for item in references if item.get("Type") == SIGNED_PROPERTIES_TYPE), None
    )
    if document_reference is None or properties_reference is None:
        raise ValidationError("La firma SRI no referencia el comprobante y sus propiedades.")

    expected_document_digest = document_reference.findtext(f"{{{DS_NS}}}DigestValue")
    if expected_document_digest != _b64_digest_bytes(_canonicalize(root_without_signature), algorithm):
        raise ValidationError("El digest del comprobante no coincide; el XML pudo ser alterado.")

    signed_properties = _find(signature, XADES_NS, "SignedProperties")
    if signed_properties is None:
        raise ValidationError("La firma SRI no contiene propiedades firmadas.")
    expected_properties_digest = properties_reference.findtext(f"{{{DS_NS}}}DigestValue")
    if expected_properties_digest != _b64_digest(signed_properties, algorithm):
        raise ValidationError("El digest de las propiedades firmadas no coincide.")

    try:
        cert.public_key().verify(
            base64.b64decode(signature_value),
            _canonicalize(signed_info),
            padding.PKCS1v15(),
            digest_hash,
        )
    except Exception as exc:  # noqa: BLE001 - verification failure is normalized
        raise ValidationError("La firma criptográfica del comprobante no es válida.") from exc
    return True
