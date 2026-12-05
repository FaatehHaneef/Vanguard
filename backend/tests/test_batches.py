import asyncio

import pytest
from test_api import client  # noqa: F401  (fixture)

from vanguard import batch
from vanguard.contracts import BatchRequest
from vanguard.settings import Settings
from vanguard.store import RunStore


@pytest.fixture
def setup(tmp_path):
    settings = Settings(
        database_url=f"sqlite:///{tmp_path / 'b.db'}",
        executor="fake",
        enabled_providers=["fake"],
        screenshots=False,
    )
    store = RunStore(settings.database_url)
    store.create_schema()
    return settings, store


def request(**overrides) -> BatchRequest:
    body = dict(
        site_id="tallowmere",
        task_ids=["buy-one"],
        persona_ids=["keyboard-only", "unrestricted"],
        provider="fake",
        repeats=2,
        max_steps=6,
    )
    body.update(overrides)
    return BatchRequest(**body)


def test_batch_runs_every_group_and_resumes(setup):
    settings, store = setup
    req = batch.prepare(request(), settings)
    partial = asyncio.run(batch.run_batch(req, settings, store, max_runs=3))
    assert partial.stopped == "run cap reached" and partial.remaining == 5
    # Balanced: the three runs went to three different groups.
    assert sorted(g.done for g in partial.groups) == [0, 1, 1, 1]
    final = asyncio.run(batch.run_batch(req, settings, store))
    assert final.remaining == 0 and final.stopped is None
    assert all(g.done == 2 for g in final.groups)
    assert len(store.list_runs(req.batch_id)) == 8  # nothing repeated


def test_preview_personas_only_get_prompt_only_groups(setup, monkeypatch):
    # No built-in persona is a preview any more; a custom one from the studio can be.
    from vanguard import catalog
    from vanguard.contracts import PersonaStatus

    real = catalog.persona

    def persona(persona_id):
        spec = real(persona_id)
        if persona_id == "screen-reader":
            return spec.model_copy(update={"status": PersonaStatus.PREVIEW})
        return spec

    monkeypatch.setattr(catalog, "persona", persona)
    settings, store = setup
    req = batch.prepare(request(persona_ids=["screen-reader", "keyboard-only"]), settings)
    groups = batch.targets_for(req)
    assert [(p, o) for _, p, o in groups] == [
        ("screen-reader", ("prompt_only",)),
        ("keyboard-only", ("prompt_only",)),
        ("keyboard-only", ("gate",)),
    ]


def test_conditions_reach_every_run(setup):
    settings, store = setup
    req = batch.prepare(request(conditions=["mobile"], repeats=1), settings)
    asyncio.run(batch.run_batch(req, settings, store))
    assert all(r.config.conditions == ["mobile"] for r in store.list_runs(req.batch_id))


def test_batch_api(client):  # noqa: F811
    body = request().model_dump(mode="json")
    created = client.post("/batches", json=body)
    assert created.status_code == 202
    batch_id = created.json()["batch_id"]
    status = client.get(f"/batches/{batch_id}").json()
    assert status["remaining"] == 0
    assert [b["batch_id"] for b in client.get("/batches").json()] == [batch_id]
    assert len(client.get(f"/batches/{batch_id}/metrics").json()) == 4
    assert client.get("/batches/nope").status_code == 404
