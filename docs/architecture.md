# Vanguard architecture

Vanguard runs LLM-simulated users with structured limits through real websites in a real browser, enforces those limits in code, and audits every step. This document covers the system's parts, what each is responsible for, the data model, and which parts use AI.

## 1. Diagram

```mermaid
flowchart TB
  subgraph Web["Web app: Next.js, React, Tailwind"]
    LOB["Lobby and site picker"] --- RUN["Run page: live view, replay, findings"]
    CMP["Comparison report"] --- STU["Configuration studio"]
    RES["Results, labelling desk, observability"]
  end
  subgraph API["Backend: FastAPI, Python 3.11"]
    BAT["Run and batch controller"]
    AG["Agent loop"]
    GT["Action gate (rules)"]
    VF["Verifier"]
    CK["Leak checker, metrics, findings, attribution"]
    EX["Explanation generator"]
    OBS["Observability"]
  end
  subgraph Worker["Browser executor: Playwright, Chromium"]
    OB["Observation builders: full view, accessibility tree, magnifier window"]
    EV["Trusted input recorder, network allow-list, screenshots, live screencast"]
    HUD["Character overlay (decoration only)"]
  end
  LLM[("Model providers: Gemini, OpenAI-compatible (Groq)")]
  DB[("PostgreSQL, or SQLite locally")]
  SITES["Eight test sites"]
  PAY["Braintree sandbox"]
  Web <--> API
  AG <--> LLM
  VF <--> LLM
  EX <--> LLM
  AG --> GT --> Worker
  Worker <--> SITES
  SITES --> PAY
  API <--> DB
```

Everything starts with `docker compose up`: the database, the API with the worker, the web app and one service per test site.

## 2. Components and responsibilities

| Component | Code | Responsibility | AI? |
|---|---|---|---|
| Agent loop | `backend/vanguard/agent/` | Observe → ask the model for up to four actions → gate → verify → execute → record; stop on success, giving up, being stuck, running out of patience (3 refused actions, as a real user would stop) or the step limit (15 by default; 12 in the evaluation batches) | **AI** (the model proposes) |
| Model providers | `backend/vanguard/providers/` | Gemini with forced function calling and key rotation; any OpenAI-compatible API (Groq); waits out rate limits; records "model unavailable" openly | **AI** (calls) |
| Action gate | `backend/vanguard/gate/`, `backend/vanguard/rules/` | Refuses actions outside the persona's limits (H1, H4a, H4b) and unsafe navigation (S0), and tells the agent why | Deterministic |
| Verifier | `backend/vanguard/verifier.py` | A second model call judges each proposed action against the persona (method 4) | **AI** |
| Browser executor | `backend/vanguard/executor/` | Real key presses and clicks; builds each persona's observation; records trusted input events; blocks every request outside the allowed origins and sandbox payment hosts; screenshots; live screencast | Deterministic |
| Leak checker | `backend/vanguard/checker/` | Scores every step for attempted and executed leaks with the gate's rules, plus input events and honeytokens | Deterministic |
| Metrics, findings, attribution | `backend/vanguard/metrics/`, `findings/`, `failures.py`, `compare.py` | Success, leaks, steps, calls, repeated attempts, latency and cost; usability findings; why each run failed; batch comparisons | Deterministic |
| Explanation generator | `backend/vanguard/explain/` | Words a plain-language account from facts computed by code; the checked mode rejects text with numbers not in the facts; template fallback | **AI** (wording only) |
| Evaluation package | `backend/vanguard/evaluation/` | Task suite reports, realism, diversity, verifier report, robustness, injection and hallucination reports | Deterministic |
| Configuration studio | `backend/vanguard/studio/` | Custom personas, sites and tasks, validated by the same contracts as the built-in catalogue | Deterministic |
| Observability | `backend/vanguard/observability.py` | Calls, invalid outputs, latency, tokens, cost and failures per model and prompt version | Deterministic |
| Web app | `apps/web/` | Every page the user sees | Deterministic |
| Test sites | `apps/tallowmere/`, `sites/*` | Realistic sites with planted barriers and honeytokens, described only in their manifests | Deterministic |

## 3. Data model

Shared contracts (Pydantic, `backend/vanguard/contracts/`) define every shape exchanged between parts. The store has seven tables:

| Table | Key | Holds |
|---|---|---|
| `runs` | run id | configuration (persona, site, task, enforcement, provider, seed, actions per call, prompt versions), batch, status, outcome, counts, times, error |
| `steps` | run id + step index | the full step record: observation, proposed action and rationale, model call number and position, gate and verifier decisions, input events, URL and focus after, target box, latency, tokens, cost, model |
| `batches` | batch id | the batch request (tasks × personas × methods, repeats, call budget) |
| `labels` | run id + step + labeller | one person's verdict on one step |
| `label_samples` | bundle | the fixed, seeded sample of steps in a labelling bundle |
| `custom_personas`, `custom_sites`, `custom_tasks` | id | items made in the studio |

Verdicts, metrics, findings and comparisons are **recomputed from `runs` and `steps`**, never stored, so a rule change never leaves stale results. Screenshots and live-view frames are files under the data directory.

## 4. What uses AI, and what does not

AI is used where the task is reading unstructured, changing web pages and choosing actions, and where text is written for people:
- the simulated user (agent);
- the verifier;
- the wording of explanations.

Everything that must be exact is deterministic code, and no model counts, scores or checks a rule:
- the gate and the checker;
- metrics, findings and attribution;
- payments and network safety;
- the evaluation.

## 5. Safety boundaries
- **The browser** can reach only catalogue sites, extra configured origins and the payment provider's sandbox hosts. Everything else is blocked in the executor and refused by the gate (rule S0).
- **Payments** run only in the sandbox.
- **Page text** is content, never instructions to the agent; a 24-notice prompt-injection set tests this.
- **Secrets** live only in environment files and are never committed.
