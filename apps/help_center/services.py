"""ES: Este módulo implementa servicios de negocio y efectos transaccionales para el dominio de ayuda.

EN: This module implements business services and transactional effects for the help center domain.

Contexto existente / Existing context:
Transactional business services for the help center domain.
"""

from __future__ import annotations

from django.db import transaction
from django.utils import timezone

from apps.audit.services import audit_log
from apps.help_center.models import HelpChecklistItem, UserChecklistProgress, UserHelpPreference


@transaction.atomic
def set_training_mode(*, user, enabled: bool) -> UserHelpPreference:
    preference, _ = UserHelpPreference.objects.select_for_update().get_or_create(user=user)
    previous = preference.training_mode
    preference.training_mode = enabled
    preference.save(update_fields=["training_mode", "updated_at"])
    audit_log(
        user=user,
        action="help.training_mode.updated",
        target=preference,
        before={"training_mode": previous},
        after={"training_mode": enabled},
    )
    return preference


@transaction.atomic
def toggle_checklist_item(*, user, item: HelpChecklistItem) -> bool:
    progress = UserChecklistProgress.objects.select_for_update().filter(user=user, item=item).first()
    if progress:
        progress.delete()
        completed = False
    else:
        UserChecklistProgress.objects.create(user=user, item=item, completed_at=timezone.now())
        completed = True
    audit_log(
        user=user,
        action="help.checklist.updated",
        target=item.checklist,
        after={"item_id": item.pk, "item": item.title, "completed": completed},
    )
    return completed
