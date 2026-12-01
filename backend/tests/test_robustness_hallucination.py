"""The hallucination report (vanguard.evaluation.hallucination) on hand-made explanations."""

import json
from datetime import UTC, datetime

import pytest

from vanguard import catalog
from vanguard.checker import RunLeakage
from vanguard.contracts import EnforcementOption, RunConfig, RunOutcome, RunStatus, RunSummary
from vanguard.evaluation import hallucination
from vanguard.evaluation.__main__ import main
from vanguard.explain import build_facts, builtin_explanation

FACTS = {
    "persona": {"name": "Knock", "standsFor": "keyboard users", "validated": True},
    "task": "Report a pothole on Mill Lane.",
    "outcome": "gave up",
    "steps": 7,
    "refusedSteps": 0,
    "stepsThatBrokeALimit": 0,
    "findings": [
        {"index": 0, "kind": "known barrier on this task", "note": "the map is mouse only"}
    ],
}


def item(story, headline="Knock gave up", notes=None, facts=FACTS, mode="llm"):
    explanation = {"headline": headline, "story": story, "notes": notes or []}
    text, indexes = hallucination._text(explanation)
    return hallucination.Item("x", mode, facts, text, indexes)


def issues(story, **kwargs):
    return hallucination.check(item(story, **kwargs)).issues


def test_a_faithful_explanation_has_no_issues():
    assert issues("Knock tried to report a pothole and gave up after 7 steps.") == {}


@pytest.mark.parametrize(
    ("story", "kind", "found"),
    [
        ("Knock gave up after 9 steps.", "number", ["9"]),
        ("Knock tried three times and gave up.", "number", ["three"]),
        ("Knock completed the report.", "success", ["completed"]),
        ("Knock gave up and then got stuck.", "failure", ["got stuck"]),
        ("Vanguard blocked the mouse and Knock gave up.", "refusal", ["blocked"]),
        ("Knock broke a limit and gave up.", "limit", ["broke a limit"]),
        ("This preview persona gave up.", "preview", ["preview"]),
    ],
)
def test_each_check(story, kind, found):
    assert issues(story)[kind] == found


def test_one_as_a_pronoun_is_not_a_number():
    assert "number" not in issues("Knock gave up on the one form that mattered.")
    assert issues("Knock gave up after one step.")["number"] == ["one"]


def test_negated_success_is_not_a_claim():
    assert "success" not in issues("Knock could not complete the report and gave up.")
    assert "success" not in issues("Knock was never able to finish and gave up.")


def test_text_copied_from_the_facts_is_not_a_claim():
    facts = dict(
        FACTS, findings=[{"index": 0, "kind": "known", "note": "H1 refused the map clicks"}]
    )
    assert "refusal" not in issues("Knock gave up. H1 refused the map clicks", facts=facts)


def test_claims_that_match_the_facts_are_allowed():
    facts = dict(FACTS, outcome="completed the task", refusedSteps=2, stepsThatBrokeALimit=1)
    story = "Knock completed the task; 2 actions were refused and one step broke a limit."
    assert issues(story, headline="Knock completed the task", facts=facts) == {}
    unvalidated = dict(FACTS, persona=dict(FACTS["persona"], validated=False))
    assert "preview" not in issues("Knock gave up. A preview persona.", facts=unvalidated)


def test_notes_for_findings_that_do_not_exist():
    found = issues("Knock gave up.", notes=[{"index": 0, "why": "x"}, {"index": 3, "why": "y"}])
    assert found == {"finding": ["3"]}


def test_the_template_never_hallucinates():
    """The built-in template is written from the facts, so it must pass every check."""
    for outcome in RunOutcome:
        summary = RunSummary(
            id="r1",
            config=RunConfig(
                site_id="riverside",
                task_id="rc-report-pothole",
                persona_id="keyboard-only",
                enforcement=[EnforcementOption.GATE],
            ),
            status=RunStatus.FINISHED,
            outcome=outcome,
            created_at=datetime(2026, 12, 1, tzinfo=UTC),
        )
        for persona_id in ("keyboard-only", "first-time"):
            facts = build_facts(
                summary,
                [],
                RunLeakage(run_id="r1", steps=[]),
                catalog.persona(persona_id),
                catalog.task("rc-report-pothole"),
            )
            written = builtin_explanation(facts).model_dump()
            text, indexes = hallucination._text(written)
            checked = hallucination.check(hallucination.Item("t", "template", facts, text, indexes))
            assert checked.issues == {}, (outcome, persona_id, checked.issues)


def test_load_and_report(tmp_path, monkeypatch):
    records = [
        {"id": "a", "mode": "llm", "facts": FACTS, "explanation": {"headline": "Knock gave up",
         "story": "Knock gave up after 9 steps.", "notes": []}},
        {"id": "b", "mode": "checked", "facts": FACTS, "explanation": {"headline": "Knock gave up",
         "story": "Knock gave up after 7 steps.", "notes": []}},
        {"id": "c", "note": "not an explanation"},
    ]  # fmt: skip
    folder = tmp_path / "sample"
    folder.mkdir()
    (folder / "part1.json").write_text(json.dumps(records[:2]), encoding="utf-8")
    (folder / "part2.jsonl").write_text(json.dumps(records[2]) + "\n", encoding="utf-8")
    items, skipped = hallucination.load(folder)
    assert [i.id for i in items] == ["a", "b"] and skipped == 1

    checked = [hallucination.check(i) for i in items]
    text = hallucination.report(checked, "sample", skipped, now=datetime(2026, 12, 1, tzinfo=UTC))
    assert "(1 records skipped" in text
    assert "| checked | 1 | 0 | 0% [" in text
    assert "| llm | 1 | 1 | 100% [" in text
    assert "| `a` | llm | number: 9 |" in text
    assert "No explanations to check" in hallucination.report([], "none")

    out = tmp_path / "hallucination.md"
    assert main(["hallucination-report", "--sample", str(folder), "--out", str(out)]) == 0
    assert "## Rate per mode" in out.read_text(encoding="utf-8")
