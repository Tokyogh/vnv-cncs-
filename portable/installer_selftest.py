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

    def setUp(self) -> None:
        # ES: Aísla el estado y el entorno de ejecución reales: ninguna prueba puede escribir en la instalación.
        # EN: Isolates the real state and runtime env: no test can write into the installation.
        sandbox = tempfile.TemporaryDirectory(prefix="vinova selftest ")
        self.addCleanup(sandbox.cleanup)
        for name, filename in (("STATE_FILE", ".vinova-portable-state.json"), ("RUNTIME_ENV_FILE", ".env.runtime")):
            patcher = patch.object(instalador, name, Path(sandbox.name) / filename)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_choose_port_skips_reserved_and_occupied(self) -> None:
        with patch.object(instalador, "port_available", side_effect=lambda value: value == 8090):
            self.assertEqual(instalador.choose_port(8088, (8089,)), 8090)

    def test_integrity_detects_corruption(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova portable ") as temp:
            root = Path(temp)
            payload = root / "payload.bin"
            payload.write_bytes(b"correcto")
            manifest = {"source_commit": "a" * 40, "images": [{}] * 5, "files": {"payload.bin": hashlib.sha256(b"otro").hexdigest()}}
            (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            with (
                patch.object(instalador, "ROOT", root),
                patch.object(instalador, "MANIFEST_FILE", root / "manifest.json"),
                patch.object(instalador, "RELEASE_ASSETS_FILE", root / "release-assets.json"),
            ):
                with self.assertRaisesRegex(instalador.InstallError, "suma inválida"):
                    instalador.verify_integrity()

    def test_integrity_accepts_path_with_spaces(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova portable ") as temp:
            root = Path(temp)
            payload = root / "archivo con espacios.bin"
            payload.write_bytes(b"vinova")
            manifest = {"source_commit": "a" * 40, "images": [{}] * 5, "files": {payload.name: hashlib.sha256(b"vinova").hexdigest()}}
            (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            with (
                patch.object(instalador, "ROOT", root),
                patch.object(instalador, "MANIFEST_FILE", root / "manifest.json"),
                patch.object(instalador, "RELEASE_ASSETS_FILE", root / "release-assets.json"),
            ):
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
        # ES: Antes de crear se consulta si el volumen existe (para no pisar datos). EN: Existence is checked first.
        first = next(call.args[0] for call in runner.call_args_list if call.args[0][:3] == ["docker", "volume", "create"])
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

    def test_clean_pc_loads_package_images_even_with_stale_local_build_state(self) -> None:
        image = {
            "tag": "vinova-portable-web:lite-pro-current",
            "id": "sha256:package",
            "labels": {"io.vinova.build.fingerprint": "pkg", "org.opencontainers.image.revision": "c" * 40},
        }
        manifest = {"source_commit": "c" * 40, "images": [image], "image_fingerprints": {image["tag"]: "pkg"}}
        loaded = {"done": False}

        def fake_run(command, **_kwargs):
            if command[:3] == ["docker", "image", "inspect"]:
                current = "sha256:package" if loaded["done"] else ""
                return Mock(returncode=0 if current else 1, stdout=current)
            return Mock(returncode=0, stdout="")

        process = Mock()
        process.wait.side_effect = lambda: loaded.update(done=True) or 0
        with tempfile.TemporaryDirectory(prefix="vinova clean ") as temp:
            root = Path(temp)
            (root / "vinova-images.tar").write_bytes(b"tar")
            with (
                patch.object(instalador, "ROOT", root),
                patch.object(instalador, "run", side_effect=fake_run),
                patch.object(instalador, "verify_image_labels"),
                patch.object(instalador, "ensure_free_space"),
                patch.object(instalador.subprocess, "Popen", return_value=process) as loader,
            ):
                instalador.load_images(manifest, {"local_build": {"image_id": "sha256:otra-pc"}})
        loader.assert_called_once()

    def test_release_zip_with_dot_prefix_is_accepted(self) -> None:
        import zipfile

        with tempfile.TemporaryDirectory(prefix="vinova zip ") as temp:
            root = Path(temp)
            archive = root / "data.zip"
            with zipfile.ZipFile(archive, "w") as bundle:
                bundle.writestr("./", b"")
                bundle.writestr("./.env", b"SECRET_KEY=x\n")
                bundle.writestr("./database/vinova.dump", b"dump")
                bundle.writestr("./evidence/qa_reports/r.txt", b"ok")
            target = root / "portable"
            target.mkdir()
            with patch.object(instalador, "ROOT", target):
                instalador.extract_release_data(archive)
            self.assertEqual((target / "database" / "vinova.dump").read_bytes(), b"dump")
            self.assertTrue((target / ".env").is_file())

    def test_release_zip_rejects_traversal(self) -> None:
        for name in ("../evil.txt", "./../evil.txt", "/abs.txt", "C:/win.txt", "storage/../../x"):
            with self.assertRaises(instalador.InstallError):
                instalador._release_member_parts(name)

    def test_dump_in_backups_folder_is_used(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova backups ") as temp:
            root = Path(temp)
            (root / "backups").mkdir()
            (root / "backups" / "vinova.dump").write_bytes(b"dump")
            with patch.object(instalador, "ROOT", root):
                self.assertEqual(instalador.find_dump(), root / "backups" / "vinova.dump")
                (root / "database").mkdir()
                (root / "database" / "vinova.dump").write_bytes(b"newer")
                self.assertEqual(instalador.find_dump(), root / "database" / "vinova.dump")

    def test_image_parts_ignore_interrupted_downloads(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova parts ") as temp:
            root = Path(temp)
            for name in ("vinova-images.tar.part", "vinova-images.tar.descarga", "vinova-images.tar.part1", "vinova-images.tar.part2"):
                (root / name).write_bytes(b"x")
            with patch.object(instalador, "ROOT", root):
                self.assertEqual(
                    [path.name for path in instalador.image_archive_parts()],
                    ["vinova-images.tar.part1", "vinova-images.tar.part2"],
                )

    def test_missing_tag_is_recovered_from_identical_image(self) -> None:
        image = {"tag": "vinova-portable-mailpit:lite-pro-current", "id": "sha256:mailpit"}
        calls: list[list[str]] = []

        def fake_run(command, **_kwargs):
            calls.append(command)
            if command[:3] == ["docker", "image", "inspect"]:
                return Mock(returncode=0, stdout="sha256:mailpit\n")
            return Mock(returncode=0, stdout="")

        with patch.object(instalador, "run", side_effect=fake_run):
            self.assertTrue(instalador.retag_by_id(image))
        self.assertIn(["docker", "tag", "sha256:mailpit", image["tag"]], calls)

    def test_qa_accounts_do_not_count_as_operational_data(self) -> None:
        answers = {
            "select count(*) from pg_tables where schemaname='public'": "80",
            "select to_regclass('public.accounts_user') is not null": "t",
        }

        def fake_scalar(_project, _env, _database, sql):
            if sql in answers:
                return answers[sql]
            if "NOT LIKE 'qa-%'" in sql:
                return "0"
            return "f"

        with patch.object(instalador, "database_scalar", side_effect=fake_scalar):
            tables, substantive = instalador.database_snapshot("p", {"POSTGRES_DB": "vinova_pro"})
        self.assertEqual((tables, substantive), (80, 0))

    def _run_app_init_with_exit(self, exit_code: int) -> tuple[list[tuple[str, ...]], list[list[str]]]:
        """ES: Simula app_init que termina al instante con el código dado. EN: Simulates an instantly-exiting app_init."""
        compose_calls: list[tuple[str, ...]] = []
        run_calls: list[list[str]] = []

        def fake_compose(_project, *arguments, **_kwargs):
            compose_calls.append(arguments)
            if arguments[:1] == ("ps",):
                return Mock(stdout="cid-app-init\n", stderr="")
            if arguments[:1] == ("logs",):
                return Mock(stdout="Traceback: fallo simulado de migrate\n", stderr="")
            return Mock(stdout="", stderr="")

        def fake_run(command, **_kwargs):
            run_calls.append(command)
            if command[:2] == ["docker", "inspect"]:
                # ES: Ya terminó antes del primer sondeo. EN: Already exited before the first poll.
                return Mock(stdout=f"exited|{exit_code}|none\n", stderr="")
            return Mock(stdout="", stderr="")

        with (
            patch.object(instalador, "compose", side_effect=fake_compose),
            patch.object(instalador, "run", side_effect=fake_run),
            patch.object(instalador.time, "sleep", side_effect=AssertionError("no debe esperar en bucle")),
        ):
            instalador.run_app_init("vinova-test")
        return compose_calls, run_calls

    def test_app_init_exiting_instantly_with_code_0_does_not_hang(self) -> None:
        compose_calls, run_calls = self._run_app_init_with_exit(0)
        up_call = next(call for call in compose_calls if call[:1] == ("up",))
        self.assertIn("--no-start", up_call)
        self.assertNotIn("-d", up_call)
        self.assertIn(["docker", "start", "cid-app-init"], run_calls)

    def test_app_init_exiting_instantly_with_code_1_fails_with_log(self) -> None:
        with self.assertLogs(level="ERROR") as captured:
            with self.assertRaises(instalador.InstallError) as raised:
                self._run_app_init_with_exit(1)
        self.assertIn("app_init terminó con código 1", str(raised.exception))
        self.assertIn("fallo simulado de migrate", "\n".join(captured.output))

    def _package_with_stale_descriptor(self, root: Path) -> None:
        payload = root / "instalador.py"
        payload.write_bytes(b"print('ok')\n")
        (root / "vinova-images.tar").write_bytes(b"tar")
        manifest = {"source_commit": "b" * 40, "images": [{}] * 5, "files": {"instalador.py": hashlib.sha256(payload.read_bytes()).hexdigest()}}
        (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        descriptor = {"source_commit": "a" * 40, "release_revision": 15, "assets": [
            {"kind": "image_tar", "name": "vinova-images.tar", "sha256": "0" * 64, "bytes": 3},
            {"kind": "data_zip", "name": "vinova-portable-data-aaaaaaaa.zip", "sha256": "1" * 64, "bytes": 3},
        ]}
        (root / "release-assets.json").write_text(json.dumps(descriptor), encoding="utf-8")

    def test_copied_package_folder_ignores_stale_descriptor_offline(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova usb ") as temp:
            root = Path(temp)
            self._package_with_stale_descriptor(root)
            with (
                patch.object(instalador, "ROOT", root),
                patch.object(instalador, "MANIFEST_FILE", root / "manifest.json"),
                patch.object(instalador, "RELEASE_ASSETS_FILE", root / "release-assets.json"),
                patch.object(instalador, "LOCAL_PACKAGE_AUTHORITATIVE", False),
                patch.object(instalador, "_validated_release_descriptor", side_effect=lambda value: value),
                patch.object(instalador, "download_release_asset", side_effect=AssertionError("no debe descargar")),
            ):
                self.assertFalse(instalador.hydrate_repository_release(refreshed=False))
                self.assertEqual(instalador.verify_integrity()["source_commit"], "b" * 40)

    def test_newer_online_descriptor_still_updates_copied_package(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vinova update ") as temp:
            root = Path(temp)
            self._package_with_stale_descriptor(root)
            with (
                patch.object(instalador, "ROOT", root),
                patch.object(instalador, "MANIFEST_FILE", root / "manifest.json"),
                patch.object(instalador, "RELEASE_ASSETS_FILE", root / "release-assets.json"),
                patch.object(instalador, "LOCAL_PACKAGE_AUTHORITATIVE", False),
                patch.object(instalador, "_validated_release_descriptor", side_effect=lambda value: value),
                patch.object(instalador, "ensure_free_space"),
                patch.object(instalador, "download_release_asset", side_effect=instalador.InstallError("descarga")) as download,
            ):
                with self.assertRaises(instalador.InstallError):
                    instalador.hydrate_repository_release(refreshed=True)
            download.assert_called()

    def test_local_health_check_ignores_proxy_environment(self) -> None:
        import http.server
        import os
        import threading

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                body = b'{"status": "ok"}'
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_args) -> None:
                return

        server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        # ES: Proxy inexistente, como en una red escolar sin salida. EN: Dead proxy, as on a school network.
        dead = {key: "http://127.0.0.1:9" for key in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy")}
        with patch.dict(os.environ, {**dead, "NO_PROXY": "", "no_proxy": ""}):
            status, payload = instalador.http_json(f"http://127.0.0.1:{server.server_address[1]}/health/ready/")
        self.assertEqual((status, payload), (200, {"status": "ok"}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
