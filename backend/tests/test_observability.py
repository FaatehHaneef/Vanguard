"""Observability summary and the prompt versions recorded with each run."""

import pytest
from fastapi.testclient import TestClient

from vanguard.settings import get_settings


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("VANGUARD_DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setenv("VANGUARD_EXECUTOR", "fake")
    monkeypatch.setenv("VANGUARD_ENABLED_PROVIDERS", '["fake"]')
    get_settings.cache_clear()
    from vanguard.api import app

    with TestClient(app) as client:
        yield client
    get_settings.cache_clear()


def test_runs_record_their_prompt_versions(client):
    body = {"site_id": "tallowmere", "task_id": "buy-one", "persona_id": "keyboard-only",
            "provider": "fake"}  # fmt: skip
    run_id = client.post("/runs", json=body).json()["id"]
    versions = client.get(f"/runs/{run_id}").json()["config"]["prompt_versions"]
    assert versions["agent"].startswith("agent-v")
    assert set(versions) == {"agent", "verifier", "explanation"}


def test_observability_summarises_calls(client):
    body = {"site_id": "tallowmere", "task_id": "buy-one", "persona_id": "keyboard-only",
            "provider": "fake"}  # fmt: skip
    client.post("/runs", json=body)
    data = client.get("/observability", params={"hours": 1}).json()
    assert data["runs"] == 1 and data["failed_runs"] == 0
    [usage] = data["usage"]
    assert usage["agent_calls"] >= 1 and usage["prompt_version"].startswith("agent-v")
    assert usage["latency_p95_ms"] >= usage["latency_p50_ms"] >= 0
