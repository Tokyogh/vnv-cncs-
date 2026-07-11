from __future__ import annotations

import csv
import hashlib
import io
import unicodedata
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify
from openpyxl import Workbook, load_workbook
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Protection, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

from apps.audit.services import audit_log
from apps.branches.models import Branch
from apps.customers.models import Customer
from apps.imports.models import ImportBatch, ImportRow
from apps.inventory.models import BranchStock, InventoryCategory, InventoryItem, StockMovement
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleCommercialHighlight, VehicleModel, VehiclePartSpecification

MAX_PREVIEW_ROWS = 20
MIN_VEHICLE_YEAR = 1886
MAX_VEHICLE_YEAR_OFFSET = 2

VEHICLE_REQUIRED_HEADERS = {"marca", "modelo", "año"}

HEADER_ALIASES = {
    "año": "year",
    "ano": "year",
    "anio": "year",
    "year": "year",
    "marca": "brand",
    "brand": "brand",
    "modelo": "model",
    "model": "model",
    "version": "version",
    "versión": "version",
    "vin": "vin",
    "chasis": "vin",
    "numero_chasis": "vin",
    "codigo_interno": "internal_code",
    "codigo_catalogo": "internal_code",
    "referencia_vehiculo": "internal_code",
    "placa": "plate",
    "plate": "plate",
    "color": "color",
    "kilometraje": "mileage",
    "km": "mileage",
    "precio": "price",
    "price": "price",
    "estado": "status",
    "status": "status",
    "descripcion": "description",
    "descripción": "description",
    "resumen": "short_description",
    "descripcion_corta": "short_description",
    "descripcion_publica": "description",
    "descripcion_comercial": "description",
    "publicar_en_catalogo": "publish_catalog",
    "publicado": "publish_catalog",
    "destacado": "is_featured",
    "destacado_catalogo": "is_featured",
    "motor": "engine",
    "transmision": "transmission",
    "transmisión": "transmission",
    "seguridad": "safety",
    "interior": "interior",
    "tecnologia": "technology",
    "tecnología": "technology",
    "suspension": "suspension",
    "suspensión": "suspension",
    "exterior": "exterior",
    "capacidad": "capacity",
    "capacidad_carga": "cargo",
    "garantia": "warranty",
    "garantía": "warranty",
    "consumo": "consumption",
    "etiquetas": "tags",
    "sucursal": "branch",
    "sucursal_codigo": "branch_code",
    "codigo_sucursal": "branch_code",
    "branch": "branch",
    "branch_code": "branch_code",
    "tipo": "customer_type",
    "tipo_cliente": "customer_type",
    "identificacion_tipo": "identification_type",
    "tipo_identificacion": "identification_type",
    "identificacion": "identification_number",
    "cedula": "identification_number",
    "cédula": "identification_number",
    "ruc": "identification_number",
    "pasaporte": "identification_number",
    "nombres": "first_name",
    "nombre": "first_name",
    "first_name": "first_name",
    "apellidos": "last_name",
    "apellido": "last_name",
    "last_name": "last_name",
    "razon_social": "business_name",
    "razón_social": "business_name",
    "empresa": "business_name",
    "email": "email",
    "correo": "email",
    "telefono": "phone",
    "teléfono": "phone",
    "phone": "phone",
    "whatsapp": "whatsapp",
    "direccion": "address",
    "dirección": "address",
    "ciudad": "city",
    "city": "city",
    "provincia": "province",
    "province": "province",
    "fuente": "source",
    "origen": "source",
    "sku": "sku",
    "articulo": "name",
    "artículo": "name",
    "producto": "name",
    "nombre_articulo": "name",
    "categoria": "category",
    "categoría": "category",
    "tipo_articulo": "item_type",
    "tipo_producto": "item_type",
    "unidad": "unit",
    "unit": "unit",
    "costo": "cost",
    "cost": "cost",
    "publico": "is_public",
    "público": "is_public",
    "is_public": "is_public",
    "controla_stock": "track_stock",
    "track_stock": "track_stock",
    "cantidad": "quantity",
    "stock": "quantity",
    "stock_minimo": "minimum_stock",
    "stock_mínimo": "minimum_stock",
    "minimum_stock": "minimum_stock",
    "ubicacion": "location_code",
    "ubicación": "location_code",
    "location": "location_code",
    "referencia": "reference",
    "reference": "reference",
}

VEHICLE_STATUS_MAP = {
    "disponible": Vehicle.Status.AVAILABLE,
    "available": Vehicle.Status.AVAILABLE,
    "reservado": Vehicle.Status.RESERVED,
    "reserved": Vehicle.Status.RESERVED,
    "vendido": Vehicle.Status.SOLD,
    "sold": Vehicle.Status.SOLD,
    "mantenimiento": Vehicle.Status.MAINTENANCE,
    "en mantenimiento": Vehicle.Status.MAINTENANCE,
    "oculto": Vehicle.Status.HIDDEN,
    "hidden": Vehicle.Status.HIDDEN,
    "archivado": Vehicle.Status.ARCHIVED,
    "archived": Vehicle.Status.ARCHIVED,
}

CUSTOMER_TYPE_MAP = {
    "natural": Customer.CustomerType.NATURAL,
    "persona natural": Customer.CustomerType.NATURAL,
    "empresa": Customer.CustomerType.COMPANY,
    "company": Customer.CustomerType.COMPANY,
    "juridica": Customer.CustomerType.COMPANY,
    "jurídica": Customer.CustomerType.COMPANY,
}

IDENTIFICATION_MAP = {
    "cedula": Customer.IdentificationType.CEDULA,
    "cédula": Customer.IdentificationType.CEDULA,
    "ruc": Customer.IdentificationType.RUC,
    "pasaporte": Customer.IdentificationType.PASSPORT,
    "passport": Customer.IdentificationType.PASSPORT,
    "otro": Customer.IdentificationType.OTHER,
}

CUSTOMER_STATUS_MAP = {
    "prospecto": Customer.Status.PROSPECT,
    "prospect": Customer.Status.PROSPECT,
    "activo": Customer.Status.ACTIVE,
    "active": Customer.Status.ACTIVE,
    "vip": Customer.Status.VIP,
    "inactivo": Customer.Status.INACTIVE,
    "inactive": Customer.Status.INACTIVE,
    "archivado": Customer.Status.ARCHIVED,
    "archived": Customer.Status.ARCHIVED,
}

ITEM_TYPE_MAP = {
    "aceite": InventoryItem.ItemType.OIL,
    "oil": InventoryItem.ItemType.OIL,
    "filtro": InventoryItem.ItemType.FILTER,
    "filter": InventoryItem.ItemType.FILTER,
    "repuesto": InventoryItem.ItemType.SPARE_PART,
    "spare_part": InventoryItem.ItemType.SPARE_PART,
    "accesorio": InventoryItem.ItemType.ACCESSORY,
    "accessory": InventoryItem.ItemType.ACCESSORY,
    "servicio": InventoryItem.ItemType.SERVICE,
    "service": InventoryItem.ItemType.SERVICE,
    "mantenimiento": InventoryItem.ItemType.MAINTENANCE,
    "maintenance": InventoryItem.ItemType.MAINTENANCE,
    "otro": InventoryItem.ItemType.OTHER,
    "other": InventoryItem.ItemType.OTHER,
}

ITEM_STATUS_MAP = {
    "activo": InventoryItem.Status.ACTIVE,
    "active": InventoryItem.Status.ACTIVE,
    "inactivo": InventoryItem.Status.INACTIVE,
    "inactive": InventoryItem.Status.INACTIVE,
    "archivado": InventoryItem.Status.ARCHIVED,
    "archived": InventoryItem.Status.ARCHIVED,
}


def normalize_key(value: Any) -> str:
    value = str(value or "").strip().lower().replace(" ", "_").replace("-", "_")
    value = "".join(ch for ch in unicodedata.normalize("NFD", value) if unicodedata.category(ch) != "Mn")
    return HEADER_ALIASES.get(value, value)


def clean_cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    return str(value).strip()


def to_decimal(value: Any, default: Decimal | None = None) -> Decimal | None:
    raw = clean_cell(value).replace("$", "").replace(",", "")
    if raw == "":
        return default
    try:
        return Decimal(raw)
    except (InvalidOperation, ValueError):
        raise ValidationError(f"Valor decimal inválido: {value}")


def to_int(value: Any, default: int | None = None) -> int | None:
    raw = clean_cell(value)
    if raw == "":
        return default
    try:
        return int(float(raw))
    except (TypeError, ValueError):
        raise ValidationError(f"Valor entero inválido: {value}")


def to_bool(value: Any, default: bool = False) -> bool:
    raw = clean_cell(value).lower()
    if raw == "":
        return default
    return raw in {"1", "si", "sí", "true", "yes", "y", "publico", "público", "activo"}


def to_bool_strict(value: Any, *, default: bool = False, field_label: str = "valor") -> bool:
    raw = clean_cell(value).lower()
    if raw == "":
        return default
    truthy = {"1", "si", "sí", "true", "yes", "y", "publico", "público", "activo"}
    falsy = {"0", "no", "false", "n", "inactivo", "privado"}
    if raw in truthy:
        return True
    if raw in falsy:
        return False
    raise ValidationError(f"{field_label}: usa únicamente sí o no.")


def calculate_file_hash(file_obj) -> str:
    digest = hashlib.sha256()
    if hasattr(file_obj, "seek"):
        file_obj.seek(0)
    for chunk in file_obj.chunks():
        digest.update(chunk)
    if hasattr(file_obj, "seek"):
        file_obj.seek(0)
    return digest.hexdigest()


def create_import_batch(*, actor, import_type: str, uploaded_file, notes: str = "", default_branch=None, require_vehicle_branch: bool = False) -> ImportBatch:
    batch = ImportBatch.objects.create(
        import_type=import_type,
        original_file=uploaded_file,
        original_filename=getattr(uploaded_file, "name", "importacion"),
        file_hash=calculate_file_hash(uploaded_file),
        file_size=getattr(uploaded_file, "size", 0) or 0,
        uploaded_by=actor if getattr(actor, "is_authenticated", False) else None,
        default_branch=default_branch,
        require_vehicle_branch=bool(require_vehicle_branch),
        notes=notes,
    )
    audit_log(user=actor, action="imports.batch.upload", target=batch, after={"import_type": import_type, "file_name": batch.original_filename, "file_hash": batch.file_hash, "default_branch": getattr(default_branch, "pk", None), "require_vehicle_branch": bool(require_vehicle_branch)})
    validate_import_batch(batch=batch, actor=actor)
    return batch


def read_import_rows(batch: ImportBatch) -> list[dict[str, str]]:
    suffix = Path(batch.original_file.name).suffix.lower()
    if hasattr(batch.original_file, "seek"):
        batch.original_file.seek(0)
    if suffix == ".csv":
        raw = batch.original_file.read()
        if isinstance(raw, str):
            text = raw
        else:
            text = raw.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        return [_normalize_row(row) for row in reader]
    if suffix == ".xlsx":
        workbook = load_workbook(batch.original_file, read_only=True, data_only=True)
        sheet = workbook.active
        rows = list(sheet.iter_rows(values_only=True))
        if not rows:
            return []
        headers = [normalize_key(cell) for cell in rows[0]]
        result = []
        for values in rows[1:]:
            if not any(clean_cell(v) for v in values):
                continue
            row = {headers[idx]: clean_cell(value) for idx, value in enumerate(values) if idx < len(headers) and headers[idx]}
            result.append(row)
        return result
    raise ValidationError("Solo se permiten archivos CSV o Excel .xlsx para importaciones masivas.")


def _normalize_row(row: dict[str, Any]) -> dict[str, str]:
    return {normalize_key(key): clean_cell(value) for key, value in row.items() if normalize_key(key)}


def _find_branch(payload: dict[str, str], default_branch: Branch | None = None) -> Branch | None:
    code = payload.get("branch_code", "")
    name = payload.get("branch", "")
    qs = Branch.objects.filter(is_active=True)
    if code:
        branch = qs.filter(code__iexact=code).first()
        if branch:
            return branch
    if name:
        branch = qs.filter(name__iexact=name).first()
        if branch:
            return branch
    return default_branch


def _vehicle_part_specs_from_payload(payload: dict[str, str]) -> dict[str, dict[str, str]]:
    mapping = {
        "engine": VehiclePartSpecification.PartCode.ENGINE,
        "transmission": VehiclePartSpecification.PartCode.TRANSMISSION,
        "safety": VehiclePartSpecification.PartCode.SAFETY,
        "interior": VehiclePartSpecification.PartCode.INTERIOR,
        "technology": VehiclePartSpecification.PartCode.TECHNOLOGY,
        "suspension": VehiclePartSpecification.PartCode.SUSPENSION,
        "exterior": VehiclePartSpecification.PartCode.EXTERIOR,
        "cargo": VehiclePartSpecification.PartCode.CARGO,
        "capacity": VehiclePartSpecification.PartCode.CARGO,
    }
    result: dict[str, dict[str, str]] = {}
    for key, part_code in mapping.items():
        value = payload.get(key, "")
        if value:
            result[part_code] = {"title": dict(VehiclePartSpecification.PartCode.choices).get(part_code, key.title()), "description": value}
    return result


def _vehicle_highlights_from_payload(payload: dict[str, str]) -> list[dict[str, str]]:
    candidates = [
        ("Garantía", payload.get("warranty", "")),
        ("Consumo", payload.get("consumption", "")),
        ("Capacidad", payload.get("capacity", "")),
        ("Etiquetas", payload.get("tags", "")),
    ]
    return [{"title": title, "value": value} for title, value in candidates if value]


def _normalize_vehicle(payload: dict[str, str], *, batch: ImportBatch | None = None) -> tuple[dict[str, Any], list[str]]:
    errors = []
    brand = payload.get("brand", "")
    model = payload.get("model", "")
    vin = payload.get("vin", "").strip().upper() or None
    internal_code = payload.get("internal_code", "").strip().upper()
    year = None
    if not brand:
        errors.append("La marca es obligatoria.")
    if not model:
        errors.append("El modelo es obligatorio.")
    if vin and len(vin) > 40:
        errors.append("El VIN no puede superar 40 caracteres.")
    elif vin and Vehicle.objects.filter(vin__iexact=vin, is_deleted=True).exists():
        errors.append("El VIN pertenece a un vehículo eliminado. Debe restaurarse o revisarse manualmente antes de importar.")
    if internal_code and len(internal_code) > 80:
        errors.append("El código interno no puede superar 80 caracteres.")
    elif internal_code and Vehicle.objects.filter(internal_code__iexact=internal_code, is_deleted=True).exists():
        errors.append("El código interno pertenece a un vehículo eliminado. Debe restaurarse o revisarse manualmente.")
    elif internal_code and not Vehicle.objects.filter(internal_code__iexact=internal_code, is_deleted=False).exists():
        errors.append("El código interno indicado no existe. Para un vehículo nuevo déjalo vacío y Vinova Pro lo generará automáticamente.")
    if len(brand) > 120:
        errors.append("La marca no puede superar 120 caracteres.")
    if len(model) > 120:
        errors.append("El modelo no puede superar 120 caracteres.")
    try:
        year = to_int(payload.get("year"))
        if not year:
            errors.append("El año es obligatorio.")
        elif year < MIN_VEHICLE_YEAR or year > timezone.now().year + MAX_VEHICLE_YEAR_OFFSET:
            errors.append(
                f"El año debe estar entre {MIN_VEHICLE_YEAR} y {timezone.now().year + MAX_VEHICLE_YEAR_OFFSET}."
            )
    except ValidationError as exc:
        errors.append(str(exc))
    try:
        price = to_decimal(payload.get("price"), None)
        if price is not None and price < 0:
            errors.append("El precio no puede ser negativo.")
    except ValidationError as exc:
        price = None
        errors.append(str(exc))
    try:
        mileage = to_int(payload.get("mileage"), 0) or 0
        if mileage < 0:
            errors.append("El kilometraje no puede ser negativo.")
    except ValidationError as exc:
        mileage = 0
        errors.append(str(exc))
    default_branch = getattr(batch, "default_branch", None)
    branch = _find_branch(payload, default_branch=default_branch)
    branch_was_requested = bool(payload.get("branch") or payload.get("branch_code"))
    if branch_was_requested and not branch:
        errors.append("No se encontró la sucursal indicada.")
    if getattr(batch, "require_vehicle_branch", False) and not branch:
        errors.append("La sucursal es obligatoria para esta importación de vehículos. Indícala por fila o selecciona una sucursal por defecto.")
    status_raw = payload.get("status", "disponible").lower()
    status = VEHICLE_STATUS_MAP.get(status_raw)
    if status is None:
        status = Vehicle.Status.AVAILABLE
        errors.append("Estado no reconocido. Usa Disponible, Reservado, Vendido, En mantenimiento, Oculto o Archivado.")
    try:
        publish_catalog = to_bool_strict(
            payload.get("publish_catalog"),
            default=status == Vehicle.Status.AVAILABLE,
            field_label="Publicar en catálogo",
        )
    except ValidationError as exc:
        publish_catalog = False
        errors.append(str(exc))
    try:
        is_featured = to_bool_strict(
            payload.get("is_featured"),
            default=False,
            field_label="Destacado",
        )
    except ValidationError as exc:
        is_featured = False
        errors.append(str(exc))
    if publish_catalog and status != Vehicle.Status.AVAILABLE:
        errors.append("Solo los vehículos con estado Disponible pueden publicarse en el catálogo.")
    if publish_catalog and not payload.get("status"):
        status = Vehicle.Status.AVAILABLE
    normalized = {
        "brand": brand,
        "model": model,
        "year": year,
        "version": payload.get("version", ""),
        "internal_code": internal_code,
        "vin": vin,
        "plate": payload.get("plate", "").upper(),
        "color": payload.get("color", ""),
        "mileage": mileage,
        "price": str(price) if price is not None else None,
        "status": status,
        "branch_id": branch.pk if branch else None,
        "branch_source": "archivo" if branch_was_requested else ("sucursal_por_defecto" if branch else "sin_sucursal"),
        "short_description": payload.get("short_description", ""),
        "description": payload.get("description", ""),
        "is_featured": is_featured,
        "publish_catalog": publish_catalog,
        "part_specs": _vehicle_part_specs_from_payload(payload),
        "highlights": _vehicle_highlights_from_payload(payload),
    }
    return normalized, errors


def _normalize_customer(payload: dict[str, str], *, batch: ImportBatch | None = None) -> tuple[dict[str, Any], list[str]]:
    errors = []
    customer_type = CUSTOMER_TYPE_MAP.get(payload.get("customer_type", "natural").lower(), Customer.CustomerType.NATURAL)
    identification_type = IDENTIFICATION_MAP.get(payload.get("identification_type", "").lower(), "")
    status = CUSTOMER_STATUS_MAP.get(payload.get("status", "prospecto").lower(), Customer.Status.PROSPECT)
    identification_number = payload.get("identification_number", "")
    first_name = payload.get("first_name", "")
    last_name = payload.get("last_name", "")
    business_name = payload.get("business_name", "")
    if customer_type == Customer.CustomerType.COMPANY and not (business_name or identification_number):
        errors.append("Para empresa se requiere razón social o identificación.")
    if customer_type == Customer.CustomerType.NATURAL and not (first_name or last_name or identification_number):
        errors.append("Para persona natural se requiere nombre/apellido o identificación.")
    normalized = {
        "customer_type": customer_type,
        "identification_type": identification_type,
        "identification_number": identification_number or None,
        "first_name": first_name,
        "last_name": last_name,
        "business_name": business_name,
        "email": payload.get("email", ""),
        "phone": payload.get("phone", ""),
        "whatsapp": payload.get("whatsapp", ""),
        "address": payload.get("address", ""),
        "city": payload.get("city", ""),
        "province": payload.get("province", ""),
        "source": payload.get("source", "importacion"),
        "status": status,
    }
    return normalized, errors


def _normalize_inventory(payload: dict[str, str], *, batch: ImportBatch | None = None) -> tuple[dict[str, Any], list[str]]:
    errors = []
    sku = payload.get("sku", "").upper()
    name = payload.get("name", "") or payload.get("first_name", "")
    if not sku:
        errors.append("El SKU es obligatorio.")
    if not name:
        errors.append("El nombre del artículo es obligatorio.")
    try:
        price = to_decimal(payload.get("price"), Decimal("0.00")) or Decimal("0.00")
        cost = to_decimal(payload.get("cost"), None)
    except ValidationError as exc:
        price, cost = Decimal("0.00"), None
        errors.append(str(exc))
    item_type = ITEM_TYPE_MAP.get(payload.get("item_type", "repuesto").lower(), InventoryItem.ItemType.SPARE_PART)
    status = ITEM_STATUS_MAP.get(payload.get("status", "activo").lower(), InventoryItem.Status.ACTIVE)
    normalized = {
        "sku": sku,
        "name": name,
        "category": payload.get("category", ""),
        "item_type": item_type,
        "description": payload.get("description", ""),
        "unit": payload.get("unit", "unidad") or "unidad",
        "price": str(price),
        "cost": str(cost) if cost is not None else None,
        "status": status,
        "is_public": to_bool(payload.get("is_public"), False),
        "track_stock": to_bool(payload.get("track_stock"), True),
    }
    return normalized, errors


def _normalize_stock(payload: dict[str, str], *, batch: ImportBatch | None = None) -> tuple[dict[str, Any], list[str]]:
    errors = []
    sku = payload.get("sku", "").upper()
    branch = _find_branch(payload, default_branch=getattr(batch, "default_branch", None))
    if not sku:
        errors.append("El SKU es obligatorio.")
    if not branch:
        errors.append("La sucursal es obligatoria y debe existir.")
    if sku and not InventoryItem.objects.filter(sku__iexact=sku).exists():
        errors.append("No existe un artículo con ese SKU.")
    try:
        quantity = to_decimal(payload.get("quantity"), None)
        if quantity is None or quantity < 0:
            errors.append("La cantidad debe ser mayor o igual a cero.")
    except ValidationError as exc:
        quantity = Decimal("0.00")
        errors.append(str(exc))
    try:
        minimum_stock = to_decimal(payload.get("minimum_stock"), Decimal("0.00")) or Decimal("0.00")
    except ValidationError as exc:
        minimum_stock = Decimal("0.00")
        errors.append(str(exc))
    normalized = {
        "sku": sku,
        "branch_id": branch.pk if branch else None,
        "quantity": str(quantity or Decimal("0.00")),
        "minimum_stock": str(minimum_stock),
        "location_code": payload.get("location_code", ""),
        "reference": payload.get("reference", "Importación masiva"),
    }
    return normalized, errors


NORMALIZERS = {
    ImportBatch.ImportType.VEHICLES: _normalize_vehicle,
    ImportBatch.ImportType.CUSTOMERS: _normalize_customer,
    ImportBatch.ImportType.INVENTORY: _normalize_inventory,
    ImportBatch.ImportType.STOCK: _normalize_stock,
}


@transaction.atomic
def validate_import_batch(*, batch: ImportBatch, actor=None) -> ImportBatch:
    rows = read_import_rows(batch)
    batch.rows.all().delete()
    normalizer = NORMALIZERS[batch.import_type]
    invalid = 0
    valid = 0
    errors: list[dict[str, Any]] = []
    preview: list[dict[str, Any]] = []

    normalized_rows: list[dict[str, Any]] = []
    for index, payload in enumerate(rows, start=2):  # 1 = header
        normalized, row_errors = normalizer(payload, batch=batch)
        normalized_rows.append(
            {
                "index": index,
                "payload": payload,
                "normalized": normalized,
                "errors": list(row_errors),
            }
        )

    if batch.import_type == ImportBatch.ImportType.VEHICLES:
        for field_name, label in (("vin", "VIN"), ("internal_code", "código interno")):
            grouped: dict[str, list[dict[str, Any]]] = {}
            for item in normalized_rows:
                value = (item["normalized"].get(field_name) or "").strip().upper()
                if value:
                    grouped.setdefault(value, []).append(item)
            for value, duplicated in grouped.items():
                if len(duplicated) > 1:
                    row_numbers = ", ".join(str(item["index"]) for item in duplicated)
                    message = f"{label.upper() if label == 'VIN' else label.capitalize()} duplicado dentro del archivo ({value}) en las filas {row_numbers}. Debe aparecer una sola vez."
                    for item in duplicated:
                        item["errors"].append(message)

    for item in normalized_rows:
        index = item["index"]
        payload = item["payload"]
        normalized = item["normalized"]
        row_errors = item["errors"]
        status = ImportRow.RowStatus.INVALID if row_errors else ImportRow.RowStatus.VALID
        if row_errors:
            invalid += 1
            errors.append({"row": index, "errors": row_errors})
        else:
            valid += 1
        ImportRow.objects.create(
            batch=batch,
            row_number=index,
            status=status,
            payload=payload,
            normalized_payload=normalized,
            errors=row_errors,
        )
        if len(preview) < MAX_PREVIEW_ROWS:
            preview.append(
                {
                    "row": index,
                    "status": status,
                    "payload": payload,
                    "normalized": normalized,
                    "errors": row_errors,
                }
            )

    if not rows:
        invalid = 1
        errors = [{"row": "archivo", "errors": ["El archivo no contiene filas de datos para importar."]}]

    batch.total_rows = len(rows)
    batch.valid_rows = valid
    batch.invalid_rows = invalid
    batch.error_count = invalid
    batch.preview_rows = preview
    batch.errors = errors[:100]
    batch.status = ImportBatch.Status.VALIDATED if invalid == 0 and valid > 0 else ImportBatch.Status.FAILED
    batch.validated_at = timezone.now()
    batch.save(
        update_fields=[
            "total_rows",
            "valid_rows",
            "invalid_rows",
            "error_count",
            "preview_rows",
            "errors",
            "status",
            "validated_at",
            "updated_at",
        ]
    )
    audit_log(
        user=actor,
        action="imports.batch.validate",
        target=batch,
        after={"rows": batch.total_rows, "valid": valid, "invalid": invalid},
    )
    return batch


def _vehicle_slug(*, brand: VehicleBrand, model: VehicleModel, year: int, version: str, reference: str = "") -> str:
    base = slugify(f"{year}-{brand.name}-{model.name}-{version or reference or 'vehiculo'}")[:150] or "vehiculo"
    candidate = base
    counter = 2
    while Vehicle.objects.filter(public_slug=candidate).exists():
        suffix = f"-{counter}"
        candidate = f"{base[:180-len(suffix)]}{suffix}"
        counter += 1
    return candidate


def _get_or_create_vehicle_brand(name: str) -> VehicleBrand:
    brand = VehicleBrand.objects.filter(name__iexact=name).first()
    if brand:
        if not brand.is_active:
            brand.is_active = True
            brand.save(update_fields=["is_active", "updated_at"])
        return brand
    return VehicleBrand.objects.create(name=name, is_active=True)


def _get_or_create_vehicle_model(*, brand: VehicleBrand, name: str) -> VehicleModel:
    model = VehicleModel.objects.filter(brand=brand, name__iexact=name).first()
    if model:
        if not model.is_active:
            model.is_active = True
            model.save(update_fields=["is_active", "updated_at"])
        return model
    return VehicleModel.objects.create(brand=brand, name=name, is_active=True)


def _import_vehicle_snapshot(vehicle: Vehicle) -> dict[str, Any]:
    return {
        "brand": vehicle.brand_id,
        "model": vehicle.model_id,
        "branch": vehicle.branch_id,
        "year": vehicle.year,
        "version": vehicle.version,
        "internal_code": vehicle.internal_code,
        "vin": vehicle.vin,
        "plate": vehicle.plate,
        "color": vehicle.color,
        "mileage": vehicle.mileage,
        "price": str(vehicle.price) if vehicle.price is not None else None,
        "status": vehicle.status,
        "is_featured": vehicle.is_featured,
        "published_at": vehicle.published_at.isoformat() if vehicle.published_at else None,
    }


def _sync_vehicle_catalog_details(vehicle: Vehicle, data: dict[str, Any]) -> None:
    """Actualiza datos comerciales importados sin tocar multimedia.

    Las fotos, videos, modelo 3D, manuales y galerías se administran desde la
    ficha del vehículo. La importación solo llena datos estructurados del
    catálogo para que las cards/fichas públicas se alimenten desde la BD.
    """
    for order, (part_code, detail) in enumerate((data.get("part_specs") or {}).items(), start=1):
        spec = vehicle.part_specs.filter(part_code=part_code, title=detail.get("title") or dict(VehiclePartSpecification.PartCode.choices).get(part_code, "Especificación")).first()
        defaults = {
            "summary": (detail.get("description") or "")[:220],
            "description": detail.get("description") or "",
            "order": order,
        }
        if spec:
            for field, value in defaults.items():
                setattr(spec, field, value)
            spec.save(update_fields=["summary", "description", "order", "updated_at"])
        else:
            VehiclePartSpecification.objects.create(vehicle=vehicle, part_code=part_code, title=detail.get("title") or "Especificación", **defaults)

    for order, item in enumerate(data.get("highlights") or [], start=1):
        highlight = vehicle.highlights.filter(title__iexact=item["title"]).first()
        defaults = {"value": item.get("value", ""), "icon": "import", "order": order}
        if highlight:
            for field, value in defaults.items():
                setattr(highlight, field, value)
            highlight.save(update_fields=["value", "icon", "order", "updated_at"])
        else:
            VehicleCommercialHighlight.objects.create(vehicle=vehicle, title=item["title"], **defaults)


def _apply_vehicle(row: ImportRow, actor) -> tuple[str, Vehicle]:
    data = row.normalized_payload
    brand = _get_or_create_vehicle_brand(data["brand"])
    model = _get_or_create_vehicle_model(brand=brand, name=data["model"])
    branch = Branch.objects.filter(pk=data.get("branch_id")).first() if data.get("branch_id") else None
    status = data.get("status") or Vehicle.Status.AVAILABLE
    defaults = {
        "brand": brand,
        "model": model,
        "branch": branch,
        "year": data["year"],
        "version": data.get("version", ""),
        "plate": data.get("plate", ""),
        "color": data.get("color", ""),
        "mileage": data.get("mileage") or 0,
        "price": Decimal(data["price"]) if data.get("price") is not None else None,
        "status": status,
        "short_description": data.get("short_description", ""),
        "description": data.get("description", ""),
        "is_featured": data.get("is_featured", False),
    }
    if data.get("vin"):
        defaults["vin"] = data["vin"]
    vehicle = None
    if data.get("internal_code"):
        vehicle = Vehicle.objects.filter(internal_code__iexact=data["internal_code"], is_deleted=False).first()
    if vehicle is None and data.get("vin"):
        vehicle = Vehicle.objects.filter(vin__iexact=data["vin"], is_deleted=False).first()
    if vehicle:
        before = _import_vehicle_snapshot(vehicle)
        defaults["published_at"] = (
            vehicle.published_at or timezone.now()
            if data.get("publish_catalog") and status == Vehicle.Status.AVAILABLE
            else None
        )
        for field, value in defaults.items():
            setattr(vehicle, field, value)
        vehicle.save()
        _sync_vehicle_catalog_details(vehicle, data)
        audit_log(
            user=actor,
            action="imports.vehicle.update",
            target=vehicle,
            before=before,
            after=_import_vehicle_snapshot(vehicle),
            metadata={"batch_id": row.batch_id, "row_number": row.row_number},
        )
        return "updated", vehicle
    defaults["published_at"] = timezone.now() if data.get("publish_catalog") and status == Vehicle.Status.AVAILABLE else None
    vehicle = Vehicle(
        internal_code=data.get("internal_code", ""),
        public_slug="pending",
        **defaults,
    )
    vehicle.save()  # genera automáticamente internal_code cuando viene vacío
    vehicle.public_slug = _vehicle_slug(
        brand=brand,
        model=model,
        year=data["year"],
        version=data.get("version", ""),
        reference=vehicle.internal_code,
    )
    vehicle.save(update_fields=["public_slug", "updated_at"])
    _sync_vehicle_catalog_details(vehicle, data)
    audit_log(
        user=actor,
        action="imports.vehicle.create",
        target=vehicle,
        after=_import_vehicle_snapshot(vehicle),
        metadata={"batch_id": row.batch_id, "row_number": row.row_number},
    )
    return "created", vehicle


def _apply_customer(row: ImportRow, actor) -> tuple[str, Customer]:
    data = row.normalized_payload
    lookup = {}
    if data.get("identification_number"):
        lookup = {"identification_number": data["identification_number"]}
    elif data.get("email"):
        lookup = {"email": data["email"]}
    customer = Customer.objects.filter(**lookup).first() if lookup else None
    defaults = {k: v for k, v in data.items() if k in {"customer_type", "identification_type", "identification_number", "first_name", "last_name", "business_name", "email", "phone", "whatsapp", "address", "city", "province", "source", "status"}}
    if customer:
        for field, value in defaults.items():
            setattr(customer, field, value)
        customer.save()
        return "updated", customer
    customer = Customer.objects.create(created_by=actor if getattr(actor, "is_authenticated", False) else None, **defaults)
    return "created", customer


def _apply_inventory(row: ImportRow, actor) -> tuple[str, InventoryItem]:
    data = row.normalized_payload
    category = None
    if data.get("category"):
        category, _ = InventoryCategory.objects.get_or_create(name=data["category"], defaults={"slug": slugify(data["category"]), "is_active": True})
    defaults = {
        "category": category,
        "name": data["name"],
        "item_type": data["item_type"],
        "description": data.get("description", ""),
        "unit": data.get("unit") or "unidad",
        "price": Decimal(data["price"]),
        "cost": Decimal(data["cost"]) if data.get("cost") is not None else None,
        "status": data.get("status") or InventoryItem.Status.ACTIVE,
        "is_public": data.get("is_public", False),
        "track_stock": data.get("track_stock", True),
    }
    item = InventoryItem.objects.filter(sku=data["sku"]).first()
    if item:
        for field, value in defaults.items():
            setattr(item, field, value)
        item.save()
        return "updated", item
    item = InventoryItem.objects.create(sku=data["sku"], created_by=actor if getattr(actor, "is_authenticated", False) else None, **defaults)
    return "created", item


def _apply_stock(row: ImportRow, actor) -> tuple[str, BranchStock]:
    data = row.normalized_payload
    item = InventoryItem.objects.get(sku=data["sku"])
    branch = Branch.objects.get(pk=data["branch_id"])
    quantity = Decimal(data["quantity"])
    minimum_stock = Decimal(data["minimum_stock"])
    stock, created = BranchStock.objects.select_for_update().get_or_create(item=item, branch=branch)
    previous = stock.quantity
    stock.quantity = quantity
    stock.minimum_stock = minimum_stock
    stock.location_code = data.get("location_code", "")
    stock.last_movement_at = timezone.now()
    stock.full_clean()
    stock.save()
    StockMovement.objects.create(
        item=item,
        branch=branch,
        movement_type=StockMovement.MovementType.ADJUST,
        quantity=quantity,
        previous_quantity=previous,
        new_quantity=quantity,
        reference=data.get("reference") or "Importación masiva",
        reason="Ajuste generado desde importación masiva.",
        created_by=actor if getattr(actor, "is_authenticated", False) else None,
        confirmed_at=timezone.now(),
    )
    return "created" if created else "updated", stock


APPLIERS = {
    ImportBatch.ImportType.VEHICLES: _apply_vehicle,
    ImportBatch.ImportType.CUSTOMERS: _apply_customer,
    ImportBatch.ImportType.INVENTORY: _apply_inventory,
    ImportBatch.ImportType.STOCK: _apply_stock,
}


@transaction.atomic
def confirm_import_batch(*, batch: ImportBatch, actor) -> ImportBatch:
    if not batch.can_confirm:
        raise ValidationError("El lote no puede confirmarse: debe estar validado y sin errores.")
    batch.status = ImportBatch.Status.PROCESSING
    batch.confirmed_by = actor if getattr(actor, "is_authenticated", False) else None
    batch.confirmed_at = timezone.now()
    batch.save(update_fields=["status", "confirmed_by", "confirmed_at", "updated_at"])

    created = updated = skipped = failed = 0
    errors = []
    applier = APPLIERS[batch.import_type]
    for row in batch.rows.select_for_update().order_by("row_number"):
        try:
            action, obj = applier(row, actor)
            if action == "created":
                created += 1
                row.status = ImportRow.RowStatus.CREATED
            elif action == "updated":
                updated += 1
                row.status = ImportRow.RowStatus.UPDATED
            else:
                skipped += 1
                row.status = ImportRow.RowStatus.SKIPPED
            row.action = action
            row.object_label = f"{obj._meta.app_label}.{obj._meta.model_name}"
            row.object_id = str(obj.pk)
            row.save(update_fields=["status", "action", "object_label", "object_id", "updated_at"])
        except Exception as exc:  # keep row-level failure trace for admin
            failed += 1
            row.status = ImportRow.RowStatus.FAILED
            row.errors = [str(exc)]
            row.save(update_fields=["status", "errors", "updated_at"])
            errors.append({"row": row.row_number, "errors": [str(exc)]})

    batch.created_count = created
    batch.updated_count = updated
    batch.skipped_count = skipped
    batch.error_count = failed
    batch.errors = errors
    batch.result_summary = {"created": created, "updated": updated, "skipped": skipped, "failed": failed}
    batch.status = ImportBatch.Status.COMPLETED if failed == 0 else ImportBatch.Status.FAILED
    batch.completed_at = timezone.now()
    batch.save(update_fields=["created_count", "updated_count", "skipped_count", "error_count", "errors", "result_summary", "status", "completed_at", "updated_at"])
    audit_log(user=actor, action="imports.batch.confirm", target=batch, after=batch.result_summary)
    return batch


def sample_template_rows(import_type: str) -> tuple[list[str], list[list[Any]]]:
    if import_type == ImportBatch.ImportType.VEHICLES:
        return [
            "marca", "modelo", "año", "codigo_interno", "vin", "placa", "version", "color", "kilometraje", "precio", "estado",
            "sucursal_codigo", "publicar_en_catalogo", "destacado", "resumen", "descripcion_publica",
            "motor", "transmision", "seguridad", "interior", "tecnologia", "garantia", "consumo", "capacidad", "etiquetas",
        ], [[
            "Chevrolet", "Camaro", 2024, "", "1G1FH1R79R0100001", "ABC1234", "RS", "Negro", 0, "65000.00", "Disponible",
            "quito-norte", "si", "si", "Coupé deportivo listo para catálogo", "Ficha comercial del vehículo visible en el catálogo público.",
            "Motor V8 6.2L", "Automática", "Airbags y control de estabilidad", "Asientos deportivos", "Pantalla táctil y conectividad", "3 años", "Según versión", "4 pasajeros", "deportivo, premium",
        ]]
    if import_type == ImportBatch.ImportType.CUSTOMERS:
        return ["tipo", "identificacion_tipo", "identificacion", "nombres", "apellidos", "razon_social", "email", "telefono", "whatsapp", "ciudad", "provincia", "direccion", "fuente"], [["natural", "cedula", "0102030405", "Pepe", "Mora", "", "pepe@example.com", "0990000000", "0990000000", "Guayaquil", "Guayas", "Centro", "web"]]
    if import_type == ImportBatch.ImportType.INVENTORY:
        return ["sku", "nombre", "categoria", "tipo_articulo", "unidad", "precio", "costo", "estado", "publico", "controla_stock", "descripcion"], [["ACEITE-5W30", "Aceite 5W30", "Aceites", "aceite", "litro", "12.50", "8.00", "activo", "si", "si", "Aceite sintético para mantenimiento"]]
    return ["sku", "sucursal_codigo", "cantidad", "stock_minimo", "ubicacion", "referencia"], [["ACEITE-5W30", "quito-norte", "50", "10", "Bodega A", "Carga inicial"]]


def template_instructions(import_type: str) -> list[str]:
    common = [
        "No cambies los nombres de los encabezados.",
        "Puedes dejar columnas opcionales vacías.",
        "La importación valida primero y solo aplica cambios cuando confirmas el lote.",
        "Los archivos subidos quedan en almacenamiento privado, no en /media/ ni /static/.",
    ]
    if import_type == ImportBatch.ImportType.VEHICLES:
        return common + [
            "El código interno Vinova se genera automáticamente. codigo_interno solo se usa al reimportar para actualizar una unidad que ya existe.",
            "El VIN real del fabricante es opcional y nunca se inventa automáticamente. Para actualizar una importación anterior usa su codigo_interno o su VIN real.",
            "Los vehículos confirmados alimentan el módulo interno y el catálogo público si quedan como Disponible/publicar_en_catalogo=si.",
            "La sucursal se toma de sucursal_codigo/sucursal; si falta, el formulario puede aplicar una sucursal por defecto.",
            "La multimedia NO se importa por plantilla: fotos, galería, modelo 3D, videos y manuales se suben desde la ficha del vehículo.",
        ]
    if import_type == ImportBatch.ImportType.STOCK:
        return common + ["El stock siempre requiere sucursal por fila o sucursal por defecto en el formulario."]
    return common


def template_valid_values(import_type: str) -> dict[str, list[str]]:
    values = {
        "si_no": ["si", "no"],
        "sucursales": list(Branch.objects.filter(is_active=True).order_by("name").values_list("code", flat=True)),
    }
    if import_type == ImportBatch.ImportType.VEHICLES:
        values.update({"estado": list(VEHICLE_STATUS_MAP.keys())})
    elif import_type == ImportBatch.ImportType.CUSTOMERS:
        values.update({"tipo": list(CUSTOMER_TYPE_MAP.keys()), "identificacion_tipo": list(IDENTIFICATION_MAP.keys()), "estado": list(CUSTOMER_STATUS_MAP.keys())})
    elif import_type == ImportBatch.ImportType.INVENTORY:
        values.update({"tipo_articulo": list(ITEM_TYPE_MAP.keys()), "estado": list(ITEM_STATUS_MAP.keys())})
    return values


def build_template_workbook(import_type: str) -> Workbook:
    headers, example_rows = sample_template_rows(import_type)
    workbook = Workbook()
    workbook.properties.title = f"Plantilla Vinova Pro - {dict(ImportBatch.ImportType.choices).get(import_type, import_type)}"
    workbook.properties.subject = "Importación masiva validada por Vinova Pro"
    workbook.properties.creator = "Vinova Pro"

    navy = "17365D"
    corporate_blue = "2F75B5"
    required_fill = "1F4E78"
    optional_fill = "5B9BD5"
    instruction_fill = "EAF3F8"
    example_fill = "FFF2CC"
    danger_fill = "FCE4D6"
    white = "FFFFFF"
    muted_text = "5B6573"
    thin_gray = Side(style="thin", color="D9E2F3")
    border = Border(left=thin_gray, right=thin_gray, top=thin_gray, bottom=thin_gray)

    required_by_type = {
        ImportBatch.ImportType.VEHICLES: VEHICLE_REQUIRED_HEADERS,
        ImportBatch.ImportType.CUSTOMERS: {"tipo"},
        ImportBatch.ImportType.INVENTORY: {"sku", "nombre", "precio"},
        ImportBatch.ImportType.STOCK: {"sku", "cantidad"},
    }
    required_headers = required_by_type.get(import_type, set())

    ws = workbook.active
    ws.title = "datos"
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}500"
    ws.row_dimensions[1].height = 34
    ws.append(headers)

    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx)
        is_required = header in required_headers
        cell.fill = PatternFill("solid", fgColor=required_fill if is_required else optional_fill)
        cell.font = Font(color=white, bold=True, size=10)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
        requirement = "OBLIGATORIO" if is_required else "OPCIONAL"
        cell.comment = Comment(
            f"Campo {requirement}. Encabezado reconocido por Vinova Pro; no cambies su nombre.",
            "Vinova Pro",
        )
        width = max(15, min(32, len(str(header)) + 5))
        if header in {"descripcion_publica", "resumen", "motor", "transmision", "seguridad", "interior", "tecnologia"}:
            width = 28
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    # Área editable limpia: el ejemplo vive en una hoja separada para evitar importarlo por accidente.
    for row in range(2, 502):
        ws.row_dimensions[row].height = 21
        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=row, column=col)
            cell.border = border
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.protection = Protection(locked=False)

    header_to_column = {header: idx + 1 for idx, header in enumerate(headers)}
    last_data_letter = get_column_letter(len(headers))
    for required_header in required_headers:
        if required_header not in header_to_column:
            continue
        letter = get_column_letter(header_to_column[required_header])
        ws.conditional_formatting.add(
            f"{letter}2:{letter}500",
            FormulaRule(
                formula=[f'AND(COUNTA($A2:${last_data_letter}2)>0,LEN(TRIM({letter}2))=0)'],
                stopIfTrue=False,
                fill=PatternFill("solid", fgColor=danger_fill),
            ),
        )

    # Formatos de datos más comunes.
    for header in ["año", "kilometraje", "cantidad", "stock_minimo"]:
        if header in header_to_column:
            letter = get_column_letter(header_to_column[header])
            ws[f"{letter}2"].number_format = "0"
            for row in range(2, 502):
                ws[f"{letter}{row}"].number_format = "0"
    for header in ["precio", "costo"]:
        if header in header_to_column:
            letter = get_column_letter(header_to_column[header])
            for row in range(2, 502):
                ws[f"{letter}{row}"].number_format = '$#,##0.00'

    # Validaciones visuales. La validación del servidor sigue siendo la fuente de verdad.
    canonical_status = {
        ImportBatch.ImportType.VEHICLES: ["Disponible", "Reservado", "Vendido", "En mantenimiento", "Oculto", "Archivado"],
        ImportBatch.ImportType.CUSTOMERS: ["prospecto", "activo", "vip", "inactivo", "archivado"],
        ImportBatch.ImportType.INVENTORY: ["activo", "inactivo", "archivado"],
    }
    if "estado" in header_to_column and import_type in canonical_status:
        dv = DataValidation(type="list", formula1='"' + ",".join(canonical_status[import_type]) + '"', allow_blank=True)
        dv.error = "Selecciona un estado de la lista."
        dv.errorTitle = "Estado no válido"
        dv.prompt = "Selecciona un valor permitido."
        dv.promptTitle = "Estado"
        ws.add_data_validation(dv)
        letter = get_column_letter(header_to_column["estado"])
        dv.add(f"{letter}2:{letter}500")

    for bool_header in ["publicar_en_catalogo", "destacado", "publico", "controla_stock"]:
        if bool_header in header_to_column:
            dv = DataValidation(type="list", formula1='"si,no"', allow_blank=True)
            dv.error = "Usa únicamente si o no."
            dv.errorTitle = "Valor no válido"
            ws.add_data_validation(dv)
            letter = get_column_letter(header_to_column[bool_header])
            dv.add(f"{letter}2:{letter}500")

    if "año" in header_to_column:
        dv = DataValidation(
            type="whole",
            operator="between",
            formula1=str(MIN_VEHICLE_YEAR),
            formula2=str(timezone.now().year + MAX_VEHICLE_YEAR_OFFSET),
            allow_blank=False,
        )
        dv.error = f"El año debe estar entre {MIN_VEHICLE_YEAR} y {timezone.now().year + MAX_VEHICLE_YEAR_OFFSET}."
        dv.errorTitle = "Año no válido"
        ws.add_data_validation(dv)
        letter = get_column_letter(header_to_column["año"])
        dv.add(f"{letter}2:{letter}500")

    if "kilometraje" in header_to_column:
        dv = DataValidation(type="whole", operator="greaterThanOrEqual", formula1="0", allow_blank=True)
        dv.error = "El kilometraje no puede ser negativo."
        ws.add_data_validation(dv)
        letter = get_column_letter(header_to_column["kilometraje"])
        dv.add(f"{letter}2:{letter}500")

    if "precio" in header_to_column:
        dv = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True)
        dv.error = "El precio no puede ser negativo."
        ws.add_data_validation(dv)
        letter = get_column_letter(header_to_column["precio"])
        dv.add(f"{letter}2:{letter}500")

    # Hoja de instrucciones.
    instructions = workbook.create_sheet("instrucciones")
    instructions.sheet_view.showGridLines = False
    instructions.merge_cells("A1:D1")
    instructions["A1"] = f"Plantilla de importación · {dict(ImportBatch.ImportType.choices).get(import_type, import_type)}"
    instructions["A1"].fill = PatternFill("solid", fgColor=navy)
    instructions["A1"].font = Font(color=white, bold=True, size=16)
    instructions["A1"].alignment = Alignment(vertical="center")
    instructions.row_dimensions[1].height = 32
    instructions["A3"] = "Cómo usar esta plantilla"
    instructions["A3"].font = Font(color=navy, bold=True, size=12)
    for idx, line in enumerate(template_instructions(import_type), start=4):
        instructions[f"A{idx}"] = f"{idx - 3}. {line}"
        instructions[f"A{idx}"].alignment = Alignment(wrap_text=True, vertical="top")
        instructions[f"A{idx}"].fill = PatternFill("solid", fgColor=instruction_fill)
        instructions[f"A{idx}"].border = border
        instructions.row_dimensions[idx].height = 32
    instructions["A12"] = "Leyenda"
    instructions["A12"].font = Font(color=navy, bold=True)
    instructions["A13"] = "Encabezado azul oscuro"
    instructions["B13"] = "Campo obligatorio"
    instructions["A13"].fill = PatternFill("solid", fgColor=required_fill)
    instructions["A13"].font = Font(color=white, bold=True)
    instructions["A14"] = "Encabezado azul claro"
    instructions["B14"] = "Campo opcional"
    instructions["A14"].fill = PatternFill("solid", fgColor=optional_fill)
    instructions["A14"].font = Font(color=white, bold=True)
    instructions.column_dimensions["A"].width = 82
    instructions.column_dimensions["B"].width = 28
    instructions.column_dimensions["C"].width = 18
    instructions.column_dimensions["D"].width = 18

    # Ejemplo separado: no se importa accidentalmente al cargar la hoja datos.
    example = workbook.create_sheet("ejemplo")
    example.sheet_view.showGridLines = False
    example.freeze_panes = "A2"
    example.append(headers)
    for row in example_rows:
        example.append(row)
    for col_idx, header in enumerate(headers, start=1):
        cell = example.cell(row=1, column=col_idx)
        cell.fill = PatternFill("solid", fgColor=corporate_blue)
        cell.font = Font(color=white, bold=True)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
        example.column_dimensions[get_column_letter(col_idx)].width = ws.column_dimensions[get_column_letter(col_idx)].width
    for row in example.iter_rows(min_row=2, max_row=max(2, example.max_row), max_col=len(headers)):
        for cell in row:
            cell.fill = PatternFill("solid", fgColor=example_fill)
            cell.border = border
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    example["A4"] = "Este contenido es solo una guía. Copia los datos necesarios a la hoja 'datos'."
    example["A4"].font = Font(color=muted_text, italic=True)

    # Sucursales activas disponibles para usar como sucursal_codigo.
    branches = workbook.create_sheet("sucursales")
    branches.sheet_view.showGridLines = False
    branches.append(["codigo", "nombre", "ciudad", "empresa"])
    for branch in Branch.objects.select_related("company").filter(is_active=True).order_by("company__commercial_name", "name"):
        branches.append([branch.code, branch.name, branch.city, branch.company.commercial_name or branch.company.legal_name])
    for cell in branches[1]:
        cell.fill = PatternFill("solid", fgColor=corporate_blue)
        cell.font = Font(color=white, bold=True)
        cell.border = border
    branches.freeze_panes = "A2"
    branches.auto_filter.ref = f"A1:D{max(2, branches.max_row)}"
    for col, width in {"A": 22, "B": 30, "C": 22, "D": 34}.items():
        branches.column_dimensions[col].width = width
    for row in branches.iter_rows(min_row=2, max_row=max(2, branches.max_row), max_col=4):
        for cell in row:
            cell.border = border

    if "sucursal_codigo" in header_to_column and branches.max_row >= 2:
        letter = get_column_letter(header_to_column["sucursal_codigo"])
        branch_range_name = DefinedName(
            "SucursalesCodigos",
            attr_text=f"'sucursales'!$A$2:$A${branches.max_row}",
        )
        workbook.defined_names.add(branch_range_name)
        dv = DataValidation(type="list", formula1="SucursalesCodigos", allow_blank=True)
        dv.error = "Selecciona un código de sucursal de la hoja sucursales."
        dv.errorTitle = "Sucursal no válida"
        ws.add_data_validation(dv)
        dv.add(f"{letter}2:{letter}500")

    values_sheet = workbook.create_sheet("valores_validos")
    values_sheet.sheet_view.showGridLines = False
    values = template_valid_values(import_type)
    max_len = max([len(v) for v in values.values()] or [0])
    keys = list(values.keys())
    values_sheet.append(keys)
    for idx in range(max_len):
        values_sheet.append([values[key][idx] if idx < len(values[key]) else "" for key in keys])
    for cell in values_sheet[1]:
        cell.fill = PatternFill("solid", fgColor=corporate_blue)
        cell.font = Font(color=white, bold=True)
        cell.border = border
    values_sheet.freeze_panes = "A2"
    for idx in range(1, len(keys) + 1):
        values_sheet.column_dimensions[get_column_letter(idx)].width = 24
    for row in values_sheet.iter_rows(min_row=2, max_row=max(2, values_sheet.max_row), max_col=max(1, len(keys))):
        for cell in row:
            cell.border = border

    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_title_rows = "1:1"
    workbook.active = 0
    return workbook

