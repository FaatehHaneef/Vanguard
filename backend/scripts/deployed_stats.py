"""Cost per run, failure rate and latency of the deployed instance (docs/results/deployed.md).

Reads the public API only: the `deployed-*` batches, their runs and steps. Cost is priced
from each run's tokens at list price, because the first deployed runs were recorded before
per-model prices were set on the server. Latency is per model call, over every model call
of these batches (not `/observability`'s time window), with Vanguard's percentile.

    python backend/scripts/deployed_stats.py [https://<host>]
"""

import json
import statistics
import sys
import urllib.request
from collections import defaultdict


def percentile(values: list[float], q: float) -> float:
    """As vanguard.metrics.percentile: linear interpolation, q in 0..100."""
    if not values:
        return 0.0
    ordered = sorted(values)
    position = (len(ordered) - 1) * q / 100
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


# (input, output) USD per million tokens: Gemini 3.5 Flash-Lite and gpt-oss-120b on Groq.
PRICE = {"gemini": (0.30, 2.50), "groq": (0.33, 0.71)}


def main(host: str) -> None:
    api = host.rstrip("/") + "/api"

    def get(path: str):
        request = urllib.request.Request(api + path, headers={"User-Agent": "vanguard-stats/1.0"})
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)

    batches = [b["batch_id"] for b in get("/batches") if b["batch_id"].startswith("deployed-")]
    groups = defaultdict(
        lambda: {
            "runs": 0,
            "unavailable": 0,
            "other_failed": 0,
            "done": [],
            "latencies": [],
            "invalid": 0,
        }
    )
    outcomes = defaultdict(lambda: defaultdict(int))
    for batch_id in batches:
        for run in get(f"/runs?batch_id={batch_id}"):
            provider = run["config"]["provider"]
            group = groups[provider]
            if run["status"] == "failed":
                group["runs"] += 1
                if "unavailable" in (run.get("error") or ""):
                    group["unavailable"] += 1
                else:
                    group["other_failed"] += 1
                continue
            if run["status"] != "finished":
                continue
            group["runs"] += 1
            steps = get(f"/runs/{run['id']}/steps")
            for step in steps:
                if step.get("in_call", 0) == 0:  # the step that carries its model call
                    group["latencies"].append(step["latency_ms"])
                    group["invalid"] += step.get("proposed") is None
            tokens_in = sum(s.get("input_tokens") or 0 for s in steps)
            tokens_out = sum(s.get("output_tokens") or 0 for s in steps)
            calls = sum(1 for s in steps if (s.get("input_tokens") or 0) > 0)
            price_in, price_out = PRICE[provider]
            cost = (tokens_in * price_in + tokens_out * price_out) / 1e6
            group["done"].append((len(steps), calls, tokens_in, tokens_out, cost))
            outcomes[provider][run["outcome"]] += 1

    print("Batches:", ", ".join(batches))
    for provider, group in groups.items():
        done = group["done"]
        print(
            f"\n{provider}: {group['runs']} runs, {len(done)} finished, "
            f"{group['unavailable']} lost to model outages (429), "
            f"{group['other_failed']} other failures"
        )
        print("  outcomes:", dict(outcomes[provider]))
        if done:
            mean = [statistics.mean(x[i] for x in done) for i in range(5)]
            print(
                f"  per finished run: {mean[0]:.1f} steps, {mean[1]:.1f} model calls, "
                f"{mean[2]:,.0f} input and {mean[3]:,.0f} output tokens, cost ${mean[4]:.4f} "
                f"(highest ${max(x[4] for x in done):.4f}); all runs ${sum(x[4] for x in done):.4f}"
            )
        latencies = group["latencies"]
        print(
            f"  model calls in finished runs: {len(latencies)}, {group['invalid']} invalid; "
            f"latency p50 {percentile(latencies, 50) / 1000:.1f} s, "
            f"p95 {percentile(latencies, 95) / 1000:.1f} s"
        )


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "https://74.241.248.161.sslip.io")
