# -*- coding: utf-8 -*-
"""ES: Pruebas unitarias seguras del instalador portable.

EN: Safe unit tests for the portable installer.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import instalador


class InstallerSelfTest(unittest.TestCase):
    """ES: Cubre fallos antes de invocar Docker. EN: Covers failures before invoking Docker."""

    def test_choose_port_skips_reserved_and_occupied(self) -> None:
        with patch.object(instalador, "port_available", side_effect=lambda value: value == 8090):
            self.assertEqual(instalador.choose_port(8088, (8089,)), 8090)

    def test_integrity_detects_corruption(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova portable ") as temp:
            root = Path(temp)
            payload = root / "payload.bin"
            payload.write_bytes(b"correcto")
            manifest = {"files": {"payload.bin": hashlib.sha256(b"otro").hexdigest()}}
            (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            with patch.object(instalador, "ROOT", root), patch.object(instalador, "MANIFEST_FILE", root / "manifest.json"):
                with self.assertRaises(instalador.InstallError):
                    instalador.verify_integrity()

    def test_integrity_accepts_path_with_spaces(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova portable ") as temp:
            root = Path(temp)
            payload = root / "archivo con espacios.bin"
            payload.write_bytes(b"vinova")
            manifest = {"files": {payload.name: hashlib.sha256(b"vinova").hexdigest()}}
            (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            with patch.object(instalador, "ROOT", root), patch.object(instalador, "MANIFEST_FILE", root / "manifest.json"):
                self.assertEqual(instalador.verify_integrity(), manifest)

    def test_docker_missing_has_concrete_message(self) -> None:
        with patch.object(instalador, "executable", return_value=None):
            ready, detail = instalador.docker_ready()
        self.assertFalse(ready)
        self.assertIn("no está instalado", detail)

    def test_volume_names_are_project_scoped(self) -> None:
        self.assertEqual(instalador.volume_name("vinova-lab", "postgres_data"), "vinova-lab_postgres_data")

    def test_volume_creation_sets_compose_ownership_labels(self) -> None:
        with patch.object(instalador, "run") as runner:
            instalador.prepare_storage("vinova-lab", {"storage_restored": True})
        first = runner.call_args_list[0].args[0]
        self.assertIn("com.docker.compose.project=vinova-lab", first)
        self.assertIn("com.docker.compose.volume=postgres_data", first)

    def test_runtime_environment_does_not_change_sealed_environment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova portable ") as temp:
            root = Path(temp)
            sealed = root / ".env"
            runtime = root / ".env.runtime"
            sealed.write_text("SECRET_KEY=preservada\nVINOVA_HTTP_PORT=8088\n", encoding="utf-8")
            original = sealed.read_bytes()
            with patch.object(instalador, "ENV_FILE", sealed), patch.object(instalador, "RUNTIME_ENV_FILE", runtime):
                values = instalador.load_env()
                values["VINOVA_HTTP_PORT"] = "8089"
                instalador.save_runtime_env(values)
            self.assertEqual(sealed.read_bytes(), original)
            self.assertIn("VINOVA_HTTP_PORT=8089", runtime.read_text(encoding="utf-8"))

    def test_brevo_runtime_preserves_secret_and_adds_public_host(self) -> None:
        env = {
            "VINOVA_ENVIRONMENT": "portable",
            "DJANGO_SETTINGS_MODULE": "config.settings.portable",
            "VINOVA_QA_PROFILE_LOGIN_ENABLED": "True",
            "VINOVA_QA_PROFILE_ACCOUNTS": "cliente=qa-cliente",
            "VINOVA_EMAIL_TRANSPORT": "brevo",
            "BREVO_SMTP_KEY": "synthetic-secret",
            "VINOVA_PUBLIC_BASE_URL": "https://portal.example.com",
        }
        state = {"installed": True, "http_port": 8088, "mailpit_port": 8026}
        with patch.object(instalador, "save_runtime_env") as save_runtime, patch.object(instalador, "save_state"):
            configured = instalador.configure_ports(state, env)
        self.assertIn("portal.example.com", configured["ALLOWED_HOSTS"])
        self.assertIn("https://portal.example.com", configured["CSRF_TRUSTED_ORIGINS"])
        self.assertEqual(configured["BREVO_SMTP_KEY"], "synthetic-secret")
        save_runtime.assert_called_once()

    def test_brevo_runtime_rejects_private_origin(self) -> None:
        env = {
            "VINOVA_ENVIRONMENT": "portable",
            "DJANGO_SETTINGS_MODULE": "config.settings.portable",
            "VINOVA_QA_PROFILE_LOGIN_ENABLED": "True",
            "VINOVA_QA_PROFILE_ACCOUNTS": "cliente=qa-cliente",
            "VINOVA_EMAIL_TRANSPORT": "brevo",
            "BREVO_SMTP_KEY": "synthetic-secret",
            "VINOVA_PUBLIC_BASE_URL": "https://127.0.0.1",
        }
        state = {"installed": True, "http_port": 8088, "mailpit_port": 8026}
        with patch.object(instalador, "save_runtime_env"), patch.object(instalador, "save_state"):
            with self.assertRaisesRegex(instalador.InstallError, "HTTPS pública"):
                instalador.configure_ports(state, env)

    def test_mode_detects_complete_portable_before_repository(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova mode ") as temp:
            root = Path(temp)
            manifest = root / "manifest.json"
            manifest.write_text("{}", encoding="utf-8")
            with patch.object(instalador, "ROOT", root), patch.object(instalador, "MANIFEST_FILE", manifest):
                self.assertEqual(instalador.installation_mode(), "portable")

    def test_mode_detects_repository_zip_without_manifest(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova repo ") as temp:
            repository = Path(temp)
            portable = repository / "portable"
            portable.mkdir()
            for relative in ("manage.py", "docker-compose.yml", "descargar.py", "iniciar.py"):
                (repository / relative).touch()
            with (
                patch.object(instalador, "ROOT", portable),
                patch.object(instalador, "REPOSITORY_ROOT", repository),
                patch.object(instalador, "MANIFEST_FILE", portable / "manifest.json"),
            ):
                self.assertEqual(instalador.installation_mode(), "repository")

    def test_mode_rejects_incomplete_copy(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova incomplete ") as temp:
            root = Path(temp)
            with (
                patch.object(instalador, "ROOT", root),
                patch.object(instalador, "REPOSITORY_ROOT", root.parent),
                patch.object(instalador, "MANIFEST_FILE", root / "manifest.json"),
            ):
                self.assertEqual(instalador.installation_mode(), "incomplete")

    def test_offline_manifest_requires_build_fingerprints(self) -> None:
        with self.assertRaisesRegex(instalador.InstallError, "identidades de build"):
            instalador.load_images({"images": []})

    def test_matching_offline_image_avoids_tar_reload(self) -> None:
        image = {
            "tag": "vinova-portable-web:lite-pro-current",
            "id": "sha256:current",
            "labels": {"io.vinova.build.fingerprint": "current-inputs"},
        }
        manifest = {
            "images": [image],
            "image_fingerprints": {image["tag"]: "current-inputs"},
        }
        with (
            patch.object(
                instalador,
                "run",
                return_value=Mock(returncode=0, stdout="sha256:current\n"),
            ) as runner,
            patch.object(instalador, "verify_image_labels") as verify_labels,
            patch.object(instalador.subprocess, "Popen") as loader,
        ):
            instalador.load_images(manifest)
        self.assertEqual(runner.call_count, 2)
        verify_labels.assert_called_once_with(image)
        loader.assert_not_called()

    def test_bat_forwards_noninteractive_command(self) -> None:
        contents = (Path(__file__).resolve().parent / "INSTALAR-VINOVA.bat").read_text(
            encoding="utf-8-sig"
        )
        self.assertIn("instalador.py %*", contents)

    def test_only_email_runtime_services_receive_outbound_network(self) -> None:
        contents = (Path(__file__).resolve().parent / "docker-compose.yml").read_text(encoding="utf-8")

        def service_block(name: str, next_name: str) -> str:
            return contents.split(f"  {name}:\n", 1)[1].split(f"\n  {next_name}:\n", 1)[0]

        expected = "    networks:\n      - backend\n      - outbound"
        self.assertIn(expected, service_block("web", "celery_worker"))
        self.assertIn(expected, service_block("celery_worker", "celery_beat"))
        self.assertNotIn("outbound", service_block("db", "redis"))
        self.assertNotIn("outbound", service_block("redis", "mailpit"))
        self.assertIn("  backend:\n    internal: true", contents)

    def test_restore_empty_database_is_transactional(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova restore ") as temp:
            root = Path(temp)
            database_dir = root / "database"
            database_dir.mkdir()
            (database_dir / "vinova.dump").write_bytes(b"dump")
            state: dict[str, object] = {}
            runner = Mock()
            with (
                patch.object(instalador, "ROOT", root),
                patch.object(instalador, "database_snapshot", side_effect=[(0, 0), (120, 4)]),
                patch.object(instalador, "database_scalar", return_value="1"),
                patch.object(instalador, "compose"),
                patch.object(instalador, "run", runner),
                patch.object(instalador, "save_state"),
            ):
                instalador.restore_database("vinova-test", state, {"POSTGRES_USER": "vinova", "POSTGRES_DB": "vinova"})
            restore_command = runner.call_args.args[0]
            self.assertIn("--single-transaction", restore_command)
            self.assertEqual(state["database_restore_action"], "restored")

    def test_restore_preserves_database_with_operational_data(self) -> None:
        state: dict[str, object] = {}
        with (
            patch.object(instalador, "database_snapshot", return_value=(120, 8)),
            patch.object(instalador, "save_state") as save_state,
            patch.object(instalador, "run") as runner,
        ):
            with tempfile.TemporaryDirectory(prefix="vinova preserve ") as temp:
                root = Path(temp)
                (root / "database").mkdir()
                (root / "database" / "vinova.dump").touch()
                with patch.object(instalador, "ROOT", root):
                    instalador.restore_database(
                        "vinova-test", state, {"POSTGRES_USER": "vinova", "POSTGRES_DB": "vinova"}
                    )
        runner.assert_not_called()
        save_state.assert_called_once()
        self.assertEqual(state["database_restore_action"], "preserved_existing")

    def test_interrupted_restore_does_not_mark_database_complete(self) -> None:
        state: dict[str, object] = {}
        with tempfile.TemporaryDirectory(prefix="vinova interrupted ") as temp:
            root = Path(temp)
            (root / "database").mkdir()
            (root / "database" / "vinova.dump").touch()
            with (
                patch.object(instalador, "ROOT", root),
                patch.object(instalador, "database_snapshot", return_value=(0, 0)),
                patch.object(instalador, "database_scalar", return_value="1"),
                patch.object(instalador, "compose"),
                patch.object(instalador, "run", side_effect=instalador.InstallError("interrumpido")),
            ):
                with self.assertRaises(instalador.InstallError):
                    instalador.restore_database(
                        "vinova-test", state, {"POSTGRES_USER": "vinova", "POSTGRES_DB": "vinova"}
                    )
        self.assertNotIn("database_restored", state)


if __name__ == "__main__":
    unittest.main(verbosity=2)
