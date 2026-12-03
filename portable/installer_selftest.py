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
from unittest.mock import patch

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


if __name__ == "__main__":
    unittest.main(verbosity=2)
