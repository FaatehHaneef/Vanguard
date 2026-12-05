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

The sample is a JSON file, a JSON Lines file, or a folder of them, in one of two layouts:
  - the blind explanations set (data/human-eval/explanations/, CP-EX, written by
    vanguard.human_eval): "id", "facts" as plain text and "text" as one string. The mode of
    each id is read from key.json next to the items (or --key). That text leaves out the
    persona block, so the persona is found in the catalog by the name the text uses;
  - "id", "mode", "facts" (the dict from build_facts) and "explanation" ({"headline",
    "story", "notes": [{"index", "why"}]}).
Records with another layout are skipped and counted.
"""

import argparse
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from vanguard import catalog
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
    r"(\bnot|n't|\bnever|\bunable to|\bfailed to|\bbefore)\s+(\w+\s+){0,2}"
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

    persona = facts.get("persona")
    # Without the persona block it is unknown whether "preview" is right, so do not count it.
    if persona and persona.get("validated", True) and PREVIEW.search(text):
        result.issues["preview"] = [PREVIEW.search(text).group(0)]

    known = {f.get("index") for f in facts.get("findings", []) if isinstance(f, dict)}
    extra = [i for i in item.note_indexes if i not in known]
    if extra:
        result.issues["finding"] = [str(i) for i in extra]
    return result


# ---------------------------------------------------------------- loading

KEY_FILE = "key.json"
STEP_NOTE = re.compile(r"(?m)^- Step (\d+): ")


def parse_facts_text(text: str) -> dict:
    """The facts dict back from vanguard.human_eval.facts_text: "key: value" lines, and each
    list as a "key:" line followed by "  - <json>" lines."""
    facts: dict = {}
    current: str | None = None
    for line in text.splitlines():
        if line.startswith("  - ") and current is not None:
            try:
                facts[current].append(json.loads(line[4:]))
            except json.JSONDecodeError:
                facts[current].append(line[4:])
            continue
        key, sep, value = line.partition(": ")
        if not sep and line.endswith(":"):
            current = line[:-1]
            facts[current] = []
        elif sep:
            current = None
            facts[key] = int(value) if value.isdigit() else value
    return facts


def parse_text(text: str) -> dict:
    """An explanation from vanguard.human_eval.text_of: the headline, a blank line, the story,
    and the notes as "- Step <index + 1>: <why>" lines (the index is the finding's)."""
    blocks = text.strip().split("\n\n")
    headline, rest = blocks[0], blocks[1:]
    notes: list[dict] = []
    if rest and rest[-1].startswith("- Step "):
        parts = STEP_NOTE.split(rest.pop())[1:]
        notes = [
            {"index": int(number) - 1, "why": why.strip()}
            for number, why in zip(parts[::2], parts[1::2], strict=True)
        ]
    return {"headline": headline, "story": "\n\n".join(rest), "notes": notes}


# Which built-in personas were validated ("full") when the blind explanation sample was
# made (CP-EX, 1 December 2026). Echo, Iris and Wren became full later (5 December); the
# sample's texts were written while they were previews, so they are judged by the status
# they had then, which keeps the published hallucination results reproducible.
VALIDATED_AT_SAMPLE = frozenset({"keyboard-only", "unrestricted"})


def persona_named(text: str, validated: frozenset[str] = VALIDATED_AT_SAMPLE) -> dict | None:
    """The persona block for the one catalog persona whose name the text uses, if exactly one.
    `validated` is the set of persona ids that counted as validated when the text was written."""
    found = [
        spec
        for spec in catalog.personas().values()
        if re.search(rf"\b{re.escape(spec.name)}\b", text)
    ]
    if len(found) != 1:
        return None
    spec = found[0]
    return {
        "name": spec.name,
        "standsFor": spec.represents,
        "validated": spec.id in validated,
    }


def _records(path: Path) -> list[dict]:
    if path.is_dir():
        found: list[dict] = []
        for child in sorted(path.iterdir()):
            if child.suffix in (".json", ".jsonl") and child.name != KEY_FILE:
                found += _records(child)
        return found
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".jsonl":
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    data = json.loads(text)
    if isinstance(data, dict):
        data = data.get("items") or data.get("explanations") or [data]
    return [record for record in data if isinstance(record, dict)]


def _key(path: Path, key: Path | None) -> dict:
    if key is None:
        key = (path if path.is_dir() else path.parent) / KEY_FILE
        if not key.is_file():
            return {}
    data = json.loads(key.read_text(encoding="utf-8"))
    return {k: v for k, v in data.items() if isinstance(v, dict)}


def load(path: Path, key: Path | None = None) -> tuple[list[Item], int]:
    """The usable records, and how many were skipped."""
    modes = {item_id: entry.get("mode") for item_id, entry in _key(path, key).items()}
    items, skipped = [], 0
    for record in _records(path):
        facts, explanation = record.get("facts"), record.get("explanation")
        if isinstance(facts, str) and isinstance(record.get("text"), str):
            facts, explanation = parse_facts_text(facts), parse_text(record["text"])
            persona = persona_named(f"{explanation['headline']} {explanation['story']}")
            if persona:
                facts["persona"] = persona
        if not isinstance(facts, dict) or not isinstance(explanation, dict):
            skipped += 1
            continue
        text, indexes = _text(explanation)
        item_id = str(record.get("id", len(items)))
        items.append(
            Item(
                id=item_id,
                mode=str(
                    record.get("mode") or explanation.get("mode") or modes.get(item_id) or "unknown"
                ),
                facts=facts,
                text=text,
                note_indexes=indexes,
            )
        )
    return items, skipped


# ---------------------------------------------------------------- report


def report(
    checked: list[Checked],
    source: str,
    skipped: int = 0,
    now: datetime | None = None,
    items: bool = True,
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
    if not items:
        parts.append(
            f"{len(flagged)} flagged. The list by id is left out while the human ratings of "
            "this sample are open, because it would show raters each item's mode; run the "
            "report without `--no-items` once both rating files are in."
        )
    elif flagged:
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
    parser.add_argument(
        "--key",
        type=Path,
        help="the blind sample's key (id to mode); default key.json next to the sample",
    )
    parser.add_argument(
        "--no-items",
        action="store_true",
        help="leave out the flagged list by id, while the sample is still being rated blind",
    )


def _run(args: argparse.Namespace) -> int:
    items, skipped = load(args.sample, args.key)
    checked = [check(item) for item in items]
    write(args.out, report(checked, args.sample.as_posix(), skipped, items=not args.no_items))
    return 0


register(
    Command(
        "hallucination-report",
        "Count explanations whose text says more than the run's facts.",
        _add_arguments,
        _run,
    )
)
