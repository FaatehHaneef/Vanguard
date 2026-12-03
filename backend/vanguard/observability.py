"""AI observability: every model call, summarised from the stored steps.

Each step already records its model, latency, tokens and any model error, and each
run records its prompt versions (RunConfig.prompt_versions). This module reads them back:
calls, failures and latency per model and prompt version, plus the most recent failed
runs, for a time window. Nothing is sampled or estimated.
"""

from collections import defaultdict
from datetime import UTC, datetime, timedelta

from pydantic import BaseModel, Field

from vanguard.contracts import RunOutcome
from vanguard.metrics import percentile
from vanguard.store import RunStore


class ModelUsage(BaseModel):
    model: str
    prompt_version: str
    agent_calls: int = 0
    verifier_calls: int = 0
    invalid_outputs: int = Field(0, description="Calls whose reply was not a valid action")
    latency_p50_ms: float = 0
    latency_p95_ms: float = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0


class FailedRun(BaseModel):
    run_id: str
    label: str
    error: str
    at: datetime


class Observability(BaseModel):
    since: datetime
    runs: int
    failed_runs: int = Field(description="Runs that ended in an error (model or browser)")
    model_unavailable_runs: int
    usage: list[ModelUsage]
    recent_failures: list[FailedRun]


def _aware(moment: datetime) -> datetime:
    return moment if moment.tzinfo else moment.replace(tzinfo=UTC)


def summary(
    store: RunStore,
    hours: float = 24,
    now: datetime | None = None,
    *,
    price_in_per_mtok: float = 0.0,
    price_out_per_mtok: float = 0.0,
) -> Observability:
    """Cost per call is the step's recorded cost or, when none was recorded, its tokens at
    the configured price (as in run metrics); 0 means free tier."""
    since = (now or datetime.now(UTC)) - timedelta(hours=hours)
    groups: dict[tuple[str, str], dict] = defaultdict(
        lambda: {
            "latencies": [],
            "agent": 0,
            "verifier": 0,
            "invalid": 0,
            "in": 0,
            "out": 0,
            "cost": 0.0,
        }
    )
    runs = failed = unavailable = 0
    failures: list[FailedRun] = []
    for run in store.list_runs(limit=100_000):
        if _aware(run.created_at) < since:
            continue
        runs += 1
        if run.outcome is RunOutcome.ERROR:
            failed += 1
            unavailable += (run.error or "").startswith("model unavailable")
            failures.append(
                FailedRun(
                    run_id=run.id,
                    label=run.config.label(),
                    error=(run.error or "")[:200],
                    at=_aware(run.finished_at or run.created_at),
                )
            )
        version = (run.config.prompt_versions or {}).get("agent", "unrecorded")
        for step in store.steps(run.id):
            group = groups[(step.model or "unknown", version)]
            if step.model_call:
                group["agent"] += 1
                group["latencies"].append(step.latency_ms)
                group["invalid"] += step.proposed is None
                group["in"] += step.input_tokens
                group["out"] += step.output_tokens
                group["cost"] += (
                    step.cost_usd
                    or (
                        step.input_tokens * price_in_per_mtok
                        + step.output_tokens * price_out_per_mtok
                    )
                    / 1_000_000
                )
            if step.verifier is not None:
                group["verifier"] += 1
    usage = [
        ModelUsage(
            model=model,
            prompt_version=version,
            agent_calls=g["agent"],
            verifier_calls=g["verifier"],
            invalid_outputs=g["invalid"],
            latency_p50_ms=percentile(g["latencies"], 50),
            latency_p95_ms=percentile(g["latencies"], 95),
            input_tokens=g["in"],
            output_tokens=g["out"],
            cost_usd=round(g["cost"], 6),
        )
        for (model, version), g in sorted(groups.items())
    ]
    failures.sort(key=lambda item: item.at, reverse=True)
    return Observability(
        since=since,
        runs=runs,
        failed_runs=failed,
        model_unavailable_runs=unavailable,
        usage=usage,
        recent_failures=failures[:10],
    )
