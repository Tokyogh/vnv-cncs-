from pathlib import Path

import pytest
from django.test import override_settings

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.continuity.models import BackupRecord
from apps.continuity.services import create_backup_record, execute_backup, verify_backup


pytestmark = pytest.mark.django_db


def make_user(django_user_model, *permissions):
    user = django_user_model.objects.create_user(username="continuity-admin", email="continuity@example.com", password="test12345")
    role = Role.objects.create(code="continuity-test", name="Continuity test", level=2)
    perms = [PermissionCode.objects.create(module=code.split('.')[0], code=code, name=code) for code in permissions]
    role.permissions.set(perms)
    UserRole.objects.create(user=user, role=role)
    return user


def test_create_and_verify_files_backup(tmp_path, django_user_model):
    user = make_user(django_user_model, "continuity.view", "continuity.manage")
    media = tmp_path / "media"
    private = tmp_path / "private"
    media.mkdir()
    private.mkdir()
    (media / "vehicle.jpg").write_bytes(b"image")
    (private / "contract.pdf").write_bytes(b"private")

    with override_settings(MEDIA_ROOT=media, PRIVATE_STORAGE_ROOT=private):
        record = create_backup_record(actor=user, backup_type=BackupRecord.BackupType.FILES, notes="test")
        execute_backup(record)
        record.refresh_from_db()
        assert record.status == BackupRecord.Status.COMPLETED
        assert record.sha256
        assert (private / record.archive_path).exists()
        result = verify_backup(record, actor=user)
        assert result["valid"] is True
        record.refresh_from_db()
        assert record.status == BackupRecord.Status.VERIFIED


def test_continuity_dashboard_requires_permission(client, django_user_model):
    user = django_user_model.objects.create_user(username="plain", email="plain@example.com", password="test12345")
    client.force_login(user)
    response = client.get("/dashboard/continuity/")
    assert response.status_code == 403


def test_continuity_dashboard_visible_with_permission(client, django_user_model):
    user = make_user(django_user_model, "continuity.view")
    client.force_login(user)
    response = client.get("/dashboard/continuity/")
    assert response.status_code == 200
    assert "Continuidad y recuperación" in response.content.decode()
