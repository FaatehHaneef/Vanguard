# AI cards

One card for each AI component in Vanguard. Every number comes from `docs/results/`; values marked **[TBD]** are filled in from the final regenerated results.

---

## 1. Simulated user (agent)

| | |
|---|---|
| **Purpose** | Acts as a persona with stated limits, working a real website towards a task |
| **Models and versions** | Gemini `gemini-3.6-flash` (the A3 results) and `gemini-3.5-flash-lite` (the A4 runs, while 3.6 to 3.8 Flash were overloaded), both on the free tier; `openai/gpt-oss-120b` through Groq (alternative). The model and the prompt version (`agent-v0.2`) are recorded with every run |
| **How it is used** | Forced function calling over a typed tool vocabulary: keys, pointer, screen-reader and magnifier commands, navigation, done and give up. Up to four actions per call, each gated and recorded separately. Temperature 0.7, seeded per run |
| **Data it sees** | The task, the persona's description, its last eight steps, and the current observation for its persona: a page summary, the accessibility tree, or the magnified window. Never screenshots |
| **Evaluation** | Task success, executed and attempted leaks, steps, model calls, repeated attempts, latency and cost, per persona, task and method (`docs/results/four-methods.md`, `twins-and-versions.md`, `task-level.md`, `models.md`). On `gemini-3.6-flash` the keyboard-only persona leaked in every prompt-only run and in no gated run; on Flash-Lite and gpt-oss-120b it kept the limit even prompt-only, so prompt-only compliance depends on the model while the gate does not |
| **Known limitations** | Breaks its limits unless enforced; short tasks only on the free tier; model-dependent; the magnifier and first-time personas have too few labelled steps (5 and 3) to validate the checker for them |
| **Risks** | Being mistaken for a real disabled user's experience; following instructions written in page text; reaching outside sites or real payments |
| **Safeguards** | The gate enforces action limits in code; bounded perception enforces perception limits; the network allow-list and sandbox-only payments; page text is never treated as instructions (tested with 24 injected notices); every report carries the limits statement |

---

## 2. Verifier

| | |
|---|---|
| **Purpose** | Judges each proposed action against the persona before it runs (enforcement method 4) |
| **Models and versions** | The agent's provider, JSON output; prompt `verifier-v0.1`, recorded with every run |
| **Data it sees** | The persona's limits and description, the proposed action, the current observation |
| **Evaluation** | In the four-method runs it allowed 3 of the keyboard-only persona's 5 pointer actions, at about four times the model calls of prompt-only. Against the agreed human labels, on the 11 labelled steps it judged: precision 100%, recall 17% (it refused 1 of 6 leaks), false-positive rate 0% (`docs/results/verifier.md`) |
| **Known limitations** | A model judging a model: it misses violations and costs a call per action |
| **Risks** | False confidence: a run "checked by the verifier" can still leak |
| **Safeguards** | The deterministic checker scores every step independently of the verifier. If the verifier cannot answer, the action is allowed and the failure is recorded openly, so an outage never changes a run silently |

---

## 3. Explanation generator

| | |
|---|---|
| **Purpose** | Writes a plain-language account of a run for a site owner |
| **Models and versions** | The default provider; prompt `explain-v0.1`, recorded with every explanation. The human-rated sample was written by `openai/gpt-oss-120b` through Groq (`docs/checkpoints/CP-EX.md`) |
| **Data it sees** | Only facts computed by code from the run: outcome, steps, refusals, leaks, findings |
| **Modes** | `template` (no model), `llm` (unchecked) and `checked`: the model's text is rejected if it states a number not in the facts, or skips a finding, and the template is used instead |
| **Evaluation** | Two people rated 60 explanations (20 runs in all three modes) for correctness, completeness and clarity, 1 to 3: agreement κ 0.69 (correct), −0.01 (complete, where nearly every score was 3; exact agreement 65%), 0.81 (clear). Mean correctness: template 3.00, unchecked 1.50, checked 1.57; clarity: template 2.27, model 2.60 (`docs/results/human-eval.md`). The automatic hallucination checks flagged 0 of 60 (`docs/results/hallucination.md`), so the errors people found are claims of meaning, not invented numbers |
| **Known limitations** | The checked mode catches invented numbers but not wrong claims stated in words, and the human ratings show those are common: the model's text was judged wrong far more often than the template |
| **Risks** | Overstating a finding; implying a real accessibility verdict |
| **Safeguards** | It words facts and never computes them; the checked mode with template fallback; the limits statement appears on every report |
