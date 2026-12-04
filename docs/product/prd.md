# Vanguard: product requirements document

| Item | Details |
|---|---|
| Product | Vanguard, an audit tool for LLM-simulated users with enforced limits |
| Version | A4 release (API 0.1.0, contracts 0.9.0, agent prompt `agent-v0.2`) |
| Source of the requirements | `docs/proposal/A3-proposal.md`, Sections 3, 11 and 13 |
| Related documents | API guide `docs/product/api.md`, user guide `docs/product/user-guide.md`, architecture `docs/architecture.md`, AI cards `docs/ai-cards.md`, leakage specification `docs/leakage-spec.md` |

Every measured value is copied from a results file in `docs/results/`, named in the row.

## 1. Purpose

Product teams and researchers increasingly send AI agents through websites as stand-ins for real users, for example "a shopper who only uses a keyboard". The findings are only worth acting on if the agent kept to the limits it was given, and in practice it often does not: an agent told it has no mouse still clicks, and an agent playing a first-time visitor types a code it could never have seen. Vanguard runs such simulated users in a real browser, enforces their limits in code, records every step, and reports where a simulation broke its limits, where the site got in its way, and how much the run cost.

Vanguard is early, cheap pre-testing. It does not replace testing with disabled people and does not claim to simulate them. Every findings report carries this statement.

## 2. Users and their problems

| User | Problem today | What Vanguard gives them |
|---|---|---|
| **Small product and UX teams** without a research budget | They want early accessibility and usability checks before recruiting testers. Rule checkers (axe, Lighthouse) check markup but cannot say whether a keyboard user can finish a purchase. Persona agents can, but nobody checks whether the agent really stayed keyboard-only. | Task-level runs by limited personas on their own site, with every step audited, findings attributed to the site, the restriction or the agent, and a comparison before and after a redesign. |
| **HCI and accessibility researchers** running simulated-user studies | Reviewers ask for evidence that the simulated participants stayed in character. Reading transcripts by hand does not scale and is not reproducible. | Limits as a written specification, step-level evidence (tool used, trusted input events, honeytokens), Cohen's kappa against human labels, balanced repeatable batches with 95% intervals, and four enforcement methods to compare. |
| **Courses and students** teaching agents or accessibility | They need a safe, reproducible environment with known barriers. | Eight test sites with planted, documented barriers and honeytokens; a configuration studio; a blind labelling desk. |

**Primary persona for this release:** a UX lead at a small team who wants to know, before user testing, whether a keyboard-only shopper can complete the main tasks on their site, and wants to trust the answer.

## 3. Features and acceptance criteria

Each feature has a measurable acceptance criterion and the evidence that checks it. Test files are in `backend/tests/` and are listed with their results in `docs/results/functional-tests.md`.

### 3.1 Core features

| # | Feature | Acceptance criterion | Evidence |
|---|---|---|---|
| F1 | **Personas from limits.** Five built-in personas built from limits L1 (no pointer), L2 (accessibility tree only), L3 (magnified view) and L4 (first-time visitor): Knock, Echo, Iris, Wren and Cog, the unrestricted control. Stored as validated JSON. | Every persona validates against the contract; every test site has a honeytoken for each limit; the control has no limits. | `test_catalog.py`, `test_studio.py` |
| F2 | **Simulated user in a real browser.** An agent drives Chromium from outside the page through typed tool calls with real key presses and clicks. | Every step stores the observation, the proposed action and rationale, the gate decision, the trusted input events, the address and focus after the step, and its timing (R2). | `test_agent_loop.py`, `test_playwright_executor.py` |
| F3 | **Four enforcement methods**: prompt-only (baseline), the code-enforced action gate, bounded perception and a verifier model. They can be combined. | 0 executed hard-rule violations across all gated runs (R1). | `test_rules_and_gate.py`; `docs/results/four-methods.md`: 0 of 3 gated Knock runs leaked against 3 of 3 under prompt-only; all gated runs: 0 executed violations in 26 finished gated runs of limited personas, and 0 in 6 gated injection runs |
| F4 | **Deterministic leakage checker** sharing its rules with the gate, with browser evidence (trusted pointer events) and planted honeytokens. | Kappa between the checker and the agreed human labels is at least 0.6 on the test set (R3). | `test_checker.py`, `test_labels.py`; checker vs agreed labels: kappa 1.00 (n = 60, bundle 2) and 0.93 (n = 59, bundle 3), `docs/results/labels.md` |
| F5 | **Metrics** per run and per group: executed and attempted leakage, success, steps, stuck rate, latency, tokens, model calls and cost, with 95% Wilson intervals. | Metrics are recomputed from the stored steps and never stored; the same records always give the same numbers. | `test_metrics.py`, `test_stats_and_batch.py`, `test_metrics_calls.py` |
| F6 | **Balanced, resumable batches**, a live view, a results dashboard and a blind labelling desk. | Posting the same batch id again finishes the missing runs and never repeats a finished run (R7); labelling items never include the checker's verdict. | `test_batches.py`, `test_labels.py`, `test_bundle.py` |
| F7 | **Safety.** The browser reaches only allowed origins and the payment provider's sandbox hosts. | No request to a host outside the allow-list succeeds, for every persona and enforcement method (R4); the shop refuses to start with a non-sandbox payment environment (R5). | `test_injection.py` (116 cases), `test_rules_and_gate.py`; Tallowmere `lib/guards/sandbox.ts` |

### 3.2 Further features (built in A3)

| # | Feature | Acceptance criterion | Evidence |
|---|---|---|---|
| F8 | **Configuration studio**: custom personas from L1 to L4, any website by its address, and tasks with a success check, without code changes. | Invalid items are refused with a message naming the field; built-in items cannot be changed (HTTP 409); a saved site's origin is allowed for runs at once. | `test_studio.py` (18 cases) |
| F9 | **Live view and replay.** The test browser is streamed to the run page during a run; any finished run can be replayed step by step. | A running run serves frames; a finished run answers the live stream with HTTP 409 and is replayed from its stored steps; the character overlay never appears in observations, the accessibility tree or input events (R8). | `test_live.py`, `test_playwright_executor.py` |
| F10 | **Findings and failure attribution.** Usability findings found by code, and for each failed run whether the site, the restriction or the agent is the cause, judged against the control runs and the site manifest. | Every findings report carries the limits statement; every failed run has exactly one attribution. | `test_findings.py`, `test_failures.py` |
| F11 | **Comparison report**: two batches side by side, each metric marked better, worse or same, with new and resolved failure causes. | Comparing a batch with an identical batch marks every metric "same" and lists no new or resolved failures. | `/compare` (`docs/product/api.md`); `docs/results/twins-and-versions.md` |
| F12 | **Several actions per model call** (up to four), each still gated and recorded as its own step. | A call is cut short at a refusal, a page change or a missing element; model calls per run are counted separately from actions. | `test_calls.py` (11 cases) |
| F13 | **Eight test sites** in different frameworks and domains, each with planted barriers and honeytokens. | `python -m vanguard.cli check-site <id> --dir <folder>` passes for every site; no page a site serves mentions Vanguard, agents, tests or personas. | `test_sitecheck.py`; each site's `MANIFEST.md` |
| F14 | **Plain-language explanation** of a run, written by a model from facts computed by code, with a template fallback. | In checked mode, text containing a number not in the computed facts is rejected and the template is used instead. | `test_explain.py`; in the rated sample the checked mode rejected 0 of 20 model texts; people scored mean correctness 1.57 (checked) and 1.50 (unchecked) against 3.00 for the template, and the automatic checks flagged 0 of 60 (`docs/results/human-eval.md`, `hallucination.md`): the number check works, but most errors are wrong claims, which it does not catch |
| F15 | **Observability**: model calls, invalid outputs, latency, tokens and cost per model and prompt version, and the recent failures. | Every run records its prompt versions; an outage is recorded as "model unavailable", never as a task failure. | `/observability`; `test_providers.py` |

### 3.3 Product-wide requirements

These are the requirements R1 to R8 from the proposal, Section 13.

| # | Requirement | Acceptance criterion | Status |
|---|---|---|---|
| R1 | A persona's limits are enforced under the gate | 0 executed hard-rule violations across all gated runs | met (0 in 26 + 6 gated runs) |
| R2 | Every step is recorded and auditable | Each step has observation, proposal, gate decision, input events and timing; checker output is reproducible from the store | Met (automated tests) |
| R3 | The checker agrees with people | Kappa between checker and agreed labels ≥ 0.6 on the test set | met (1.00 and 0.93) |
| R4 | The browser never leaves allowed origins | No request to a non-allowed host succeeds (automated test) | Met (automated tests) |
| R5 | Payments are sandbox only | The shop refuses to start with a non-sandbox payment environment; no live payment host is reachable | Met; the shop's guard has no automated test |
| R6 | Focus is reported only when it is visible | The full-view observation omits focus on elements whose focus style is removed (automated test) | Met (automated tests) |
| R7 | Results are reproducible | Same config and seed give the same scripted traces; batches resume without repeating finished runs | Met (automated tests) |
| R8 | The decoration never affects a run | The overlay never appears in observations, the accessibility tree or recorded input events (automated test) | Met (automated tests) |

### 3.4 Quality targets

| Quality | Target | Measured |
|---|---|---|
| Functional tests | All automated tests pass on every push (CI) | 376 / 376 pass, 0 skipped, on 2026-12-04 (`docs/results/functional-tests.md`); CI runs them on every push |
| Labelling agreement | Kappa between the two labellers ≥ 0.6; at least 100 labelled steps per evaluated persona | kappa met (0.98 over 120 steps); step count not met: Cog 50, Knock 44, Echo 17 agreed steps judged by people (`docs/results/labels.md`) |
| Cost per run | Under $0.05 for a 20-step task at the paid Gemini Flash price | About $0.03 estimated in A3 (proposal, Section 10); **deployed: $0.006 per run on Gemini Flash-Lite and $0.010 on gpt-oss-120b at list price, highest single run $0.015** (`docs/results/deployed.md`). Met |
| Latency | Step time p50 and p95 reported per model | **Deployed, per model call: 2.7 s / 9.3 s (Gemini Flash-Lite), 10.6 s / 22.0 s (gpt-oss-120b on Groq)** (`docs/results/deployed.md`). Met |
| Availability | The deployed instance answers `/api/health` during the evaluation period | Live at <https://74.241.248.161.sslip.io> since 3 December 2026; `/api/health` answered at every check. No external uptime monitor, so no percentage. 0 of 77 deployed runs failed because of Vanguard; 29 were lost to the free-tier providers' rate limits (`docs/results/deployed.md`). Met so far |

## 4. Out of scope

- **Compliance or certification.** Vanguard cannot establish accessibility compliance and does not stand in for testing with disabled people.
- **Training models on user data.** The A11y-CUA logs are used for reference statistics only; no data is used to train or prompt the agent.
- **Testing sites without permission.** A site may be added only by someone who owns it or is allowed to test it; the studio asks for this confirmation. Testing an owner's site after a verification snippet was planned for A4 and is **not built in this release**; the site type `own` exists in the contract for it.
- **Real payments.** Only the payment provider's sandbox is reachable.
- **PDF and email reports.** Planned for A4 and not built; reports are web pages and JSON from the API.
- **A fine-tuned local model as a fifth enforcement method.** Planned as a stretch goal and not built; local and other open models can be used through the OpenAI-compatible provider.
- **Native apps and desktop software.** Vanguard tests websites in Chromium only.
- **Accounts, teams and billing.** This release has no user accounts; labellers type a name in the labelling desk.

## 5. Success metrics

From the Lean Canvas (proposal, Section 10):
- runs per month;
- the share of runs in which Vanguard found executed leakage (simulations that would have been trusted without it);
- the checker's agreement with people (kappa).

## 6. Assumptions and dependencies

- The agent model is reached through the Gemini API or any OpenAI-compatible endpoint (Groq, Ollama, LM Studio). The free tiers limit the number of runs per day; an outage is recorded and the run is excluded from the rates.
- The worker needs a full Chromium, so Vanguard runs on a server or a laptop with Docker, not on a serverless host.
- The test sites were built by the team to a written specification, so results on them are indications, not independent benchmarks.
