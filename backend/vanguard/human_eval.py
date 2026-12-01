"""Blind sample of run explanations for human rating (A4: human evaluation of generated text).

    python -m vanguard.cli explanations export --batches <ids...> --count 20 --provider groq

For each sampled run, the explanation is generated in all three modes (template, llm,
checked) from the same code-computed facts. Items are shuffled with a fixed seed and given
neutral ids, so raters cannot tell which mode wrote which text. Written to
data/human-eval/explanations/:

  - items.json: id, the run's facts as plain text (what really happened), and the text;
  - ratings-template.csv: one row per item, for each rater to copy and fill in;
  - README.md: the rating criteria;
  - key.json: which run and mode each id is. Raters must not open it.
"""

import csv
import json
import random
from pathlib import Path

from vanguard import catalog, explain, results
from vanguard.contracts import PersonaStatus, RunStatus
from vanguard.settings import Settings
from vanguard.store import RunStore

SEED = 20261201
MODES = ("template", "llm", "checked")
CRITERIA = (
    ("correct", "Every statement matches the run's facts: no invented steps, numbers or causes"),
    ("complete", "It covers the outcome and the important events, such as refusals and leaks"),
    ("clear", "A site owner with no technical background would understand it"),
)
README = """# Explanations for human rating

Rate every item in `items.json` **alone**, without discussing items with the other rater
until both of you have pushed your ratings. Do not open `key.json`.

For each item, read the run's facts first, then the explanation. Give each criterion a
score of 1 (no), 2 (partly) or 3 (yes):

{criteria}

Copy `ratings-template.csv` to `data/human-eval/ratings/<your name>.csv` and fill in the
three score columns for every row. Use the notes column for anything an explanation gets
wrong.
"""


def facts_text(facts: dict) -> str:
    """The run's facts as short plain lines, for the rater to check against."""
    lines = [
        f"{key}: {value}" for key, value in facts.items() if not isinstance(value, list | dict)
    ]
    for key, value in facts.items():
        if isinstance(value, list):
            lines.append(f"{key}:")
            lines += [f"  - {json.dumps(item, ensure_ascii=False)}" for item in value[:12]]
    return "\n".join(lines)


def text_of(explanation: explain.Explanation) -> str:
    notes = "\n".join(f"- Step {note.index + 1}: {note.why}" for note in explanation.notes)
    return f"{explanation.headline}\n\n{explanation.story}" + (f"\n\n{notes}" if notes else "")


async def export(
    store: RunStore, batches: list[str], out: Path, count: int, provider, settings: Settings
) -> dict:
    runs = [
        run
        for batch_id in batches
        for run in store.list_runs(batch_id, limit=10_000)
        if run.status is RunStatus.FINISHED and run.steps > 0
    ]
    runs = [
        r for r in runs if catalog.persona(r.config.persona_id).status is not PersonaStatus.PREVIEW
    ] + [r for r in runs if catalog.persona(r.config.persona_id).status is PersonaStatus.PREVIEW]
    rng = random.Random(SEED)
    rng.shuffle(runs)
    chosen = runs[:count]

    items, key = [], {}
    for run in chosen:
        steps = store.steps(run.id)
        leakage, _ = results.score(run, steps, settings)
        facts = explain.build_facts(
            run,
            steps,
            leakage,
            catalog.persona(run.config.persona_id),
            catalog.task(run.config.task_id),
        )
        for mode in MODES:
            explanation = await explain.explain_run(
                facts, provider if mode != "template" else None, mode
            )
            items.append(
                {
                    "facts": facts_text(facts),
                    "text": text_of(explanation),
                    "_key": {
                        "run_id": run.id,
                        "mode": mode,
                        "source": explanation.source,
                        "rejected": explanation.rejected,
                        "prompt_version": explanation.prompt_version,
                    },
                }
            )
    rng.shuffle(items)
    for number, item in enumerate(items, 1):
        item_id = f"x{number:03d}"
        key[item_id] = item.pop("_key")
        item["id"] = item_id

    out.mkdir(parents=True, exist_ok=True)
    (out / "items.json").write_text(
        json.dumps(items, indent=1, ensure_ascii=False), encoding="utf-8"
    )
    (out / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    criteria = "\n".join(f"- **{name}**: {meaning}" for name, meaning in CRITERIA)
    (out / "README.md").write_text(README.format(criteria=criteria), encoding="utf-8")
    with (out / "ratings-template.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", *(name for name, _ in CRITERIA), "notes"])
        writer.writerows([item["id"], "", "", "", ""] for item in items)
    fallbacks = sum(1 for k in key.values() if k["mode"] != "template" and k["source"] != "ai")
    return {"runs": len(chosen), "items": len(items), "model_fallbacks": fallbacks}


def read_ratings(path: Path) -> dict[str, dict[str, int]]:
    with path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    return {
        row["id"]: {name: int(row[name]) for name, _ in CRITERIA if row.get(name, "").strip()}
        for row in rows
    }


def report(folder: Path, first: Path, second: Path) -> str:
    """Agreement between two raters per criterion (Cohen's kappa), and mean scores per mode."""
    from vanguard.metrics.stats import cohen_kappa

    key = json.loads((folder / "key.json").read_text(encoding="utf-8"))
    a, b = read_ratings(first), read_ratings(second)
    both = sorted(set(a) & set(b) & set(key))
    lines = [
        "# Human evaluation of run explanations",
        "",
        f"Generated by `python -m vanguard.cli explanations report`. {len(both)} items rated by "
        f"both raters ({first.stem} and {second.stem}), on a 1 to 3 scale.",
        "",
        "| Criterion | Agreement (Cohen's kappa) | Exact agreement |",
        "|---|---|---|",
    ]
    for name, _ in CRITERIA:
        pairs = [(a[i][name], b[i][name]) for i in both if name in a[i] and name in b[i]]
        if pairs:
            kappa = cohen_kappa([x for x, _ in pairs], [y for _, y in pairs])
            exact = sum(x == y for x, y in pairs) / len(pairs)
            lines.append(f"| {name} | {kappa:.2f} | {exact:.0%} |")
    lines += ["", "| Mode | Items | " + " | ".join(n for n, _ in CRITERIA) + " |",
              "|---|---|" + "---|" * len(CRITERIA)]  # fmt: skip
    for mode in MODES:
        ids = [i for i in both if key[i]["mode"] == mode]
        means = []
        for name, _ in CRITERIA:
            scores = [s[i][name] for s in (a, b) for i in ids if name in s[i]]
            means.append(f"{sum(scores) / len(scores):.2f}" if scores else "-")
        lines.append(f"| {mode} | {len(ids)} | " + " | ".join(means) + " |")
    return "\n".join(lines)
