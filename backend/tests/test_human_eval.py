"""The blind explanation sample for human rating."""

import asyncio
import csv
import json

from test_agent_loop import KEYS, run  # noqa: F401

from vanguard import human_eval
from vanguard.contracts import EnforcementOption
from vanguard.providers import ScriptedProvider
from vanguard.settings import Settings
from vanguard.store import RunRow, RunStore


def test_export_is_blind_and_covers_every_mode(tmp_path):
    store = RunStore(f"sqlite:///{tmp_path / 's.db'}")
    store.create_schema()
    summary = run(store, "keyboard-only", [EnforcementOption.GATE], KEYS)
    with store._session() as session, session.begin():
        session.get(RunRow, summary.id).batch_id = "x"
    out = tmp_path / "explanations"
    result = asyncio.run(human_eval.export(store, ["x"], out, 5, ScriptedProvider(), Settings()))
    assert result["runs"] == 1 and result["items"] == 3
    items = json.loads((out / "items.json").read_text("utf-8"))
    key = json.loads((out / "key.json").read_text("utf-8"))
    assert {k["mode"] for k in key.values()} == {"template", "llm", "checked"}
    assert all(set(item) == {"id", "facts", "text"} for item in items)  # no mode leaks
    rows = list(csv.reader((out / "ratings-template.csv").open(encoding="utf-8")))
    assert rows[0] == ["id", "correct", "complete", "clear", "notes"] and len(rows) == 4


def test_report_agreement_and_mode_means(tmp_path):
    folder = tmp_path / "explanations"
    folder.mkdir()
    key = {"x001": {"mode": "template"}, "x002": {"mode": "llm"}, "x003": {"mode": "checked"}}
    (folder / "key.json").write_text(json.dumps(key), encoding="utf-8")
    for name, rows in {
        "a": [(3, 3, 2), (2, 3, 3), (3, 2, 3)],
        "b": [(3, 3, 2), (2, 2, 3), (3, 2, 3)],
    }.items():
        with (tmp_path / f"{name}.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["id", "correct", "complete", "clear", "notes"])
            for item_id, scores in zip(key, rows, strict=True):
                writer.writerow([item_id, *scores, ""])
    text = human_eval.report(folder, tmp_path / "a.csv", tmp_path / "b.csv")
    assert "3 items rated by both raters" in text
    assert "| correct | 1.00 | 100% |" in text
    assert "| llm | 1 |" in text
