# -*- coding: utf-8 -*-
"""ES: Regresiones seguras del instalador convencional de repositorio.

EN: Safe regressions for the conventional repository installer.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import descargar  # noqa: E402
import iniciar  # noqa: E402
from scripts.portable import build_portable  # noqa: E402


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

    def test_launcher_rejects_a_non_stable_branch(self) -> None:
        def git_probe(command: list[str], **_kwargs) -> subprocess.CompletedProcess[str]:
            values = {
                ("git", "rev-parse", "--show-toplevel"): str(iniciar.PROJECT_ROOT),
                ("git", "branch", "--show-current"): "design/ux-ui-evolution",
                ("git", "rev-parse", "HEAD"): "a" * 40,
                ("git", "remote", "get-url", "origin"): "https://github.com/Tokyogh/vnv-cncs-.git",
            }
            return subprocess.CompletedProcess(command, 0, values.get(tuple(command), "") + "\n", "")

        with patch.object(iniciar, "probe", side_effect=git_probe):
            with self.assertRaisesRegex(iniciar.StartupError, "rama"):
                iniciar.git_source_identity(allow_dirty=False, skip_remote=False)

    def test_launcher_rejects_unconfirmed_local_changes(self) -> None:
        def git_probe(command: list[str], **_kwargs) -> subprocess.CompletedProcess[str]:
            values = {
                ("git", "rev-parse", "--show-toplevel"): str(iniciar.PROJECT_ROOT),
                ("git", "branch", "--show-current"): iniciar.EXPECTED_BRANCH,
                ("git", "rev-parse", "HEAD"): "a" * 40,
                ("git", "remote", "get-url", "origin"): "git@github.com:Tokyogh/vnv-cncs-.git",
                ("git", "status", "--porcelain=v1", "--untracked-files=all"): " M iniciar.py",
            }
            return subprocess.CompletedProcess(command, 0, values.get(tuple(command), "") + "\n", "")

        with patch.object(iniciar, "probe", side_effect=git_probe):
            with self.assertRaisesRegex(iniciar.StartupError, "cambio"):
                iniciar.git_source_identity(allow_dirty=False, skip_remote=False)

    def test_launcher_rejects_port_owned_by_another_copy(self) -> None:
        foreign = {
            "Id": "foreign",
            "Name": "/vinova-old-web-1",
            "Config": {"Labels": {"com.docker.compose.project.working_dir": "C:/VINOVA-ANTIGUO"}},
            "NetworkSettings": {"Ports": {"8000/tcp": [{"HostPort": "8000"}]}},
        }
        with patch.object(iniciar, "docker_web_inventory", return_value=[foreign]):
            with self.assertRaisesRegex(iniciar.StartupError, "puerto 8000"):
                iniciar.validate_port_before_start()

    @staticmethod
    def image(identity: str, image_id: str = "sha256:ok") -> dict[str, object]:
        return {
            "Id": image_id,
            "Os": "linux",
            "Architecture": "amd64",
            "Config": {"Labels": {descargar.BUILD_FINGERPRINT_LABEL: identity}},
        }

    def test_build_fingerprint_tracks_context_and_effective_dependencies(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova identity ") as temp:
            root = Path(temp)
            (root / "Dockerfile").write_text("FROM scratch\nARG REQUIREMENTS_FILE=local.txt\nCOPY . /app\n", encoding="utf-8")
            (root / ".dockerignore").write_text("docs\n", encoding="utf-8")
            (root / "app.py").write_text("VERSION = 1\n", encoding="utf-8")
            (root / "docs").mkdir()
            (root / "docs" / "manual.md").write_text("uno\n", encoding="utf-8")
            build = {"context": str(root), "args": {"REQUIREMENTS_FILE": "production.lock"}}
            with patch.object(descargar, "PROJECT_ROOT", root):
                original = descargar.build_fingerprint(build)
                (root / "docs" / "manual.md").write_text("dos\n", encoding="utf-8")
                self.assertEqual(descargar.build_fingerprint(build), original)
                (root / "app.py").write_text("VERSION = 2\n", encoding="utf-8")
                changed_source = descargar.build_fingerprint(build)
                changed_dependency = descargar.build_fingerprint(
                    {"context": str(root), "args": {"REQUIREMENTS_FILE": "other.lock"}}
                )
        self.assertNotEqual(changed_source, original)
        self.assertNotEqual(changed_dependency, changed_source)

    def test_private_package_can_seal_brevo_without_changing_repository_env(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova brevo package ") as temp:
            root = Path(temp)
            source = root / "source.env"
            destination = root / "portable.env"
            source.write_text(
                "SECRET_KEY=synthetic\nPOSTGRES_DB=vinova\nPOSTGRES_USER=vinova\n"
                "POSTGRES_PASSWORD=synthetic-db\nVINOVA_EMAIL_TRANSPORT=mailpit\n",
                encoding="utf-8",
            )
            original = source.read_bytes()
            with patch.dict(
                os.environ,
                {
                    "VINOVA_EMAIL_TRANSPORT": "brevo",
                    "BREVO_SMTP_KEY": "synthetic-brevo-secret",
                    "VINOVA_PUBLIC_BASE_URL": "https://portal.example.com",
                },
                clear=False,
            ):
                build_portable.render_portable_env(source, destination)
            rendered = build_portable.parse_env(destination)
            source_after = source.read_bytes()
        self.assertEqual(source_after, original)
        self.assertEqual(rendered["VINOVA_EMAIL_TRANSPORT"], "brevo")
        self.assertEqual(rendered["BREVO_SMTP_KEY"], "synthetic-brevo-secret")
        self.assertEqual(rendered["VINOVA_PUBLIC_BASE_URL"], "https://portal.example.com")
        self.assertEqual(rendered["VINOVA_NOTIFICATION_EMAIL_PROVIDER"], "django")

    def test_existing_current_images_do_not_build_or_inventory(self) -> None:
        model = {
            "name": "vinova-cns",
            "services": {"web": {"build": {"context": "."}, "image": "vinova-cns-web"}},
        }
        with (
            patch.object(descargar, "compose_model", return_value=model),
            patch.object(descargar, "build_fingerprint", return_value="current"),
            patch.object(descargar, "inspect_image", return_value=self.image("current")),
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
        candidate = self.image("current", "sha256:mail")
        candidate["RepoTags"] = ["vinova-portable-mailpit:old"]
        with (
            patch.object(descargar, "compose_model", return_value=model),
            patch.object(descargar, "build_fingerprint", return_value="current"),
            patch.object(descargar, "inspect_image", return_value=None),
            patch.object(descargar, "local_images", return_value=[candidate]),
            patch.object(descargar, "reuse_compatible_image", return_value=True) as reuse,
            patch.object(descargar, "run") as runner,
        ):
            descargar.ensure_required_images(allow_build=False)
        reuse.assert_called_once()
        runner.assert_not_called()

    def test_stale_image_builds_only_affected_service(self) -> None:
        model = {
            "name": "vinova-cns",
            "services": {
                "web": {"build": {"context": "."}, "image": "vinova-cns-web"},
                "db": {"build": {"context": "docker/postgres"}, "image": "vinova-db"},
            },
        }
        web_probes = iter((self.image("old"), self.image("current"), self.image("current")))

        def probe(target: str) -> dict[str, object] | None:
            return next(web_probes) if target == "vinova-cns-web" else self.image("current", "sha256:db")

        with (
            patch.object(descargar, "compose_model", return_value=model),
            patch.object(descargar, "build_fingerprint", return_value="current"),
            patch.object(descargar, "inspect_image", side_effect=probe),
            patch.object(descargar, "local_images", return_value=[]),
            patch.object(descargar, "reuse_compatible_image", return_value=False),
            patch.object(descargar, "run") as runner,
        ):
            descargar.ensure_required_images(allow_build=True)
        command = runner.call_args_list[0].args[0]
        self.assertEqual(command[-1], "web")
        self.assertNotIn("db", command)

    def test_shared_build_is_compiled_once_then_retagged(self) -> None:
        model = {
            "name": "vinova-cns",
            "services": {
                "web": {"build": {"context": "."}, "image": "vinova-web"},
                "celery_worker": {"build": {"context": "."}, "image": "vinova-worker"},
            },
        }
        probes = iter(
            (
                self.image("old", "sha256:old-web"),
                self.image("old", "sha256:old-worker"),
                self.image("current", "sha256:new"),
                self.image("current", "sha256:new"),
                self.image("current", "sha256:new"),
            )
        )
        with (
            patch.object(descargar, "compose_model", return_value=model),
            patch.object(descargar, "build_fingerprint", return_value="current"),
            patch.object(descargar, "inspect_image", side_effect=lambda _target: next(probes)),
            patch.object(descargar, "local_images", side_effect=[[], [self.image("current", "sha256:new")]]),
            patch.object(descargar, "reuse_compatible_image", side_effect=[False, False, True]),
            patch.object(descargar, "run") as runner,
        ):
            descargar.ensure_required_images(allow_build=True)
        build_commands = [call.args[0] for call in runner.call_args_list if call.args[0][:3] == ["docker", "compose", "build"]]
        self.assertEqual(len(build_commands), 1)

    def test_recovery_rejects_candidate_from_old_source(self) -> None:
        build = {"context": "docker/mailpit"}
        candidate = self.image("old", "sha256:mail")
        candidate["RepoTags"] = ["vinova-portable-mailpit:old"]
        with patch.object(descargar, "dockerfile_identity", return_value=({"mailpit"}, {})), patch.object(
            descargar, "run"
        ) as runner:
            reused = descargar.reuse_compatible_image(
                "mailpit", "vinova-mailpit:local", build, "current", [candidate]
            )
        self.assertFalse(reused)
        runner.assert_not_called()

    def test_recovery_accepts_unique_dangling_image_with_exact_fingerprint(self) -> None:
        candidate = self.image("current", "sha256:dangling")
        candidate["RepoTags"] = []
        candidate["Config"]["Labels"]["org.opencontainers.image.revision"] = "older-commit"
        with (
            patch.object(descargar, "dockerfile_identity", return_value=({"mailpit"}, {})),
            patch.object(descargar, "image_id", return_value="sha256:dangling"),
            patch.object(descargar, "run") as runner,
        ):
            reused = descargar.reuse_compatible_image(
                "mailpit", "vinova-mailpit:local", {}, "current", [candidate]
            )
        self.assertTrue(reused)
        self.assertEqual(runner.call_args.args[0][:2], ["docker", "tag"])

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
