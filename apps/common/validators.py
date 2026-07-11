from pathlib import Path
from django.conf import settings
from django.core.exceptions import ValidationError

IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
DOCUMENT_EXTENSIONS = {'.pdf', '.doc', '.docx', '.xls', '.xlsx', '.csv', '.p12', '.pfx'}
MODEL_3D_EXTENSIONS = {'.glb', '.gltf', '.usdz'}
VIDEO_EXTENSIONS = {'.mp4', '.webm', '.mov'}

def validate_upload_extension(value):
    suffix = Path(value.name).suffix.lower()
    if suffix not in (IMAGE_EXTENSIONS | DOCUMENT_EXTENSIONS | MODEL_3D_EXTENSIONS | VIDEO_EXTENSIONS):
        raise ValidationError(f'Extensión no permitida: {suffix}')

def validate_upload_size(value):
    max_bytes = settings.VINOVA_MAX_UPLOAD_MB * 1024 * 1024
    if value.size > max_bytes:
        raise ValidationError(f'El archivo supera {settings.VINOVA_MAX_UPLOAD_MB} MB')
