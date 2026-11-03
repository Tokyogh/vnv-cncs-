"""ES: Prepara un código VNV sintético y lo entrega solo en el perfil local.

EN: Prepares a synthetic VNV code and delivers it only in the local profile.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import django


def main() -> int:
    """ES: Crea o reutiliza un código activo sin imprimirlo en consola.

    EN: Creates or reuses an active code without printing it to the console.
    """

    parser = argparse.ArgumentParser()
    parser.add_argument("--credentials-file", required=True)
    args = parser.parse_args()

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "demo_runtime.settings")
    django.setup()

    from apps.accounts.models import User
    from apps.vehicles.models import Vehicle, VehicleLinkCode
    from apps.vehicles.services import generate_vehicle_link_code

    actor = User.objects.filter(user_roles__role__code="admin_general", is_active=True).first()
    vehicle = Vehicle.objects.order_by("pk").first()
    if actor is None or vehicle is None:
        raise RuntimeError("No existen el administrador o el vehículo sintético requeridos.")

    link_code = VehicleLinkCode.objects.filter(
        vehicle=vehicle,
        status=VehicleLinkCode.Status.ACTIVE,
    ).first()
    if link_code is None:
        link_code = generate_vehicle_link_code(actor=actor, vehicle=vehicle, expires_after_days=30)

    credentials_path = Path(args.credentials_file)
    current = credentials_path.read_text(encoding="utf-8-sig")
    marker = "VINOVA_CODE_VNV="
    if marker not in current:
        with credentials_path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(f"\n{marker}{link_code.code}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
