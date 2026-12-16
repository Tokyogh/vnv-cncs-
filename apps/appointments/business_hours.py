"""ES: Horario de atención por sede: ventanas publicadas o, si no existen, lunes a viernes 7:00–18:00.

EN: Branch business hours: published windows or, when none exist, Monday to Friday 7:00–18:00.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time

from django.utils import timezone

from apps.appointments.models import AppointmentAvailability

# ES: Fallback en código (hora local America/Guayaquil); no se escriben datos.
# EN: In-code fallback (America/Guayaquil local time); no data is written.
DEFAULT_WEEKDAYS = (0, 1, 2, 3, 4)
DEFAULT_OPENS = time(7, 0)
DEFAULT_CLOSES = time(18, 0)
DEFAULT_HOURS_TEXT = "lunes a viernes de 7:00 a 18:00"
WEEKDAY_NAMES = dict(AppointmentAvailability.Weekday.choices)


@dataclass(frozen=True)
class DefaultBusinessWindow:
    """ES: Ventana implícita con la misma interfaz que usa la reserva de cupos.

    EN: Implicit window exposing the interface used by slot locking.
    """

    capacity: int
    starts_at: time = DEFAULT_OPENS
    ends_at: time = DEFAULT_CLOSES
    pk: None = None


def _active_windows(*, branch, appointment_type=None, lock=False):
    rules = AppointmentAvailability.objects.filter(branch=branch, is_active=True)
    if appointment_type is not None:
        rules = rules.filter(appointment_type=appointment_type)
    if lock:
        rules = rules.select_for_update()
    return rules


def _clock(value: time) -> str:
    return f"{value.hour}:{value.minute:02d}"


def branch_hours_text(branch, appointment_type=None) -> str:
    """ES: Describe el horario vigente de la sede en una frase. EN: One-line description of branch hours."""

    if branch is None:
        return DEFAULT_HOURS_TEXT
    rules = list(_active_windows(branch=branch, appointment_type=appointment_type).order_by("weekday", "starts_at"))
    if not rules:
        return DEFAULT_HOURS_TEXT
    parts = []
    seen = set()
    for rule in rules:
        label = f"{WEEKDAY_NAMES.get(rule.weekday, rule.weekday).lower()} de {_clock(rule.starts_at)} a {_clock(rule.ends_at)}"
        if label not in seen:
            seen.add(label)
            parts.append(label)
    return ", ".join(parts)


def hours_message(branch, appointment_type=None) -> str:
    return f"Esta sede atiende {branch_hours_text(branch, appointment_type)}."


def find_business_window(*, branch, appointment_type, starts_at, ends_at, lock=False):
    """ES: Devuelve la ventana que cubre el intervalo, o None si queda fuera del horario.

    Con ventanas publicadas se exige además el paso de cupos (slot_minutes). Sin ventanas se aplica el
    horario por defecto sin paso fijo, para admitir horas como 11:43.
    EN: Returns the window covering the interval, or None when it falls outside business hours.
    """

    local_start = timezone.localtime(starts_at)
    local_end = timezone.localtime(ends_at)
    if local_start.date() != local_end.date():
        return None
    start_clock = local_start.time().replace(tzinfo=None)
    end_clock = local_end.time().replace(tzinfo=None)
    rules = _active_windows(branch=branch, appointment_type=appointment_type, lock=lock)
    if not rules.exists():
        if local_start.weekday() in DEFAULT_WEEKDAYS and DEFAULT_OPENS <= start_clock and end_clock <= DEFAULT_CLOSES:
            return DefaultBusinessWindow(capacity=max(1, int(appointment_type.default_capacity or 1)))
        return None
    candidates = rules.filter(weekday=local_start.weekday(), starts_at__lte=start_clock, ends_at__gte=end_clock)
    for rule in candidates.order_by("starts_at", "pk"):
        window_start = datetime.combine(local_start.date(), rule.starts_at)
        elapsed = int((local_start.replace(tzinfo=None) - window_start).total_seconds() // 60)
        if elapsed >= 0 and elapsed % rule.slot_minutes == 0:
            return rule
    return None
