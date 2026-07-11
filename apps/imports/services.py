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
from openpyxl.worksheet.datavalidation import DataValidation

from apps.audit.services import audit_log
from apps.branches.models import Branch
from apps.customers.models import Customer
from apps.imports.models import ImportBatch, ImportRow
from apps.inventory.models import BranchStock, InventoryCategory, InventoryItem, StockMovement
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleCommercialHighlight, VehicleModel, VehiclePartSpecification

MAX_PREVIEW_ROWS = 20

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
    vin = payload.get("vin", "").upper()
    year = None
    if not brand:
        errors.append("La marca es obligatoria.")
    if not model:
        errors.append("El modelo es obligatorio.")
    if not vin:
        errors.append("El VIN es obligatorio.")
    try:
        year = to_int(payload.get("year"))
        if not year:
            errors.append("El año es obligatorio.")
    except ValidationError as exc:
        errors.append(str(exc))
    try:
        price = to_decimal(payload.get("price"), None)
    except ValidationError as exc:
        price = None
        errors.append(str(exc))
    try:
        mileage = to_int(payload.get("mileage"), 0) or 0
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
    status = VEHICLE_STATUS_MAP.get(status_raw, Vehicle.Status.AVAILABLE)
    publish_catalog = to_bool(payload.get("publish_catalog"), status == Vehicle.Status.AVAILABLE)
    if publish_catalog and not payload.get("status"):
        status = Vehicle.Status.AVAILABLE
    normalized = {
        "brand": brand,
        "model": model,
        "year": year,
        "version": payload.get("version", ""),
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
        "is_featured": to_bool(payload.get("is_featured"), False),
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

    for index, payload in enumerate(rows, start=2):  # 1 = header
        normalized, row_errors = normalizer(payload, batch=batch)
        status = ImportRow.RowStatus.INVALID if row_errors else ImportRow.RowStatus.VALID
        if row_errors:
            invalid += 1
            errors.append({"row": index, "errors": row_errors})
        else:
            valid += 1
        ImportRow.objects.create(batch=batch, row_number=index, status=status, payload=payload, normalized_payload=normalized, errors=row_errors)
        if len(preview) < MAX_PREVIEW_ROWS:
            preview.append({"row": index, "status": status, "payload": payload, "normalized": normalized, "errors": row_errors})

    batch.total_rows = len(rows)
    batch.valid_rows = valid
    batch.invalid_rows = invalid
    batch.error_count = invalid
    batch.preview_rows = preview
    batch.errors = errors[:100]
    batch.status = ImportBatch.Status.VALIDATED if invalid == 0 else ImportBatch.Status.FAILED
    batch.validated_at = timezone.now()
    batch.save(update_fields=["total_rows", "valid_rows", "invalid_rows", "error_count", "preview_rows", "errors", "status", "validated_at", "updated_at"])
    audit_log(user=actor, action="imports.batch.validate", target=batch, after={"rows": batch.total_rows, "valid": valid, "invalid": invalid})
    return batch


def _vehicle_slug(*, brand: VehicleBrand, model: VehicleModel, year: int, version: str, vin: str) -> str:
    base = slugify(f"{year}-{brand.name}-{model.name}-{version or vin}")[:150] or f"vehiculo-{vin.lower()}"
    candidate = base
    counter = 2
    while Vehicle.objects.filter(public_slug=candidate).exists():
        suffix = f"-{counter}"
        candidate = f"{base[:180-len(suffix)]}{suffix}"
        counter += 1
    return candidate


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
    brand, _ = VehicleBrand.objects.get_or_create(name=data["brand"], defaults={"is_active": True})
    model, _ = VehicleModel.objects.get_or_create(brand=brand, name=data["model"], defaults={"is_active": True})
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
    if data.get("publish_catalog") and status == Vehicle.Status.AVAILABLE:
        defaults["published_at"] = timezone.now()
    vehicle = Vehicle.objects.filter(vin=data["vin"]).first()
    if vehicle:
        for field, value in defaults.items():
            if field == "published_at" and vehicle.published_at:
                continue
            setattr(vehicle, field, value)
        vehicle.save()
        _sync_vehicle_catalog_details(vehicle, data)
        return "updated", vehicle
    vehicle = Vehicle.objects.create(vin=data["vin"], public_slug=_vehicle_slug(brand=brand, model=model, year=data["year"], version=data.get("version", ""), vin=data["vin"]), **defaults)
    _sync_vehicle_catalog_details(vehicle, data)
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
            "marca", "modelo", "año", "vin", "placa", "version", "color", "kilometraje", "precio", "estado",
            "sucursal_codigo", "publicar_en_catalogo", "destacado", "resumen", "descripcion_publica",
            "motor", "transmision", "seguridad", "interior", "tecnologia", "garantia", "consumo", "capacidad", "etiquetas",
        ], [[
            "Chevrolet", "Camaro", 2024, "VINDEMOIMPORT001", "ABC1234", "RS", "Negro", 0, "65000.00", "Disponible",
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
    headers, rows = sample_template_rows(import_type)
    workbook = Workbook()
    ws = workbook.active
    ws.title = "datos"
    ws.append(headers)
    for row in rows:
        ws.append(row)
    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx)
        cell.comment = Comment("Campo reconocido por Vinova Pro. No cambiar encabezado.", "Vinova Pro")
        ws.column_dimensions[cell.column_letter].width = max(16, min(34, len(str(header)) + 4))

    instructions = workbook.create_sheet("instrucciones")
    instructions.append(["Instrucciones"])
    for line in template_instructions(import_type):
        instructions.append([line])

    branches = workbook.create_sheet("sucursales")
    branches.append(["codigo", "nombre", "ciudad", "empresa"])
    for branch in Branch.objects.select_related("company").filter(is_active=True).order_by("company__commercial_name", "name"):
        branches.append([branch.code, branch.name, branch.city, branch.company.commercial_name or branch.company.legal_name])

    values_sheet = workbook.create_sheet("valores_validos")
    values = template_valid_values(import_type)
    max_len = max([len(v) for v in values.values()] or [0])
    keys = list(values.keys())
    values_sheet.append(keys)
    for idx in range(max_len):
        values_sheet.append([values[key][idx] if idx < len(values[key]) else "" for key in keys])

    # Validaciones visuales básicas. No reemplazan la validación del servidor.
    header_to_column = {header: idx + 1 for idx, header in enumerate(headers)}
    if "estado" in header_to_column and "estado" in values:
        dv = DataValidation(type="list", formula1='"' + ",".join(values["estado"][:20]) + '"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"{ws.cell(row=2, column=header_to_column['estado']).coordinate}:{ws.cell(row=200, column=header_to_column['estado']).coordinate}")
    for bool_header in ["publicar_en_catalogo", "destacado", "publico", "controla_stock"]:
        if bool_header in header_to_column:
            dv = DataValidation(type="list", formula1='"si,no"', allow_blank=True)
            ws.add_data_validation(dv)
            dv.add(f"{ws.cell(row=2, column=header_to_column[bool_header]).coordinate}:{ws.cell(row=200, column=header_to_column[bool_header]).coordinate}")
    return workbook
