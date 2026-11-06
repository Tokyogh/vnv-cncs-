"""ES: Persistencia privada de artefactos tributarios SRI.

EN: Private persistence for SRI tax artifacts.

Los artefactos (XML firmado, respuestas SOAP y RIDE) pueden contener datos
personales y tributarios. Se guardan exclusivamente en almacenamiento privado,
con huella SHA-256 y sin exponer rutas públicas.

Artifacts (signed XML, SOAP responses, and RIDE) may contain personal and tax
data. They are stored only in private storage, with a SHA-256 digest and without
public URLs.
"""

from __future__ import annotations

import hashlib

from django.core.files.base import ContentFile
from django.core.exceptions import ValidationError

from apps.sri_integration.models import SriDocumentArtifact, SriElectronicDocument


def store_artifact(
    *,
    document: SriElectronicDocument,
    kind: str,
    content: bytes,
    extension: str,
    content_type: str,
    actor=None,
) -> SriDocumentArtifact:
    """ES: Guarda un artefacto con huella y tamaño verificables.

    EN: Stores an artifact with verifiable digest and size.
    """

    if not isinstance(content, (bytes, bytearray)) or not content:
        raise ValidationError("El artefacto tributario está vacío.")
    payload = bytes(content)
    safe_extension = "".join(char for char in extension.lower() if char.isalnum())[:8] or "bin"
    filename = f"{kind}.{safe_extension}"
    artifact = SriDocumentArtifact(
        document=document,
        kind=kind,
        sha256=hashlib.sha256(payload).hexdigest(),
        size_bytes=len(payload),
        content_type=content_type[:80],
        created_by=actor if getattr(actor, "is_authenticated", False) else None,
    )
    artifact.file.save(filename, ContentFile(payload), save=False)
    artifact.save()
    return artifact


def latest_artifact(
    document: SriElectronicDocument, kind: str
) -> SriDocumentArtifact | None:
    """ES: Devuelve el artefacto más reciente del tipo solicitado.

    EN: Returns the latest artifact of the requested kind.
    """

    return document.artifacts.filter(kind=kind).order_by("-created_at", "-pk").first()


def read_artifact(artifact: SriDocumentArtifact) -> bytes:
    """ES: Lee un artefacto privado sin publicar su ruta.

    EN: Reads a private artifact without disclosing its path.
    """

    with artifact.file.open("rb") as handler:
        return handler.read()
