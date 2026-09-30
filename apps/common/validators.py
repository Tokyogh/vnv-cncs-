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
    '.docx': ('[Content_Types].xml', 'word/document.xml'),
    '.xlsx': ('[Content_Types].xml', 'xl/workbook.xml'),
}

_PKCS7_DATA_OID = b"\x2a\x86\x48\x86\xf7\x0d\x01\x07\x01"
_MP4_BRANDS = {
    b"avc1",
    b"dash",
    b"iso2",
    b"iso3",
    b"iso4",
    b"iso5",
    b"iso6",
    b"isom",
    b"M4V ",
    b"mp41",
    b"mp42",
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
    try:
        value.seek(0)
        data = value.read()
        value.seek(0)
    except Exception:
        return False

    def read_tlv(offset):
        if offset + 2 > len(data):
            raise ValueError
        tag = data[offset]
        first_length = data[offset + 1]
        cursor = offset + 2
        if first_length & 0x80:
            length_bytes = first_length & 0x7F
            if length_bytes == 0 or length_bytes > 4 or cursor + length_bytes > len(data):
                raise ValueError
            length = int.from_bytes(data[cursor : cursor + length_bytes], "big")
            cursor += length_bytes
        else:
            length = first_length
        end = cursor + length
        if end > len(data):
            raise ValueError
        return tag, cursor, end

    try:
        tag, pfx_start, pfx_end = read_tlv(0)
        if tag != 0x30 or pfx_end != len(data):
            return False

        tag, version_start, version_end = read_tlv(pfx_start)
        if tag != 0x02 or data[version_start:version_end] != b"\x03":
            return False

        tag, auth_start, auth_end = read_tlv(version_end)
        if tag != 0x30:
            return False
        tag, oid_start, oid_end = read_tlv(auth_start)
        if tag != 0x06 or data[oid_start:oid_end] != _PKCS7_DATA_OID:
            return False
        tag, explicit_start, explicit_end = read_tlv(oid_end)
        if tag != 0xA0 or explicit_end != auth_end:
            return False
        tag, payload_start, payload_end = read_tlv(explicit_start)
        if tag != 0x04 or payload_start == payload_end or payload_end != explicit_end:
            return False

        cursor = auth_end
        if cursor < pfx_end:
            tag, _, cursor = read_tlv(cursor)
            if tag != 0x30:
                return False
        return cursor == pfx_end
    except (ValueError, IndexError):
        return False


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


def _check_iso_bmff(value, allowed_brands):
    data = _read_prefix(value, 512)
    if len(data) < 16 or data[4:8] != b"ftyp":
        return False
    box_size = int.from_bytes(data[:4], "big")
    if box_size < 16 or box_size > len(data):
        return False
    brands = {data[8:12]}
    brands.update(data[offset : offset + 4] for offset in range(16, box_size, 4))
    return bool(brands & allowed_brands)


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
    '.mp4': lambda value: _check_iso_bmff(value, _MP4_BRANDS),
    '.mov': lambda value: _check_iso_bmff(value, {b"qt  "}),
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
