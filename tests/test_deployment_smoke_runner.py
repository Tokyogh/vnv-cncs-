from __future__ import annotations

import json
import pytest

from scripts import run_deployment_smoke as runner
from tests.deployment_smoke.helpers.models import CheckResult, RunState, SmokeConfig
from tests.deployment_smoke.helpers.security import redact


def test_closed_scenario_contract_rejects_commas():
    with pytest.raises(ValueError, match="comas"):
        runner.normalize_scenarios(["auth,health"], "production")


def test_production_rejects_write_mode(monkeypatch):
    monkeypatch.delenv("VINOVA_SMOKE_ALLOW_WRITE", raising=False)
    args = runner.build_parser().parse_args(
        ["https://example.com", "--mode", "production", "--write-tests", "--scenario", "customers"]
    )
    with pytest.raises(runner.ConfigurationError, match="Producción"):
        runner.validate_config(args)


def test_staging_requires_environment_write_authorization(monkeypatch):
    monkeypatch.delenv("VINOVA_SMOKE_ALLOW_WRITE", raising=False)
    args = runner.build_parser().parse_args(
        [
            "https://staging.example.com",
            "--mode",
            "staging",
            "--write-tests",
            "--cleanup",
            "--scenario",
            "customers",
            "--username",
            "smoke",
            "--password",
            "secret",
        ]
    )
    with pytest.raises(runner.ConfigurationError, match="VINOVA_SMOKE_ALLOW_WRITE"):
        runner.validate_config(args)


def test_report_is_generated_for_invalid_arguments(tmp_path, monkeypatch):
    monkeypatch.setenv("VINOVA_SMOKE_REPORT_DIR", str(tmp_path))
    exit_code = runner.main(["not-a-url"])
    assert exit_code == 2
    summaries = list(tmp_path.glob("deployment-smoke-*/summary.json"))
    assert len(summaries) == 1
    payload = json.loads(summaries[0].read_text(encoding="utf-8"))
    assert payload["status"] == "failed"
    assert payload["exit_code"] == 2


def test_summary_contract_and_redaction(tmp_path):
    config = SmokeConfig(
        base_url="https://example.com",
        mode="production",
        scenarios=["tls"],
        report_root=tmp_path,
        run_id="abcdef123456",
    )
    state = RunState(config=config, output_dir=tmp_path / "result")
    state.add(CheckResult(code="tls.ok", scenario="tls", title="TLS", status="passed", message="ok"))
    summary = state.write_summary()
    payload = json.loads(summary.read_text(encoding="utf-8"))
    assert payload["source_version"] == "1.0.0"
    assert payload["deployment_ready"] is True
    assert redact("password=supersecret", ["supersecret"]) == "password=[REDACTED]"


def test_missing_browser_dependency_generates_summary(tmp_path, monkeypatch):
    monkeypatch.setenv("VINOVA_SMOKE_REPORT_DIR", str(tmp_path))

    def fail_enter(self):  # noqa: ANN001
        raise runner.BrowserDependencyError("Navegador Playwright no instalado")

    monkeypatch.setattr(runner.BrowserSession, "__enter__", fail_enter)
    exit_code = runner.main(["https://example.com", "--scenario", "public"])

    assert exit_code == 3
    summaries = list(tmp_path.rglob("summary.json"))
    assert len(summaries) == 1
    payload = json.loads(summaries[0].read_text(encoding="utf-8"))
    assert payload["exit_code"] == 3
    assert payload["checks"][0]["code"] == "runner.dependencies"
