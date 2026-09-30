import zipfile

from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError

IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
DOCUMENT_EXTENSIONS = {'.pdf', '.doc', '.docx', '.xls', '.xlsx', '.csv', '.p12', '.pfx'}
MODEL_3D_EXTENSIONS = {'.glb', '.gltf', '.usdz'}
VIDEO_EXTENSIONS = {'.mp4', '.webm', '.mov'}

_PROJECT_HEADER = b"PK\x03\x04"
_OLE2_HEADER = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
_ZIP_REQUIRED_NAMES = {
    '.docx': ('word/document.xml',),
    '.xlsx': ('xl/workbook.xml',),
}


def _read_prefix(value, size=4096):
    try:
        value.seek(0)
        data = value.read(size)
        value.seek(0)
    except Exception:
        return b""
    return data or b""


def _check_pdf(value):
    return _read_prefix(value, 5).startswith(b"%PDF-")


def _check_ole2(value):
    return _read_prefix(value, 8) == _OLE2_HEADER


def _check_pkcs12(value):
    data = _read_prefix(value, 4)
    return bool(data) and data[0] == 0x30


def _check_csv(value):
    data = _read_prefix(value)
    if b"\x00" in data:
        return False
    try:
        decoded = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return False
    return bool(decoded.strip())


def _check_jpeg(value):
    return _read_prefix(value, 3) == b"\xff\xd8\xff"


def _check_png(value):
    return _read_prefix(value, 8) == b"\x89PNG\r\n\x1a\n"


def _check_webp(value):
    data = _read_prefix(value, 12)
    return data[:4] == b"RIFF" and data[8:12] == b"WEBP"


def _zip_names(value):
    try:
        value.seek(0)
        with zipfile.ZipFile(value) as archive:
            names = set(archive.namelist())
    except Exception:
        return None
    finally:
        try:
            value.seek(0)
        except Exception:
            pass
    return names


def _check_zip_container(value, required_names=()):
    names = _zip_names(value)
    if names is None:
        return False
    if required_names:
        return all(name in names for name in required_names)
    return True


def _check_usdz(value):
    names = _zip_names(value)
    if not names:
        return False
    return any(name.endswith((".usd", ".usdc", ".usda")) for name in names)


def _check_glb(value):
    return _read_prefix(value, 4) == b"glTF"


def _check_gltf(value):
    data = _read_prefix(value)
    stripped = data.lstrip(b"\xef\xbb\xbf \t\r\n")
    return stripped.startswith(b"{") and b'"asset"' in data


def _check_iso_bmff(value):
    return _read_prefix(value, 12)[4:8] == b"ftyp"


def _check_webm(value):
    return _read_prefix(value, 4) == b"\x1a\x45\xdf\xa3"


_CONTENT_CHECKERS = {
    '.jpg': _check_jpeg,
    '.jpeg': _check_jpeg,
    '.png': _check_png,
    '.webp': _check_webp,
    '.pdf': _check_pdf,
    '.doc': _check_ole2,
    '.xls': _check_ole2,
    '.docx': lambda value: _check_zip_container(value, required_names=_ZIP_REQUIRED_NAMES['.docx']),
    '.xlsx': lambda value: _check_zip_container(value, required_names=_ZIP_REQUIRED_NAMES['.xlsx']),
    '.usdz': _check_usdz,
    '.csv': _check_csv,
    '.p12': _check_pkcs12,
    '.pfx': _check_pkcs12,
    '.glb': _check_glb,
    '.gltf': _check_gltf,
    '.mp4': _check_iso_bmff,
    '.mov': _check_iso_bmff,
    '.webm': _check_webm,
}


def validate_upload_extension(value):
    suffix = Path(value.name).suffix.lower()
    if suffix not in (IMAGE_EXTENSIONS | DOCUMENT_EXTENSIONS | MODEL_3D_EXTENSIONS | VIDEO_EXTENSIONS):
        raise ValidationError(f'Extensión no permitida: {suffix}')
    max_bytes = settings.VINOVA_MAX_UPLOAD_MB * 1024 * 1024
    if value.size is not None and value.size > max_bytes:
        return
    checker = _CONTENT_CHECKERS.get(suffix)
    if checker is not None and not checker(value):
        raise ValidationError(f'El archivo no corresponde al tipo real esperado para la extensión {suffix}')


def validate_upload_size(value):
    max_bytes = settings.VINOVA_MAX_UPLOAD_MB * 1024 * 1024
    if value.size > max_bytes:
        raise ValidationError(f'El archivo supera {settings.VINOVA_MAX_UPLOAD_MB} MB')