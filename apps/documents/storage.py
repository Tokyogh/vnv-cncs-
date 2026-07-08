from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.utils.deconstruct import deconstructible


@deconstructible
class PrivateMediaStorage(FileSystemStorage):
    """Storage local privado para documentos sensibles.

    En desarrollo guarda archivos dentro de PRIVATE_STORAGE_ROOT. No expone base_url,
    así que los documentos solo se entregan por vistas protegidas con permisos.
    En producción este backend puede reemplazarse por S3/R2/GCS manteniendo el
    contrato de rutas protegidas.
    """

    def __init__(self, location=None, base_url=None):
        super().__init__(location=location or settings.PRIVATE_STORAGE_ROOT, base_url=base_url)
