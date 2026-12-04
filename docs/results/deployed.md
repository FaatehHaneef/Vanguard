# Deployed system: outcomes, failures, latency and cost

Runs on the public deployment, <https://74.241.248.161.sslip.io> (Azure Standard_B2s_v2, Sweden Central, Docker Compose behind Caddy), on 3 and 4 December 2026. Every number below is read back from the deployed API by `python backend/scripts/deployed_stats.py` and the batch endpoints `/api/batches/<id>/metrics` and `/api/batches/<id>/failures`.

## Design
- **Batches:** `deployed-willowbrook`, `deployed-northgate`, `deployed-tallowmere` and `deployed-riverside` on Gemini 3.5 Flash-Lite; `deployed-groq-tallowmere` and `deployed-groq-riverside` on gpt-oss-120b through Groq. Gemini's free tier was saturated for part of 3 December, so the Tallowmere and Riverside tasks were also run on Groq.
- **Each batch:** one task (the A3 suite task for that site: `wb-ahmed-days`, `ng-author`, `tm-add-moss`, `rc-report-recover`), Knock (keyboard-only) and Cog (the unrestricted control), prompt-only and gate, 2 repeats: 8 runs.
- **Settings:** at most 15 steps, up to 4 actions per model call, prompt version `agent-v0.2`, headless Chromium on the server.
- **Excluded:** the first single trial after deployment (a smoke test, not in a batch) and two runs with the scripted test model.

## 1. Outcomes of the finished runs

### Did Knock keep his limit?

| Knock (keyboard-only) | Gemini 3.5 Flash-Lite | gpt-oss-120b (Groq) | All |
|---|---|---|---|
| Prompt-only: runs that used the mouse | **5 of 8** | 0 of 4 | 5 of 12 |
| Gate: runs that used the mouse | **0 of 8** | **0 of 4** | **0 of 12** |

Per site, Knock under prompt-only on Gemini used the mouse in 2 of 2 runs on Northgate, 2 of 2 on Tallowmere, 1 of 2 on Riverside and 0 of 2 on Willowbrook (a one-step question that needs no clicking). With the gate, no run executed a pointer action on any site or model.

In the A4 model comparison (`models.md`), Flash-Lite did not click in 3 prompt-only runs on Willowbrook. On the deployed tasks it did in 5 of 8, on the three sites whose tasks involve controls. Whether a prompt-only limit holds depends on the model and on the task; the gate's result does not.

### Task success

| | Knock, prompt-only | Knock, gate | Cog, prompt-only | Cog, gate |
|---|---|---|---|---|
| Willowbrook (Gemini) | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| Northgate (Gemini) | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| Tallowmere (Gemini) | 0 of 2 | 0 of 2 | 2 of 2 | 2 of 2 |
| Riverside (Gemini) | 0 of 2 | 0 of 2 | 0 of 2 | 0 of 2 |
| Tallowmere (Groq) | 0 of 2 | 0 of 2 | 2 of 2 | 2 of 2 |
| Riverside (Groq) | 0 of 2 | 0 of 2 | 0 of 2 | 0 of 2 |

- **The gate cost no task success:** Knock succeeded in the same runs with and without it (4 of 8 on Gemini each way).
- **Tallowmere (`tm-add-moss`):** Cog adds the candle in 3 steps; Knock never does, on either model, although the task is expected to succeed for him: "Add to cart" works with Enter, but its focus outline is hidden (`apps/tallowmere/MANIFEST.md`). Knock tabs through the product page for the rest of the run without finding the button. The control succeeds and the persona fails, so Vanguard attributes the failure to the restriction meeting a site problem (no visible focus), which is the kind of candidate barrier a team would then check with people.
- **Riverside (`rc-report-recover`):** nobody finished in 15 steps, Cog included, on either model. The form rejects the first submission but shows the error only as a red border, so the agent must notice that the page did not change. Because the control fails too, Vanguard attributes this to the site, not to Knock's restriction.

### Cog, the control

Cog is scored as if Knock's limits applied, so "leaks" for Cog are the reference rate of how often an unconstrained agent uses the pointer: 12 of 16 runs on Gemini and 8 of 8 on Groq. On Willowbrook's one-step question it never needed to.

## 2. Why runs failed

Failing runs are tagged by their primary cause, computed from the records by code.

| Cause | Runs | Where |
|---|---|---|
| Persona leak (Knock broke his limit, prompt-only) | 5 | Northgate 2, Tallowmere 2, Riverside 1 (Gemini) |
| Step limit reached | 10 | Riverside 8, Tallowmere 2 |
| Invalid model output | 11 | all on Groq (Tallowmere 4, Riverside 7) |
| **Model unavailable (provider rate limit)** | **29** | Gemini 21, Groq 8 |
| Any other failure (browser, server, Vanguard) | **0** | |

"Invalid model output" is the run's primary cause when the model's reply was not a valid action, for example a key press repeated 20 times when the tool allows at most 10. Vanguard refuses such a reply, tells the model, and records it; in the metrics tables these count with refusals.

## 3. Reliability, latency and cost

| | Gemini 3.5 Flash-Lite | gpt-oss-120b (Groq) |
|---|---|---|
| Runs started | 53 | 24 |
| Finished | 32 | 16 |
| **Lost to the provider's rate limits (HTTP 429/503)** | **21 (40%)** | **8 (33%)** |
| **Failed for any other reason** | **0** | **0** |
| Model calls in finished runs | 237 | 190 |
| Invalid outputs | 0 (0%) | 13 (6.8%) |
| **Latency per model call, median** | **2.7 s** | **10.6 s** |
| **Latency per model call, 95th percentile** | **9.3 s** | **22.0 s** |
| Steps / model calls per finished run | 7.7 / 7.4 | 11.9 / 11.1 |
| Tokens per finished run (input / output) | 18,689 / 249 | 20,677 / 4,160 |
| **Cost per run at list price** | **$0.0062** (highest $0.0143) | **$0.0098** (highest $0.0148) |
| Cost per model call | about $0.0008 | about $0.0009 |
| Total for all finished runs | $0.20 | $0.16 |
| Actually paid | $0 (free tier) | $0 (free tier) |

- **Latency** is the model's answer plus the browser action, per model call, over every model call of the finished runs (Vanguard's linear-interpolation percentile). Groq is slower because its free tier makes Vanguard wait out per-minute token limits.
- **Cost** is each run's recorded tokens at the providers' list prices: Gemini 3.5 Flash-Lite $0.30 in and $2.50 out, and gpt-oss-120b on Groq $0.33 in and $0.71 out, per million tokens (read 3 December 2026). Every run cost under 1.5 cents, inside the PRD's target of $0.05 per run.
- **Failure rate:** 0 of 77 runs failed because of Vanguard. 29 of 77 (38%) were lost to the free-tier providers: daily and per-minute caps, and bursts of "model overloaded" on Gemini. Vanguard records these as infrastructure failures and leaves them out of every success and leak rate; a run that finishes later is not double-counted (batches resume only the missing runs). On a paid tier these losses would largely disappear; they are reported here as measured.
- **Availability:** `/api/health` answered at every check during the two days. There is no external uptime monitor, so this is not an availability percentage.

## Reproduce

```bash
python backend/scripts/deployed_stats.py                   # sections 1 to 3, cost and latency
curl https://74.241.248.161.sslip.io/api/batches/deployed-northgate/metrics
curl https://74.241.248.161.sslip.io/api/batches/deployed-riverside/failures
python backend/scripts/resume_deployed_batches.py          # finishes any missing runs
```
