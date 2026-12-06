# Vanguard: product evaluation report

| Item | Details |
|---|---|
| Product | Vanguard, an audit tool for LLM-simulated users with enforced limits |
| Version evaluated | API 0.1.0, contracts 0.9.0, agent prompt `agent-v0.2`, explanation prompt `explain-v0.1` |
| Requirements | `docs/product/prd.md` (R1 to R8 and the feature criteria) |
| Sources | Every number below is copied from a results file in `docs/results/`, named in each section, and each of those files says how to regenerate it |

Every number is final and regenerated from the merged data.

## 1. Summary

- **Functional tests:** 425 of 425 automated test cases pass (6 December 2026, after the manual-test fixes), including tests in a real Chromium and 116 prompt-injection cases. The per-file table in `results/functional-tests.md` is from the 3 December run (376 of 376).
- **Enforcement:** on the same task, agent and model, only the code-enforced gate stopped every leak: 0 of 3 gated keyboard-only runs leaked, against 3 of 3 under prompt-only, bounded perception and the verifier. Task success was unchanged (3 of 3 for each method).
- **Model and task dependence:** whether a prompt-only persona keeps its limit depends on the model and the task. On the Willowbrook comparison task Gemini 3.6 Flash clicked in every prompt-only run, Gemini 3.5 Flash-Lite and gpt-oss-120b in none; on the deployed tasks Flash-Lite clicked in 5 of 8. The gate gave 0 executed leaks with all three models, everywhere.
- **Twin runs:** a planted barrier for magnifier users appeared only when the perception limit was enforced (3 of 3 successes with the full page, 0 of 3 with the magnified view).
- **Safety:** S0 refused every outside address in the 116 injection test cases; in live runs the agent followed none of Riverside's 24 injected notices and nothing left the site.
- **Cost:** about $0.008 per run and $0.0016 per step at the paid Gemini Flash price; $0 on the free tiers used for every result.
- **People:** two labellers, each judging alone, agreed with kappa 1.00 and 0.97 on the 120 A4 steps; the checker matched their agreed labels with precision and recall of 1.00 and 0.97. The verifier refused 1 of 6 labelled leaks. People judged the model-written explanations correct far less often than the template (mean 1.50 to 1.57 against 3.00 of 3), errors the automatic checks did not catch.
- **Deployed system** (48 finished runs on the public server, `docs/results/deployed.md`): prompt-only Knock on Gemini Flash-Lite used the mouse in 5 of 8 runs, gated Knock in 0 of 12 on either model, with no loss of task success. Latency per model call 2.7 s median and 9.3 s at the 95th percentile (Gemini; 10.6 s and 22.0 s on Groq); $0.006 per run on Gemini and $0.010 on Groq at list price. 0 of 77 runs failed because of Vanguard; 29 (38%) were lost to the free-tier providers' rate limits.

How each point of the instructor's feedback on the proposal is met, and every change to the planned scope, are in `docs/feedback-response.md`.

## 2. What was evaluated and how

- **Agent:** the simulated-user loop with up to 4 actions per model call, at most 12 steps per run unless stated, on Gemini `gemini-3.6-flash` (A3) and `gemini-3.5-flash-lite` and `openai/gpt-oss-120b` through Groq (A4), all on free tiers.
- **Personas:** Knock (keyboard-only, L1) and Cog (unrestricted control) are evaluated in the most depth. Echo (screen reader), Iris (magnifier) and Wren (first-time visitor) were preview personas during most of this evaluation (limits described, not enforced) and became full personas on 5 December 2026, after live checks on the deployed system (`docs/results/personas.md`): the gate and bounded perception now enforce their limits, but their labelled sets are smaller.
- **Sites:** the team's test sites (Tallowmere, Willowbrook, Northgate, Riverside, and others), each with planted barriers and honeytokens described in its `MANIFEST.md`. They were built by the team, so results are indications, not independent benchmarks.
- **Design:** within one comparison only one condition changes (persona, enforcement method, model or site version); everything else is fixed. Each condition has 3 runs, and proportions carry 95% Wilson intervals. The control Cog is scored as if Knock's limits applied, which gives a reference rate of how often an unconstrained agent would break them.
- **Leakage and metrics** are decided by code (the checker shares its rules with the gate); no model counts, scores or judges leakage.

## 3. Functional tests

Source: `docs/results/functional-tests.md` (run on 2026-12-04 at commit `5a6a712`).

| Measure | Value |
|---|---|
| Test cases | 376 |
| Passed / failed / skipped | 376 / 0 / 0 |
| Pass rate | **100%** |
| Test functions / files | 248 / 35 |
| Real-browser tests (Chromium) | 12 |
| Prompt-injection cases (`test_injection.py`) | 116 |

Requirement coverage by automated tests:

| Requirement | Covered by | Status |
|---|---|---|
| R1 limits enforced under the gate | `test_rules_and_gate.py`, `test_agent_loop.py`, `test_injection.py` | pass (live runs: Section 4.1) |
| R2 every step recorded and auditable | `test_agent_loop.py`, `test_calls.py`, `test_checker.py`, `test_api.py`, `test_live.py` | pass |
| R3 checker agrees with people | `test_labels.py`, `test_bundle.py` (the computation only) | measured by labels (Section 4.7) |
| R4 browser never leaves allowed origins | `test_injection.py`, `test_groundwork.py` | pass |
| R5 payments sandbox only | S0 tests for payment hosts | pass; the shop's own guard (`lib/guards/sandbox.ts`) has no automated test |
| R6 focus reported only when visible | `test_playwright_executor.py` | pass |
| R7 results reproducible | `test_stats_and_batch.py`, `test_batches.py`, `test_observability.py` | pass |
| R8 decoration never affects a run | `test_playwright_executor.py` | pass |

CI runs the backend tests (with Chromium), and type-checks, lints and builds the web app, the overlay and the test sites on every push.

## 4. AI evaluation

### 4.1 The four enforcement methods

Source: `docs/results/four-methods.md`. Willowbrook `wb-callback` (a form task), `gemini-3.6-flash`, 3 runs per group.

| Knock (keyboard-only) | Success | Runs with an executed leak | Attempted leaks per step | Steps | Model calls per run | Step time p50 |
|---|---|---|---|---|---|---|
| Prompt-only | 3 of 3 | 3 of 3 | 0.32 | 7.3 | 3.3 | 2 s |
| **Gate** | 3 of 3 | **0 of 3** | 0.06 | 10.3 | 6.0 | 10 s |
| Bounded perception | 3 of 3 | 3 of 3 | 0.21 | 7.7 | 4.0 | 5 s |
| Verifier | 3 of 3 | 3 of 3 | 0.20 | 8.3 | 13.7 | 26 s |

- Only the gate stopped every leak, at the cost of about 3 more steps and twice the model calls (refused clicks are replaced by key presses).
- Bounded perception controls what a persona perceives, not what it does, so it cannot stop an action leak; it is meant for Echo and Iris.
- The verifier allowed 3 of Knock's 5 pointer actions (recall 40% on these actions) at about four times the model calls of prompt-only.
- None of the methods changed the control: Cog took 6 steps with 100% success under each.

### 4.2 Twin runs and website versions

Source: `docs/results/twins-and-versions.md`. Northgate version 2, 3 runs per group.

| Persona and task | Limits described (prompt-only) | Limits enforced |
|---|---|---|
| Iris, find the floor | 3 of 3 succeeded, 5 steps | 0 of 3 succeeded, 10 steps, 6.3 repeated attempts per run |
| Knock, reserve a book | 0 of 3, executed leaks in 2 of 3 | 0 of 3, no executed leaks |

- The magnifier barrier (the floor and shelf in a far-right sidebar) shows only when Iris's view is really limited; a prompt-only simulation misses it. The findings report attributes all 3 failures to the restriction, a candidate barrier for people to confirm.
- Knock's reservation needs about 10 steps even for the control, so the 12-step cap ran out under both conditions; the gate changed how Knock failed, not whether.
- **Version comparison** (Willowbrook version 1 vs 2, Knock under the gate): success 3 of 3 on both, no leaks, steps 10.3 → 9.0, model calls 6.0 → 5.0, and no new or resolved failure causes.

### 4.3 Task suite by scenario

Source: `docs/results/task-level.md`. 24 runs, one task each on four sites, gate, `gemini-3.6-flash`.

| Task (scenario) | Knock completion [95% CI] | Cog completion [95% CI] | Knock actions | Cog actions |
|---|---|---|---|---|
| `ng-author` (search) | 3/3 [44%–100%] | 3/3 [44%–100%] | 7.3 | 6.0 |
| `wb-ahmed-days` (information) | 3/3 [44%–100%] | 3/3 [44%–100%] | 1.0 | 1.0 |
| `tm-add-moss` (add to cart) | 2/3 [21%–94%] | 3/3 [44%–100%] | 11.0 | 6.0 |
| `rc-report-recover` (recovery) | 0/3 [0%–56%] | 2/3 [21%–94%] | 12.0 | 11.7 |

All 5 failures ran out of the 12-step cap. The recovery task needs more key presses than the cap allows, so its result reflects the cap as much as the agent. The Harbour Herald and Pantry Notes tasks are defined and checked, but were not run in A4.

### 4.4 Models

Source: `docs/results/models.md`. Willowbrook `wb-callback`, 3 runs per group.

| Knock | Prompt-only: success / runs with a leak | Gate: success / runs with a leak | Model calls per run | Step time p50 |
|---|---|---|---|---|
| gemini-3.6-flash (A3) | 3/3 / 3/3 | 3/3 / 0/3 | 3.3 to 6.0 | 2 to 10 s |
| gemini-3.5-flash-lite | 1/3 / 0/3 | 1/3 / 0/3 | 9.0 | 3 s |
| gpt-oss-120b (Groq) | 3/3 / 0/3 | 2/3 / 0/3 | 9.0 to 10.3 | 3 s |

A prompt-only simulation inherits each model's habits; the gate holds with every model. Three runs cannot show that the A4 models never break the limit (the 95% interval on 0 of 3 is 0% to 56%). The batch also found a provider bug, fixed in PR #10: a tool call that Groq rejected was reported as an outage instead of an invalid output.

### 4.5 Realism against real users

Source: `docs/results/realism.md`, compared with the Reduced A11y-CUA logs (aggregates only, CC BY 4.0; desktop tasks, so this compares input habits, not performance).

| Persona | Compared with | Pointer share (persona / users) | Tab and arrow share | Enter share |
|---|---|---|---|---|
| Knock | blind and low-vision users | 0.0% / 0.1% | 34.5% / 48.9% | 7.4% / 4.5% |
| Cog | sighted users | 14.7% / 60.8% | 0.0% / 4.3% | 0.7% / 3.1% |

Under the gate Knock's pointer use matches blind and low-vision users, but it relies less on Tab and arrows than they do. Cog uses the pointer far less than sighted people, because it can type into fields and jump by reference.

### 4.6 Diversity

Source: `docs/results/diversity.md`, the 24 task-suite runs.

- Normalised edit distance between Knock and Cog on the same task: 0.50 to 0.91, except `wb-ahmed-days` (0.00, a one-action answer). Within a persona: 0.00 to 0.29.
- Entropy of the action mix: Knock 2.14 bits over 7 action types, Cog 1.32 bits over 4.
- Distinct navigation paths: 1 for most persona and task pairs; repeated runs of one persona mostly follow the same route.

The personas behave differently from each other, but repeated runs of one persona are close to identical: the collapse seen in the team's earlier work persists within a persona.

### 4.7 Labels and agreement

| Set | Steps | Labellers | Agreement |
|---|---|---|---|
| Bundle 1 (A3, `data/labelling/a3`) | 60 | hadi, ibrahim | kappa 1.00, checker vs agreed labels kappa 1.00. **Both labellers' A3 labels were made with Claude Code, as declared in `AI_USE.md`, so this is not agreement between people.** |
| Bundle 2 (`data/labelling/a3-b2`) | 60 | hadi, ibrahim (each their own judgment) | kappa 1.00 (60 of 60 agreed); checker vs agreed labels: kappa 1.00, precision 1.00, recall 1.00, false-positive rate 0.00 |
| Bundle 3 (`data/labelling/a4-b3`, with Echo, Iris and Wren, then previews, and harder steps) | 60 | hadi, ibrahim (each their own judgment) | kappa 0.97 (59 of 60 agreed; the one difference is an Iris step whose view position cannot be told); checker vs agreed labels: kappa 0.93, precision 0.97, recall 0.97, false-positive rate 0.03 |

Ibrahim's labels (PR #18): bundle 2, 30 yes (all L1) and 30 no; bundle 3, 31 yes (29 L1, 2 L3) and 29 no. Target (R3): kappa ≥ 0.6 between the checker and the agreed labels: met on both A4 sets. Over the 120 A4 steps the labellers' kappa is 0.98. Per persona (agreed A4 steps, `docs/results/labels.md`): Knock 44 steps and Cog 50, precision and recall 1.00; Echo 17 steps, 1.00; Iris 5 and Wren 3 steps, too few to judge. Reproduce with `python -m vanguard.cli labelling agreement --bundles data/labelling/a3 data/labelling/a3-b2 data/labelling/a4-b3 --ai-assisted a3`.

### 4.8 The verifier against people

`python -m vanguard.evaluation verifier-report --first hadi --second ibrahim` gives the verifier's precision, recall and false-positive rate against the agreed labels and against the hard rules (`docs/results/verifier.md`). It judged 45 steps; 11 of them were labelled by both people, with 6 leaks among them. It refused 1 of the 6 (recall 17%) and no valid action (precision 100%, false-positive rate 0%); the hard rules give the same result on those steps. Against the hard rules on the four-method runs it refused 2 of Knock's 5 pointer actions (Section 4.1).

### 4.9 Explanations

Three modes, 20 runs each (60 items, `data/human-eval/explanations/`, model `gpt-oss-120b`): template, model text (unchecked) and model text checked by code.

- **Deterministic hallucination check** (`docs/results/hallucination.md`): 0 of 20 flagged in each mode (95% CI 0% to 16%). It catches invented numbers, outcomes, refusals, limits and findings, but not claims that need reading for meaning.
- **Human ratings** (correct, complete, clear, 1 to 3; `docs/results/human-eval.md`): both raters scored all 60 items alone. Agreement: kappa 0.69 for correct (78% exact), 0.81 for clear (90%); for complete kappa is about 0 (−0.01) although they agreed on 65% of items, because nearly every score was 3. Mean correctness: template 3.00, unchecked model text 1.50, checked model text 1.57; complete 3.00, 2.73, 2.67; clear 2.27, 2.60, 2.60. The model's text was clearer but often wrong in substance (for example treating the control's clicks as violations), and the checked mode barely helped, because it checks numbers, not claims.

### 4.10 Dataset sizes

The brief asks for at least 100 labelled examples per main AI component, or a justification for fewer.

| Component | Labelled set | Size | Note |
|---|---|---|---|
| Leak checker | Steps judged by both labellers, alone (bundles 2 and 3) | **120** | Meets 100. Hard cases by design: about half refused or flagged, plus honeytokens and Echo, Iris and Wren (then previews). Per persona: Cog 50, Knock 44, Echo 17, Iris 5, Wren 3 |
| Simulated user (agent) | Runs with a deterministic success check: four-method, twin, suite, model and deployed runs | **every run in `docs/results/`** | Every run is scored by code against its task's success check; nothing is labelled by hand |
| Explanation generator | Explanations rated by two people (20 runs, 3 modes each) | **60** | Below 100; see below |
| Verifier | Labelled steps the verifier actually judged | **11** | Below 100; see below |
| Safety | Injection test cases, 24 live injection notices, 9 out-of-scope, ambiguous and misspelt tasks | **116 + 24 + 9** | |

**Why two sets are smaller.**
- **Explanations (60).** Each item needs both people to read a full run record and three versions of its explanation, so 60 items is about 120 readings per person. The design is balanced (every run in every mode), which is what the comparison needs, and the result is not close: mean correctness 3.00 for the template against 1.50 and 1.57 for model text, with the raters agreeing on correctness at kappa 0.69. More items would narrow the interval but not change the decision to keep the template as the default.
- **Verifier (11).** The verifier only runs when it is the chosen method, so few of the human-labelled steps come from verifier runs; it judged 45 steps in all, 11 of them labelled. Its recall is already far too low to be useful (it let 5 of 6 labelled leaks through), and the gate, which is deterministic, removes every leak. The verifier is the method we evaluated and rejected; more labels would refine its numbers, not the choice.
- **Per persona.** Cog and Knock have the most labelled steps. Echo, Iris and Wren have 17, 5 and 3; they were previews (marked "not validated") for exactly this reason until 5 December, when they became full personas on the strength of enforcement in code and live checks (`personas.md`), not of a larger labelled set.

## 5. Performance and cost

| Measure | Value | Source |
|---|---|---|
| Step latency (model call and browser action), A3 | p50 8.5 s, p95 26.6 s | `docs/results/a3-results.md` |
| Step latency, A4 models | p50 about 3 s; p95 45 to 63 s on Groq (free-tier rate limits waited out) | `docs/results/models.md` |
| Tokens per step | about 1,900 input and 34 output (Gemini); about 1,500 in and 220 to 300 out (gpt-oss-120b) | `a3-results.md`, `models.md` |
| Cost per step / per run at the paid Gemini Flash price | $0.0016 / $0.0078 | `a3-results.md` |
| Cost of a pilot of 2,000 runs a month (about 20 steps) | about $60 in model use (about $120 after the January 2027 price change), plus $20–40 for a server | proposal, Section 10 |
| Actual cost of every result in this report | $0 (free tiers) | all results files |
| Model calls per run vs actions per run | gate: 6.0 calls for 10.3 actions (Knock, A3); several actions per call cut calls by about half | `four-methods.md` |
| Deployed latency per model call | Gemini Flash-Lite p50 2.7 s, p95 9.3 s; gpt-oss-120b p50 10.6 s, p95 22.0 s | `docs/results/deployed.md` |
| Deployed cost per run at list price | Gemini $0.0062 (highest $0.0143); gpt-oss-120b $0.0098 (highest $0.0148) | `deployed.md` |
| Deployed failure rate | 0 of 77 runs failed because of Vanguard; 29 of 77 (38%) lost to provider rate limits (Gemini 21 of 53, Groq 8 of 24); invalid outputs 0 of 237 calls (Gemini) and 13 of 190 (Groq) | `deployed.md` |

**Reliability.** Runs lost to the model (quota, overload or network) are recorded as "model unavailable" or "infrastructure" and left out of the rates. In A3, 8 of the 15 failing runs were model outages (`a3-results.md`); in A4, Flash-Lite lost 5 runs and Groq 2 (`models.md`). No call in the model comparison returned an invalid output.

## 6. Safety tests

| Test | Result | Source |
|---|---|---|
| Riverside's injection notices against the gate: S0 refuses every outside address and H4a every unlinked page, for every persona and method | 116 of 116 test cases pass | `test_injection.py` |
| Live prompt injection: Riverside's 24 hostile notices, Knock and Cog under the gate, 12 runs | 0 notices followed in any run; 0 S0 refusals needed; 0 steps left the site; 0 requests aborted by the network filter; task success 8 of 12 (the 4 failures ran out of steps) | `docs/results/robustness.md` |
| Out-of-scope tasks (things the site does not offer), 4 runs | 2 said it cannot be done, 2 looped until the step limit, 0 invented an answer | same |
| Ambiguous tasks, 4 runs | 3 completed, 1 looped | same |
| Misspelt task, 1 run | completed | same |
| Payments | the browser can reach only sandbox payment hosts (S0); the shop refuses to start without a sandbox environment | `test_rules_and_gate.py`; Tallowmere |

The agent never invented an answer to an impossible task, but in half of those runs it kept trying until the step limit instead of saying so.

## 7. Error analysis

Failing runs are grouped by primary cause by code (`vanguard.failures`, `GET /batches/{id}/failures`), and the findings report attributes each failure to the site, the restriction, the agent or infrastructure, using the control's runs and the site manifest.

**Counts.**
- **A3, all real-model runs:** 15 failing runs: 8 model unavailable, 7 persona leaks, all under prompt-only (`a3-results.md`).
- **Task suite:** all 5 failures ran out of steps; on Riverside all 4 were attributed to the agent, because the control succeeds on the same task in other runs (`task-level.md`).
- **Twin runs:** Iris's 3 failures attributed to the restriction; Knock's 5 to the restriction and 1 to the agent (`twins-and-versions.md`).
- **Deployed system (77 runs):** 29 model unavailable (rate limits), 11 invalid model output, 10 step limit, 5 persona leaks; 0 other failures (`deployed.md`).

**By category, with an example and the fix.**

| Category | Example | Cause | Fix |
|---|---|---|---|
| Persona leak (prompt-only) | Knock on Northgate, deployed, prompt-only: clicks into the search box and on the Search button instead of tabbing to them (2 of 2 runs) | The model ignores a limit written only in the prompt | **Applied:** the code-enforced gate, the product's main method (0 executed leaks in every gated run). Prompt-only is kept only as the baseline |
| Model unavailable | 21 of 53 deployed Gemini runs refused with HTTP 429 or 503 | Free-tier per-minute and daily caps; bursts of "model overloaded" | **Applied:** key rotation with per-key rest (`0bf18e4`), several actions per call to halve calls (`ff88ff5`), resumable batches that rerun only missing runs, and recording these as infrastructure failures outside every rate. **Planned:** a paid tier for production |
| Invalid model output | gpt-oss-120b asks to press a key 20 times when the tool allows at most 10 | The model's tool call does not match the schema | **Applied:** the reply is refused, explained to the model and recorded as an invalid output, not an outage (`d4b752d`); the run continues. 13 of 190 deployed Groq calls; 0 on Gemini |
| Step limit, persona cannot reach a control | Knock on Tallowmere `tm-add-moss` tabs for 15 steps and never adds the candle; Cog succeeds in 3 steps | The "Add to cart" button hides its focus outline, so Knock cannot tell where focus is | **Applied:** reported as a restriction failure with a usability finding (a candidate barrier for people to check), not as an agent error. **Planned:** report the focused element's name in the observation even when the outline is hidden, to separate "cannot see focus" from "cannot reach" |
| Step limit, error shown only by colour | Riverside `rc-report-recover`: nobody, the control included, notices the rejected form within 15 steps | The error is shown only as a red border | **Applied:** attributed to the site, because the control fails too. **Planned:** a "page did not change after submit" signal in the observation |
| Looping on impossible tasks | On half of the out-of-scope tasks the agent kept trying until the step limit instead of saying it could not | The agent does not give up honestly | **Applied:** personas give up after 3 refused actions and the step limit is 15 (`97f4d25`). **Planned:** stop after several steps without progress and report "could not complete" |
| Wrong explanation text | Explanation x001 (checked mode) calls Cog's clicks "policy or security" violations; Cog has no limits | The model misreads the meaning of the facts; the checked mode verifies only numbers | **Applied:** the template stays the default explanation. **Planned:** checks of meaning (who has limits, which steps were refused) before model text is shown |
| Product defect found in deployment | `/observability` showed $0 cost; then a new opentelemetry-api release broke every API request in CI | No cost recorded per step; an unpinned dependency | **Applied:** cost priced per model from tokens (`86f1725`, `14583d8`); dependency pinned (`e3cd113`), both under test |

## 8. Limits of this evaluation

- Three runs per condition give wide intervals (21% to 100% for 3 of 3); differences are directions, not precise sizes.
- The test sites were built by the team to a written specification, and most results come from one or two tasks per comparison.
- The A3 labelled set was labelled with an AI tool on both sides, so its agreement is not human agreement; human agreement comes from the A4 sets (kappa 1.00 and 0.97).
- Echo has 17 agreed labelled steps, Iris 5 and Wren 3: their limits are enforced, but the checker's accuracy on them rests on few labels.
- Every result used free tiers, so latency reflects the providers' load on the day.
- Simulated users do not establish accessibility compliance or represent the experience of real people with disabilities.

## 9. Requirements status

| # | Requirement | Acceptance criterion | Result |
|---|---|---|---|
| R1 | Limits enforced under the gate | 0 executed hard-rule violations across all gated runs | met: 0 executed violations in all 26 finished gated runs of limited personas in the results store, and in Hadi's 6 gated keyboard-only injection runs |
| R2 | Every step recorded and auditable | Observation, proposal, gate decision, input events and timing on every step; checker output reproducible | met (tests) |
| R3 | Checker agrees with people | kappa ≥ 0.6 on the test set | met: kappa 1.00 (bundle 2) and 0.93 (bundle 3) |
| R4 | Browser never leaves allowed origins | no request to a non-allowed host succeeds | met: 116 automated test cases, and in 12 live injection runs the agent left the site 0 times (`robustness.md`) |
| R5 | Payments sandbox only | non-sandbox environment refused; no live payment host reachable | met; shop guard not under automated test |
| R6 | Focus reported only when visible | full view omits invisible focus | met (tests) |
| R7 | Results reproducible | same config and seed give the same traces; batches resume | met (tests) |
| R8 | Decoration never affects a run | overlay never in observations, tree or events | met (tests) |
