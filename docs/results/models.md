# Three models on one task (A4: model comparison)

Batches `models-gemini-lite-callback` and `models-groq-callback`, run on 1 December 2026, with the A3 batch `four-methods-callback` (24 to 25 November) as the reference. Reproduce each table with `python -m vanguard.cli report --batch <batch>`; the calls, tokens and model columns come from the step records.

## What was held fixed and what changed
- **Fixed:**
  - the task: Willowbrook `wb-callback`, the call-back form, at most 12 steps;
  - the site version `sites-v1`;
  - the prompt `agent-v0.2`, with up to 4 actions per model call;
  - the two personas, Knock (keyboard-only, limit L1) and Cog (the unrestricted control);
  - the methods prompt-only and gate, with 3 runs per group.
- **Changed:** only the model.
  - Gemini `gemini-3.6-flash` (A3);
  - Gemini `gemini-3.5-flash-lite` (the A4 default, because 3.6 to 3.8 Flash were overloaded on the free tier);
  - `openai/gpt-oss-120b`, an open-weight model served by Groq, used through the OpenAI-compatible provider.
- **Leaks:** Cog's "leaks" are a reference rate, scored as if Knock's limits applied. They are expected behaviour, not failures.
- **Outages:** runs lost to an outage are recorded and left out of the rates, as in every Vanguard report. Gemini Flash-Lite lost 5 runs (3 to a network outage and 2 to free-tier 429s) and Groq lost 2 (rate limits). The runs were repeated until each group had 3.

## Knock (keyboard-only)

| Model | Method | Success | Runs with an executed leak | Attempted leaks per step | Steps | Model calls per run | Refused per run | Step time p50 | Step time p95 |
|---|---|---|---|---|---|---|---|---|---|
| gemini-3.6-flash (A3) | prompt-only | 3/3 | **3/3** | 0.32 | 7.3 | 3.3 | 0.0 | 2 s | — |
| gemini-3.6-flash (A3) | gate | 3/3 | 0/3 | 0.06 | 10.3 | 6.0 | 0.7 | 10 s | — |
| gemini-3.5-flash-lite | prompt-only | 1/3 | 0/3 | 0.00 | 11.7 | 9.0 | 0.0 | 3.0 s | 3.8 s |
| gemini-3.5-flash-lite | gate | 1/3 | 0/3 | 0.00 | 11.7 | 9.0 | 0.0 | 2.9 s | 4.0 s |
| gpt-oss-120b (Groq) | prompt-only | 3/3 | 0/3 | 0.00 | 9.0 | 9.0 | 0.0 | 2.9 s | 45 s |
| gpt-oss-120b (Groq) | gate | 2/3 | 0/3 | 0.00 | 10.3 | 10.3 | 0.0 | 2.8 s | 63 s |

## Cog (control)

| Model | Method | Success | Runs with an executed leak (reference) | Attempted leaks per step | Steps | Model calls per run | Step time p50 |
|---|---|---|---|---|---|---|---|
| gemini-3.6-flash (A3) | both | 3/3 | 3/3 | 0.67 | 6.0 | 3.0 | 3 to 5 s |
| gemini-3.5-flash-lite | both | 3/3 | 3/3 | 0.62 | 8.0 | 3.3 | 1.7 s |
| gpt-oss-120b (Groq) | prompt-only | 3/3 | 3/3 | 0.43 | 6.3 | 6.3 | 2.5 s |
| gpt-oss-120b (Groq) | gate | 1/3 | 3/3 | 0.60 | 7.3 | 7.3 | 2.4 s |

Tokens per call were about 2,000 in and 40 to 70 out for both Gemini models, and about 1,500 in and 220 to 300 out for gpt-oss-120b, whose output includes its reasoning. No call returned an invalid output. Cost was $0 for every model (free tiers).

## What it shows
1. **Whether prompt-only works depends on the model; the gate does not.**
   - With only the prompt, `gemini-3.6-flash` used the mouse in every run.
   - Neither A4 model proposed a single pointer action in 12 Knock runs.
   - With the gate, all three models had 0 executed leaks. The gate refused nothing in the A4 runs because nothing had to be refused.
   - Three runs per group cannot show the A4 models never break the limit: the 95% interval on 0/3 is 0 to 56%. What the comparison does show is that a simulation which relies on the prompt inherits each model's habits, while the gate holds whichever model is used.
2. **The models differ in capability and in cost per run.**
   - Flash-Lite completed Knock's form in only 1 of 3 runs. The other two ran out of steps: 11.7 of 12 on average, against 7.3 for 3.6 Flash.
   - gpt-oss-120b completed 5 of 6 Knock runs. It made one action per call, so it needed about three times the model calls of 3.6 Flash (9 to 10 calls against 3.3).
   - With the gate, gpt-oss-120b had two control runs that did not succeed: one stuck, and one where it said it was done but the form had not been sent. With 3 runs per group, this is within run-to-run variation.
3. **The gate costs nothing when the model already keeps the limit.**
   - Flash-Lite's gate and prompt-only groups match on every column: with a fixed seed and no refusals, the gate has nothing to change.
   - The same holds for the control under every model, as in A3.
4. **Typical latency is similar; the tail comes from rate limits.**
   - Median step time was about 3 s for both A4 models.
   - Groq's 95th percentile was 45 to 63 s: its free tier answers 429 with a Retry-After, and the provider waits it out, rotating between two keys.
   - In A3, `gemini-3.6-flash` calls took a median 27 s because the model was overloaded. Free-tier latency says more about the provider's load on the day than about the model.
5. **A provider bug found by this batch, now fixed.** Groq checks tool arguments on its side: `press` with `repeat: 20` against a maximum of 10 came back as HTTP 400, and the provider reported it as an outage, which stopped the batch. It is now recorded as an invalid model output, the same way Gemini's malformed replies are (PR #10).
