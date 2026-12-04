"""Predicted model cost per run at commercial scale (docs/product/pricing.md).

Prices are list prices per million tokens, standard (not batch) processing, no
prompt caching, read from each provider's price page on 2026-12-03. The run
profiles are assumptions written down here; the "today" profile is measured
from vanguard-dev.db (finished runs, 3.5 Flash-Lite and gpt-oss-120b batches).

    python backend/scripts/cost_model.py
"""

# (input, output) USD per million tokens.
PRICES = {
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gemini-3.6-flash": (1.50, 7.50),  # from 1 January 2027 ($0.75 / $3.75 until then)
    "gpt-oss-120b (Groq)": (0.33, 0.71),
    "claude-haiku-5-5": (0.10, 0.50),  # prompts up to 100K tokens
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}

# Cached input price per million tokens (prompt caching). Claude Haiku 5.5's cache
# price was not confirmed, so it gets no discount here (conservative). Gemini also
# charges cache storage per hour, left out because the cached prefix is small.
CACHED_INPUT = {
    "gemini-3.5-flash-lite": 0.03,
    "gemini-3.6-flash": 0.15,
    "gpt-oss-120b (Groq)": 0.17,
    "claude-haiku-5-5": 0.10,
    "claude-sonnet-5-5": 0.10,
    "claude-opus-5-5": 0.20,
}
# Share of each call's input that repeats from the previous call (system prompt,
# persona, tools, earlier steps). An assumption, to be measured.
CACHED_SHARE = 0.6

# Output tokens per call relative to Gemini. gpt-oss is measured (245 vs 50 per
# call: it writes reasoning tokens). Claude is an assumption (thinking at low
# effort) until measured.
OUTPUT_FACTOR = {
    "gemini-3.5-flash-lite": 1.0,
    "gemini-3.6-flash": 1.0,
    "gpt-oss-120b (Groq)": 5.0,
    "claude-haiku-5-5": 3.0,
    "claude-sonnet-5-5": 3.0,
    "claude-opus-5-5": 3.0,
}

# Per run: (calls, input tokens per call, output tokens per call) for each kind of call.
PROFILES = {
    "today": {  # measured: 6 calls, ~2,200 in and ~50 out per call, no verifier
        "agent": (6, 2_200, 50),
    },
    "standard": {  # bigger sites, longer tasks, richer personas
        "agent": (30, 6_000, 150),
        "verifier": (6, 3_000, 200),  # LLM verifier on about 1 step in 5
        "explanation": (1, 8_000, 1_000),
    },
    "deep": {  # screenshots in every observation, verifier on every step
        "agent": (80, 10_000, 300),
        "verifier": (80, 3_000, 200),
        "explanation": (1, 15_000, 2_000),
    },
}

# Which model does which kind of call. Groq serves text only, so deep runs
# (screenshots) keep the agent on a Gemini model in option 2.
OPTIONS = {
    "1 Gemini paid": {
        "agent": "gemini-3.5-flash-lite",
        "verifier": "gemini-3.6-flash",
        "explanation": "gemini-3.6-flash",
    },
    "2 Gemini + Groq": {
        "agent": "gpt-oss-120b (Groq)",
        "agent@deep": "gemini-3.5-flash-lite",
        "verifier": "gpt-oss-120b (Groq)",
        "explanation": "gemini-3.6-flash",
    },
    "3a Claude Haiku + Sonnet": {
        "agent": "claude-haiku-5-5",
        "verifier": "claude-sonnet-5-5",
        "explanation": "claude-sonnet-5-5",
    },
    "3c Claude Haiku first": {
        "agent": "claude-haiku-5-5",
        "verifier": "claude-haiku-5-5",
        "explanation": "claude-sonnet-5-5",
    },
    "3b Claude Sonnet only": {
        "agent": "claude-sonnet-5-5",
        "verifier": "claude-sonnet-5-5",
        "explanation": "claude-sonnet-5-5",
    },
}


def run_cost(option: dict, profile_name: str, cached: bool = False) -> float:
    total = 0.0
    for kind, (calls, tin, tout) in PROFILES[profile_name].items():
        model = option.get(f"{kind}@{profile_name}", option[kind])
        pin, pout = PRICES[model]
        share = CACHED_SHARE if cached and calls > 1 else 0.0
        input_cost = tin * ((1 - share) * pin + share * CACHED_INPUT[model])
        total += calls * (input_cost + tout * OUTPUT_FACTOR[model] * pout) / 1e6
    return total


def main() -> None:
    names = list(PROFILES)
    cols = [f"{n} run" for n in names] + [f"{n}, cached" for n in names[1:]]
    print("| Option | " + " | ".join(cols) + " |")
    print("|---|" + "---:|" * len(cols))
    for label, option in OPTIONS.items():
        cells = [run_cost(option, n) for n in names] + [
            run_cost(option, n, True) for n in names[1:]
        ]
        print(f"| {label} | " + " | ".join(f"${c:.4f}" for c in cells) + " |")
    print()
    for n, p in PROFILES.items():
        tin = sum(c * i for c, i, _ in p.values())
        tout = sum(c * o for c, _, o in p.values())
        print(
            f"{n}: {sum(c for c, _, _ in p.values())} calls, "
            f"{tin:,} input and {tout:,} output tokens (Gemini output scale)"
        )


if __name__ == "__main__":
    main()
