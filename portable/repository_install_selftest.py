# -*- coding: utf-8 -*-
"""ES: Regresiones seguras del instalador convencional de repositorio.

EN: Safe regressions for the conventional repository installer.
"""
from __future__ import annotations

import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import descargar  # noqa: E402


class RepositoryInstallSelfTest(unittest.TestCase):
    """ES: Verifica recuperación sin construir ni tocar Docker. EN: Verifies recovery without building or touching Docker."""

    def test_candidate_score_prefers_derived_mailpit_image(self) -> None:
        tokens = {"mailpit"}
        labels = {"org.opencontainers.image.revision": "unknown"}
        base = {
            "Os": "linux",
            "Architecture": "amd64",
            "RepoTags": ["axllent/mailpit:v1"],
            "Config": {"Labels": {"org.opencontainers.image.title": "Mailpit"}},
        }
        derived = {
            **base,
            "RepoTags": ["vinova-portable-mailpit:r14"],
            "Config": {
                "Labels": {
                    "org.opencontainers.image.title": "Mailpit",
                    "org.opencontainers.image.revision": "abc123",
                }
            },
        }
        self.assertGreater(
            descargar.candidate_score(derived, tokens, labels),
            descargar.candidate_score(base, tokens, labels),
        )

    def test_existing_images_do_not_build_or_inventory(self) -> None:
        model = {
            "name": "vinova-cns",
            "services": {"web": {"build": {"context": "."}, "image": "vinova-cns-web"}},
        }
        with (
            patch.object(descargar, "compose_model", return_value=model),
            patch.object(descargar, "image_id", return_value="sha256:ok"),
            patch.object(descargar, "local_images") as inventory,
            patch.object(descargar, "run") as runner,
        ):
            descargar.ensure_required_images()
        inventory.assert_not_called()
        runner.assert_not_called()

    def test_missing_image_reuses_unique_candidate_without_build(self) -> None:
        model = {
            "name": "vinova-cns",
            "services": {"mailpit": {"build": {"context": "docker/mailpit"}, "image": "vinova-mailpit:local"}},
        }
        with (
            patch.object(descargar, "compose_model", return_value=model),
            patch.object(descargar, "image_id", side_effect=[None, "sha256:mail"]),
            patch.object(descargar, "local_images", return_value=[{"Id": "sha256:mail"}]),
            patch.object(descargar, "reuse_compatible_image", return_value=True) as reuse,
            patch.object(descargar, "run") as runner,
        ):
            descargar.ensure_required_images(allow_build=False)
        reuse.assert_called_once()
        runner.assert_not_called()

    def test_missing_unrecoverable_image_builds_only_affected_service(self) -> None:
        model = {
            "name": "vinova-cns",
            "services": {
                "web": {"build": {"context": "."}, "image": "vinova-cns-web"},
                "db": {"build": {"context": "docker/postgres"}, "image": "vinova-db"},
            },
        }
        web_probes = iter((None, "sha256:built"))

        def probe(target: str) -> str | None:
            return next(web_probes) if target == "vinova-cns-web" else "sha256:db"

        with (
            patch.object(descargar, "compose_model", return_value=model),
            patch.object(descargar, "image_id", side_effect=probe),
            patch.object(descargar, "local_images", return_value=[]),
            patch.object(descargar, "reuse_compatible_image", return_value=False),
            patch.object(descargar, "run") as runner,
        ):
            descargar.ensure_required_images(allow_build=True)
        command = runner.call_args.args[0]
        self.assertEqual(command[-1], "web")
        self.assertNotIn("db", command)

    def test_empty_database_restores_transactionally(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova repository restore ") as temp:
            root = Path(temp)
            backup = root / "vinova.dump"
            backup.write_bytes(b"dump")
            process = Mock(returncode=0)
            with (
                patch.object(descargar, "BACKUP_FILE", backup),
                patch.object(descargar, "PROJECT_ROOT", root),
                patch.object(descargar, "database_snapshot", side_effect=[(0, 0), (110, 2)]),
                patch.object(descargar, "environment_value", side_effect=lambda key, default: default),
                patch.object(descargar.subprocess, "run", return_value=process) as runner,
                patch.object(descargar, "save_install_state"),
            ):
                action = descargar.restore_backup_if_safe()
        self.assertEqual(action, "restored")
        self.assertIn("--single-transaction", runner.call_args.args[0])

    def test_initialized_database_is_archived_before_restore(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova repository archive ") as temp:
            backup = Path(temp) / "vinova.dump"
            backup.write_bytes(b"dump")
            with (
                patch.object(descargar, "BACKUP_FILE", backup),
                patch.object(descargar, "database_snapshot", side_effect=[(40, 0), (110, 2)]),
                patch.object(descargar, "archive_initialized_database", return_value="vinova_pre") as archive,
                patch.object(descargar, "environment_value", side_effect=lambda key, default: default),
                patch.object(descargar.subprocess, "run", return_value=Mock(returncode=0)),
                patch.object(descargar, "save_install_state"),
            ):
                descargar.restore_backup_if_safe()
        archive.assert_called_once()

    def test_operational_database_is_never_overwritten(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova repository preserve ") as temp:
            backup = Path(temp) / "vinova.dump"
            backup.touch()
            with (
                patch.object(descargar, "BACKUP_FILE", backup),
                patch.object(descargar, "database_snapshot", return_value=(110, 3)),
                patch.object(descargar, "archive_initialized_database") as archive,
                patch.object(descargar.subprocess, "run") as runner,
            ):
                action = descargar.restore_backup_if_safe()
        self.assertEqual(action, "preserved")
        archive.assert_not_called()
        runner.assert_not_called()

    def test_interrupted_restore_does_not_write_checkpoint(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova repository interrupted ") as temp:
            backup = Path(temp) / "vinova.dump"
            backup.touch()
            with (
                patch.object(descargar, "BACKUP_FILE", backup),
                patch.object(descargar, "database_snapshot", return_value=(0, 0)),
                patch.object(descargar, "environment_value", side_effect=lambda key, default: default),
                patch.object(descargar.subprocess, "run", return_value=Mock(returncode=9)),
                patch.object(descargar, "save_install_state") as save_state,
            ):
                with self.assertRaises(descargar.PreparationError):
                    descargar.restore_backup_if_safe()
        save_state.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
