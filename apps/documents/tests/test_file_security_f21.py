"""ES: Contratos F21 para el motor ClamAV real y sus errores.

EN: F21 contracts for the real ClamAV engine and its errors.
"""

from __future__ import annotations

import os

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings

from apps.documents import security as file_security
from apps.documents.models import FileSecurityInspection


def _fake_clamd(monkeypatch, response: bytes):
    sent = []

    class FakeConnection:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def sendall(self, chunk):
            sent.append(chunk)

        def recv(self, _size):
            return response

    monkeypatch.setattr(file_security.socket, "create_connection", lambda *_args, **_kwargs: FakeConnection())
    return sent


def test_clamav_stream_limit_is_a_closed_non_transient_error(monkeypatch):
    _fake_clamd(monkeypatch, b"stream: INSTREAM size limit exceeded. ERROR\0")
    upload = SimpleUploadedFile("large.pdf", b"%PDF-1.4\nqa\n%%EOF", content_type="application/pdf")

    result = file_security._clamav_scan(upload)

    assert result.status == FileSecurityInspection.StageStatus.ERROR
    assert result.error_code == "scanner_stream_limit_exceeded"
    assert result.transient is False


@pytest.mark.skipif(
    os.getenv("VINOVA_F21_CLAMAV_INTEGRATION") != "1",
    reason="requiere daemon ClamAV F21 en loopback",
)
@override_settings(VINOVA_CLAMAV_HOST="127.0.0.1", VINOVA_CLAMAV_PORT=3310, VINOVA_CLAMAV_TIMEOUT=30)
def test_live_clamav_accepts_clean_and_detects_eicar_pattern():
    clean = SimpleUploadedFile("clean.txt", b"VINOVA F21 clean synthetic file", content_type="text/plain")
    # ES: Patrón de prueba EICAR ensamblado en memoria; no es malware real.
    # EN: EICAR test pattern assembled in memory; it is not real malware.
    eicar = b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$" + b"EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"
    test_pattern = SimpleUploadedFile("eicar.txt", eicar, content_type="text/plain")

    clean_result = file_security._clamav_scan(clean)
    detected_result = file_security._clamav_scan(test_pattern)

    assert clean_result.status == FileSecurityInspection.StageStatus.CLEAN
    assert detected_result.status == FileSecurityInspection.StageStatus.INFECTED
    assert "Eicar" in detected_result.signature
