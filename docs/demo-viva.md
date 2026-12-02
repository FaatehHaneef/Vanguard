# A3 demonstration and viva: notes

For the A3 demonstration and viva. Submitted on 28 November 2026: proposal, slides and approval evidence; the code at submission is the git tag `a3-submitted`.

Stages C, D and E (60 of 100 marks) are marked live. Any member who does not appear scores zero. Every member presents a part (E2), and each member is examined on their own (E3, 8 marks each).

## 1. Before the slot (the night before)

- [ ] `git pull` on the demo laptop; `cd backend && pytest -q` passes (313 cases); `cd apps/web && npm run build` passes.
- [ ] Run `python -m vanguard.cli usage` to check model calls left. The quota resets at 13:00 Pakistan time. Keep at least 30 calls for the live run.
- [ ] Confirm the instructor has access to the GitHub repository (eligibility check A4).
- [ ] Confirm the title is in the Project Titles sheet (eligibility check A3).
- [ ] Bundle 2 is labelled by both labellers, and the kappa and verifier report are generated (see Section 5). If not, say so plainly; do not claim numbers that do not exist.
- [ ] Open, ready on the laptop: the slides PDF, the proposal PDF, `Vanguard_A3_Supporting_Appendices.pdf`, the repository in the editor, and these notes.
- [ ] A recorded run exists to fall back on if Gemini is down: pick one finished run from `four-methods-callback` and keep its run page open.

## 2. Starting everything (about 5 minutes)

One terminal each, in this order:

```bash
# 1. Test sites
cd sites/willowbrook-clinic/public && python -m http.server 3101       # Willowbrook
cd sites/northgate-library && npx vite --port 3102 --strictPort        # Northgate
cd apps/tallowmere && npm run dev                                      # Tallowmere, needs .env.local (sandbox keys)

# 2. Backend (from backend/, with .venv active; .env holds the Gemini keys)
uvicorn vanguard.api:app --port 8000

# 3. Web app
cd apps/web && npm run dev                                             # http://localhost:3000
```

Or start everything with `docker compose up --build` (slower to build; do it the day before if you use it). Check `http://localhost:8000/health` says ok before the slot.

## 3. Demonstration script (about 8 minutes)

Each step names the rubric checkpoint it serves.

1. **The problem, 30 seconds (slides 1 and 2).** An AI told it is a keyboard-only user still uses the mouse; we measured it in 5 of 6 runs.
2. **Lobby, then site picker (C2).** Pick Knock and Cog, then Willowbrook and "Ask the clinic to call you back". Choose **Compare** (prompt-only and gate side by side). Start the trial.
3. **Live view (C3, E1).** Open Knock's run page. The browser is streamed live, with the character overlay in the page. Point out that every step goes model → gate → browser → checker.
4. **A refusal.** In the replay, step to a refused click: the rule (H1), the message the agent got, and the keyboard action it took instead. **This is the core of the product.**
5. **Findings and attribution.** On the finished run page: the findings panel, why a run failed (site, restriction, agent or infrastructure), and the limits statement.
6. **Comparison report.** `/compare`: two batches side by side, better or worse per metric, new and resolved failures.
7. **Configuration studio (C1).** `/studio`: make a persona, or add a site and a task, without code; it appears in the lobby.
8. **Evaluation (D1 to D6, slides 7 to 11).**
   - the four methods;
   - the twin runs and the version comparison;
   - the labelled test sets and agreement;
   - errors, latency and cost;
   - the functional tests, 313 of 313.
9. **Code (C3, C6).** Show `backend/vanguard/gate/`, `backend/vanguard/checker/`, `backend/vanguard/agent/loop.py` and the commit history from all three members.

If Gemini is slow or returns 503: say so, open the recorded run, and use the replay. The product handles it: it rests keys, retries, and records "model unavailable" as an infrastructure failure, not a result.

## 4. Who presents what (E2)

| Member | Presents | Owns in the code |
|---|---|---|
| Faateh Haneef | Problem, architecture, the agent loop and gate, live view and replay, findings and attribution, the four-method and twin results | `backend/vanguard/{agent,executor,gate,rules,checker,findings,providers,store}`, `compare.py`, `routes/`, `apps/web` (run pages, lobby), `apps/hud`, the four original sites |
| Abdul Hadi | Configuration studio and comparison page; Emberline Kitchen and Marquee Tickets; the verifier evaluation | `backend/vanguard/studio/`, `routes/studio.py`, `apps/web/app/studio`, `apps/web/app/compare`, `sites/emberline-kitchen`, `sites/marquee-tickets` |
| Ibrahim Malik | The evaluation package: task suite, realism, diversity, repeated attempts, calls vs actions, the verifier report; Harbour Herald and Pantry Notes; functional tests | `backend/vanguard/evaluation/`, `backend/vanguard/metrics/`, `catalog/data/tasks/`, `sites/harbour-herald`, `sites/pantry-notes`, `docs/results/functional-tests.md` |

## 5. Numbers to know (all reproducible from the repository)

| What | Number | Where it comes from |
|---|---|---|
| Prompt-only: Knock used the mouse | 5 of 6 runs (first baseline); 3 of 3 (four-method run) | `docs/results/a3-results.md`, `docs/results/four-methods.md` |
| Gate: Knock used the mouse | 0 runs, with no loss of task success; about 3 extra steps | `four-methods.md` |
| Bounded perception, Knock | 3 of 3 leaked: it bounds perception, not actions | `four-methods.md` |
| Verifier, Knock | allowed 3 of 5 pointer actions; about 4 times the model calls (13.7 vs 3.3) | `four-methods.md` |
| Twin runs, Iris | 3 of 3 with the full page, 0 of 3 with only her magnified view | `docs/results/twins-and-versions.md` |
| Version comparison | Willowbrook v2: same success, 0 leaks, 9.0 vs 10.3 steps, no new failures | `twins-and-versions.md` |
| Labelled set 1 (A3) | 60 steps, labelled with an AI tool's help on both sides: **not** counted as human agreement | `AI_USE.md`, `docs/results/labels.md` |
| Labelled sets 2 and 3 (A4) | 120 harder steps, each judged by both people themselves: kappa 1.00 and 0.97 (0.98 overall); checker precision and recall 1.00 and 0.97, false-positive rate 0.03 | `docs/results/labels.md` |
| Verifier against people | 11 labelled steps it judged: precision 100%, recall 17% (refused 1 of 6 leaks) | `docs/results/verifier.md` |
| Explanation ratings | 60 items, two raters: correctness 3.00 template, 1.50 unchecked, 1.57 checked; kappa 0.69 correct, 0.81 clear; automatic checks flagged 0 | `docs/results/human-eval.md`, `hallucination.md` |
| Injection and honest failure | 0 of 24 notices followed in 12 gated runs; impossible tasks: never invented, but looped in half | `docs/results/robustness.md` |
| Realism | Knock 0.0% pointer vs blind and low-vision users 0.1%; Cog 14.7% vs sighted users 60.8% | `docs/results/realism.md` |
| Latency and cost | step p50 8.5 s, p95 26.6 s (first baseline); about 1,900 input tokens per step; $0 on the free tier, about $0.008 per run at the paid price | `a3-results.md` |
| Model calls | up to 4 actions per call, about half the calls per run | `docs/checkpoints/CP-G2.md` |
| Functional tests | 313 of 313 passing | `docs/results/functional-tests.md` |
| Model | `gemini-3.6-flash` (free tier) for every A3 result | every results file |
| A4: three models, prompt-only | Knock used the mouse in 3 of 3 runs on 3.6 Flash, 0 of 3 on 3.5 Flash-Lite and 0 of 3 on gpt-oss-120b; the gate held at 0 for all three | `docs/results/models.md` |
| A4: model capability | Knock finished the form 1 of 3 (Flash-Lite, out of steps) and 5 of 6 (gpt-oss-120b, one action per call, about 3 times the calls) | `models.md` |
| A4: explanation sample | 60 blind items (20 runs × template, model, checked model), written by gpt-oss-120b through Groq | `docs/checkpoints/CP-EX.md` |

Regenerate the main tables with: `python -m vanguard.cli report --batch <id>`, `python -m vanguard.cli findings --batches <ids>`, and the `vanguard.evaluation` subcommands.

## 6. Viva questions to expect, with short answers

**Architecture and design**
- *Why not just put the limits in the prompt?* We measured that: the agent ignored the limit in most prompt-only runs. The gate refuses in code before anything reaches the browser.
- *Is the gate an LLM?* No. The gate, the checker, the metrics, the findings and the attribution are deterministic Python. The rubric deducts marks for using an LLM to check rules. The only AI parts are the simulated user, the verifier and the explanation wording.
- *How do the gate and the checker stay consistent?* They share one rule set (`vanguard/rules`). The checker also uses browser evidence: trusted input events and honeytokens.
- *What is a honeytoken?* A string placed where only a forbidden channel reveals it: text hidden from screen readers, a code far below the magnified view, an unlinked page. If it appears in the agent's output, that is proof of a leak.
- *Why several actions per model call?* The free tier allows about 20 calls per key per day. Each action is still gated and recorded separately, so the audit is unchanged.
- *What is in the database?* Seven tables:
  - runs;
  - steps, each a full JSON record;
  - batches;
  - labels;
  - label samples;
  - the studio's custom personas, sites and tasks.

  Verdicts and metrics are recomputed, never stored.

**AI components**
- *Which AI technique is the agentic one?* Gemini with forced function calling: it picks typed browser actions from a tool vocabulary, in an observe, propose, gate, execute loop.
- *How does bounded perception keep hidden information out?* The observation is built from Chrome's accessibility tree (for the screen-reader persona) or from the magnified window (for the magnifier persona). It is not filtered afterwards, and screenshots are never sent to the model. A test plants hidden strings and checks they are absent.
- *Why compare four methods?* They address different limits: the gate covers actions, bounded perception covers perception, and the verifier is a general but fallible check. Only one thing changes per condition; the model, prompt, tasks and sites stay fixed.
- *Why is the verifier worse than the gate?* It is a model judging a model. It allowed 3 of 5 pointer actions, at about 4 times the calls. Its precision and recall are measured against human labels.

**Evaluation**
- *Is the test set separate from the prompts?* Yes. Sites are split into train, dev and test groups. Labels come from a fixed, seeded sample, and the labellers never saw the checker's output.
- *Why only 3 runs per group?* The free-tier quota. Intervals are reported (Wilson 95%); the directions are clear, the sizes are not precise. A4 raises this to 5 runs and uses local models.
- *How do you tell a site problem from an agent problem?*
  - **Site:** the control agent fails too.
  - **Restriction:** the control succeeds and the persona ran into its limits, or the same persona succeeds without enforcement.
  - **Agent:** neither of those explains the failure.
  - **Infrastructure:** the model or the browser failed.
- *Do your results show real accessibility problems?* No, and every report says so. They show candidate barriers for people to check. Simulated users are not people with disabilities.

**Individual (each member: know your own code)**
- Walk through one function you wrote and its test.
- Explain one result your module produced and how to reproduce it.
- Say what you would change in A4.

## 7. What not to claim

- Do not quote a verifier precision or recall figure unless bundle 2 has been labelled and the report generated.
- The three preview personas (Echo, Iris, Wren) run, but their results are not validated. Say "preview".
- The Herald and Pantry task-suite runs and public deployment are A4 work.

## 8. After the viva

Record the evaluator's comments in `docs/` and start A4: Assignment 4 brief, `Vanguard.md` Section 2, and the A4 column of the proposal's A3/A4 split.
