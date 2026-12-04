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


def test_observability_prices_tokens_when_no_cost_was_recorded(client):
    body = {"site_id": "tallowmere", "task_id": "buy-one", "persona_id": "keyboard-only",
            "provider": "fake"}  # fmt: skip
    client.post("/runs", json=body)
    from vanguard import observability
    from vanguard.deps import get_store

    real = get_store()

    class WithTokens:  # the fake model reports no tokens; give each call 1,000 in and 10 out
        def list_runs(self, **kwargs):
            return real.list_runs(**kwargs)

        def steps(self, run_id):
            return [
                step.model_copy(update={"input_tokens": 1000, "output_tokens": 10})
                for step in real.steps(run_id)
            ]

    free = observability.summary(WithTokens(), 1).usage[0]
    paid = observability.summary(WithTokens(), 1, price_of=lambda model: (0.30, 2.50))
    calls = free.agent_calls
    assert free.cost_usd == 0
    assert paid.usage[0].cost_usd == pytest.approx(calls * (1000 * 0.30 + 10 * 2.50) / 1e6)


def test_each_model_has_its_own_price():
    from vanguard.settings import Settings

    settings = Settings(
        price_in_per_mtok=0.30,
        price_out_per_mtok=2.50,
        model_prices={"openai/gpt-oss-120b": (0.33, 0.71)},
    )
    assert settings.price_of("openai/gpt-oss-120b") == (0.33, 0.71)
    assert settings.price_of("gemini-3.5-flash-lite") == (0.30, 2.50)
    assert settings.price_of(None) == (0.30, 2.50)
