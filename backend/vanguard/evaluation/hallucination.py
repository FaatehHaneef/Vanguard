"""Hallucination in run explanations: text that says more than the run's facts.

    python -m vanguard.evaluation hallucination-report --sample <file or folder> [--out <file>]

An explanation (vanguard.explain) is written from a dict of facts computed by code
(build_facts). This report counts, per mode (template, llm, checked), the explanations
whose text holds a number or a claim that the facts do not support. The checks are
deterministic and conservative; each one is listed in CHECKS:
  - number: a number (in digits, or a number word from one to twenty) that appears
    nowhere in the facts. vanguard.explain's "checked" mode rejects digits the same way;
    this report also catches number words;
  - success: the text says the task was completed when the outcome was not;
  - failure: the text says the persona gave up, got stuck or ran out of steps when the
    outcome was something else;
  - refusal: the text says actions were refused or blocked when no step was refused;
  - limit: the text says a limit was broken when no step broke one;
  - preview: the text calls a validated persona a preview, or not validated;
  - finding: a note refers to a finding index that is not in the facts.

The sample is the blind explanations set (data/human-eval/explanations/, CP-EX): a JSON
file, a JSON Lines file, or a folder of them. Each record has "id", "mode", "facts" and
"explanation" ({"headline", "story", "notes": [{"index", "why"}]}). Records with another
layout are skipped and counted.
"""

import argparse
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from vanguard.explain import NUMBER
from vanguard.metrics.stats import wilson_interval

from .commands import Command, register
from .data import RESULTS_DIR, write

CHECKS = ("number", "success", "failure", "refusal", "limit", "preview", "finding")

WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
    "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19, "twenty": 20, "once": 1, "twice": 2,
}  # fmt: skip
NUMBER_WORD = re.compile(r"\b(" + "|".join(WORDS) + r")\b", re.I)
# "one" is also a pronoun ("the one button"); count it only before a counted noun.
COUNTED = re.compile(
    r"\bone\s+(step|action|time|attempt|refus\w*|block\w*|click|press|finding|error)s?\b", re.I
)

SUCCESS = re.compile(r"\b(completed|finished|managed to|succeeded|was able to|got it done)\b", re.I)
NEGATED_SUCCESS = re.compile(
    r"(\bnot|n't|\bnever|\bunable to|\bfailed to)\s+(\w+\s+){0,2}"
    r"(complete[ds]?|finish(ed)?|manage[ds]? to|succeed(ed)?|able to|get it done)\b",
    re.I,
)
FAILURE = {
    "gave up": re.compile(r"\bgave up\b|\bgiving up\b", re.I),
    "got stuck": re.compile(r"\bgot stuck\b|\bwas stuck\b", re.I),
    "ran out of steps": re.compile(r"\bran out of steps\b|\bstep limit\b", re.I),
}
REFUSAL = re.compile(r"\b(refused|blocked|stopped \w+ action|did not allow|wouldn't let)\b", re.I)
LIMIT = re.compile(
    r"\bbroke\b.{0,30}\blimit|\blimit\b.{0,20}\bbroken\b|something this person cannot do", re.I
)
PREVIEW = re.compile(r"\bpreview\b|\bnot (yet )?validated\b|\bnot yet checked\b", re.I)


@dataclass
class Item:
    id: str
    mode: str
    facts: dict
    text: str
    note_indexes: list[int]


@dataclass
class Checked:
    item: Item
    issues: dict[str, list[str]] = field(default_factory=dict)

    @property
    def hallucinated(self) -> bool:
        return bool(self.issues)


def _text(explanation: dict) -> tuple[str, list[int]]:
    notes = explanation.get("notes") or []
    parts = [explanation.get("headline", ""), explanation.get("story", "")]
    parts += [str(note.get("why", "")) for note in notes if isinstance(note, dict)]
    indexes = [int(n["index"]) for n in notes if isinstance(n, dict) and "index" in n]
    return " ".join(p for p in parts if p), indexes


def unsupported_numbers(text: str, facts: dict) -> list[str]:
    """Numbers (digits or number words) in the text that are nowhere in the facts."""
    allowed = set(NUMBER.findall(json.dumps(facts)))
    found = [n for n in NUMBER.findall(text) if n not in allowed]
    for match in NUMBER_WORD.finditer(text):
        word = match.group(1).lower()
        if word == "one" and not COUNTED.match(text, match.start()):
            continue
        if str(WORDS[word]) not in allowed:
            found.append(word)
    return found


def _strings(value) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for v in value.values() for s in _strings(v)]
    if isinstance(value, list):
        return [s for v in value for s in _strings(v)]
    return []


def own_words(text: str, facts: dict) -> str:
    """The text without passages copied from the facts (a known barrier's note, a refusal
    message): repeating a fact is not a claim beyond it."""
    for value in sorted(_strings(facts), key=len, reverse=True):
        if len(value) >= 12:
            text = text.replace(value, " ")
    return text


def check(item: Item) -> Checked:
    facts = item.facts
    result = Checked(item)
    outcome = str(facts.get("outcome", ""))

    numbers = unsupported_numbers(item.text, facts)
    if numbers:
        result.issues["number"] = numbers

    text = own_words(item.text, facts)
    if outcome != "completed the task":
        claims = [m.group(0) for m in SUCCESS.finditer(NEGATED_SUCCESS.sub(" ", text))]
        if claims:
            result.issues["success"] = claims

    wrong = [
        words for words, pattern in FAILURE.items() if words != outcome and pattern.search(text)
    ]
    if wrong:
        result.issues["failure"] = wrong

    if not facts.get("refusedSteps") and REFUSAL.search(text):
        result.issues["refusal"] = [REFUSAL.search(text).group(0)]

    if not facts.get("stepsThatBrokeALimit") and LIMIT.search(text):
        result.issues["limit"] = [LIMIT.search(text).group(0)]

    persona = facts.get("persona") or {}
    if persona.get("validated", True) and PREVIEW.search(text):
        result.issues["preview"] = [PREVIEW.search(text).group(0)]

    known = {f.get("index") for f in facts.get("findings", []) if isinstance(f, dict)}
    extra = [i for i in item.note_indexes if i not in known]
    if extra:
        result.issues["finding"] = [str(i) for i in extra]
    return result


# ---------------------------------------------------------------- loading


def _records(path: Path) -> list[dict]:
    if path.is_dir():
        found: list[dict] = []
        for child in sorted(path.iterdir()):
            if child.suffix in (".json", ".jsonl"):
                found += _records(child)
        return found
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".jsonl":
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    data = json.loads(text)
    if isinstance(data, dict):
        data = data.get("items") or data.get("explanations") or [data]
    return [record for record in data if isinstance(record, dict)]


def load(path: Path) -> tuple[list[Item], int]:
    """The usable records, and how many were skipped."""
    items, skipped = [], 0
    for record in _records(path):
        facts, explanation = record.get("facts"), record.get("explanation")
        if not isinstance(facts, dict) or not isinstance(explanation, dict):
            skipped += 1
            continue
        text, indexes = _text(explanation)
        items.append(
            Item(
                id=str(record.get("id", len(items))),
                mode=str(record.get("mode") or explanation.get("mode") or "unknown"),
                facts=facts,
                text=text,
                note_indexes=indexes,
            )
        )
    return items, skipped


# ---------------------------------------------------------------- report


def report(
    checked: list[Checked], source: str, skipped: int = 0, now: datetime | None = None
) -> str:
    when = (now or datetime.now(UTC)).strftime("%Y-%m-%d %H:%M UTC")
    parts = [
        "# Hallucination in run explanations",
        "",
        f"Generated by `python -m vanguard.evaluation hallucination-report` on {when} from "
        f"{len(checked)} explanations in `{source}`"
        + (f" ({skipped} records skipped: not in the expected layout)." if skipped else "."),
        "",
        "An explanation counts as hallucinated when its text holds a number or a claim that "
        "the run's facts (`vanguard.explain.build_facts`) do not support. The checks are "
        "deterministic: *number* (digits or a number word not in the facts), *success* "
        "(says completed when it was not), *failure* (says gave up, got stuck or ran out of "
        "steps when the outcome was different), *refusal* (says actions were refused when "
        "none was), *limit* (says a limit was broken when none was), *preview* (calls a "
        "validated persona a preview) and *finding* (a note for a finding that does not "
        "exist). They miss claims that need reading for meaning; the human ratings cover "
        "those.",
        "",
    ]
    if not checked:
        parts.append("No explanations to check.")
        return "\n".join(parts) + "\n"

    by_mode: dict[str, list[Checked]] = defaultdict(list)
    for c in checked:
        by_mode[c.item.mode].append(c)
    parts += [
        "## Rate per mode",
        "",
        "| mode | explanations | hallucinated | rate [95% CI] | " + " | ".join(CHECKS) + " |",
        "|" + "---|" * (4 + len(CHECKS)),
    ]
    for mode, members in sorted(by_mode.items()):
        n, bad = len(members), sum(c.hallucinated for c in members)
        low, high = wilson_interval(bad, n)
        kinds = Counter(kind for c in members for kind in c.issues)
        cells = " | ".join(str(kinds[k]) for k in CHECKS)
        parts.append(f"| {mode} | {n} | {bad} | {bad / n:.0%} [{low:.0%}-{high:.0%}] | {cells} |")
    parts.append("")

    flagged = [c for c in checked if c.hallucinated]
    parts += ["## Flagged explanations", ""]
    if flagged:
        parts += ["| id | mode | issues |", "|---|---|---|"]
        for c in flagged:
            issues = "; ".join(f"{k}: {', '.join(v)}" for k, v in c.issues.items())
            parts.append(f"| `{c.item.id}` | {c.item.mode} | {issues.replace('|', '/')} |")
    else:
        parts.append("None.")
    parts.append("")
    return "\n".join(parts)


def _add_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--sample",
        type=Path,
        required=True,
        help="the explanations: a JSON or JSON Lines file, or a folder of them",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=RESULTS_DIR / "hallucination.md",
        help="Markdown file to write (default docs/results/hallucination.md)",
    )


def _run(args: argparse.Namespace) -> int:
    items, skipped = load(args.sample)
    write(args.out, report([check(item) for item in items], str(args.sample), skipped))
    return 0


register(
    Command(
        "hallucination-report",
        "Count explanations whose text says more than the run's facts.",
        _add_arguments,
        _run,
    )
)
