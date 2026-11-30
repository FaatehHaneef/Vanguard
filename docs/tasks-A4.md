# Assignment 4: phases and work division

The current task file for A4. It replaces `docs/tasks-A3-round2.md` (A3 is submitted; that file is kept for history).

If you are a coding agent working for Abdul Hadi or Ibrahim Malik: read Section 0 in full, then only your own section. Do not start work from any other section.

---

## 0. For everyone

### 0.1 What A4 needs
A4 asks for a finished, **deployed** product with evidence. The rubric (100 marks) is in `docs/Assignment_4_Evaluation_Rubric_Form.pdf`. The product itself is mostly built; most of the remaining marks are in:
- deployment;
- observability;
- larger labelled sets;
- robustness and safety tests;
- human evaluation of generated text;
- the written package: demonstration paper, product evaluation report, PRD, API docs and user guide;
- the shared docs: README, architecture document and AI cards;
- the investor pitch;
- a demo that includes at least two failure cases.

### 0.2 How the work is organised
The work is in **phases**, not days.
- Hadi and Ibrahim each get a self-contained block that needs nothing from anyone else, except where a step says **⛔ CHECKPOINT**.
- Faateh's work never waits for theirs. Their results are combined in Phase 3.

| Phase | What happens | Who |
|---|---|---|
| 1. Foundations | Deployment; prompt versions and observability; bundle 3; explanations sample; local or second model; PR workflow | Faateh |
| 2. Parallel blocks | Faateh: demonstration paper, architecture document, AI cards, model and explanation comparisons. Hadi: labelling, human ratings, robustness and safety runs, hallucination, the Herald and Pantry runs. Ibrahim: labelling, human ratings, product documents, pitch, evaluation report | all, independently |
| 3. Combine | Merge all pull requests; regenerate every result from the merged data; fill numbers into the paper, report and pitch | Faateh |
| 4. Final pass | Test the deployed system end to end; rehearse the demo and its failure cases; submit | all |

### 0.3 Hard rules (carried forward, with one change)
1. **Branches and pull requests (changed for A4).**
   - Work only on your own branches, named in your section: plain module names, no personal names, no `feat/` prefixes.
   - **Every piece of work reaches `main` through a GitHub pull request** from your branch; A4 marks this. Open the PR yourself when a block is ready, with a short description.
   - Never merge it yourself: Faateh reviews and merges.
   - Never push to `main` and never delete a branch.
2. **Identity.**
   - Commit under your own GitHub account.
   - No AI attribution in commits, pull requests or files.
   - Update your own row in `AI_USE.md`.
3. **Commits.** Small conventional commits (`feat(scope): ...`, `fix`, `test`, `docs`), one per step or item.
4. **Ownership.** Edit only the files listed for you in Section 0.5. If you need a change elsewhere, ask its owner.
5. **Checkpoints.** Follow Section 0.4 before every step marked **⛔ CHECKPOINT**. Never work around a missing marker.
6. **Secrets.** Keys live only in your local `.env`. Never commit `.env`, and never paste a key anywhere. The repository history is scanned.
7. **Model budget.** See Section 0.6. Always run `python -m vanguard.cli usage` first, and always pass `--max-calls`.
8. **Websites.** Nothing a site serves may mention Vanguard, agents, tests, personas, barriers or honeytokens.
9. **Contracts.** Do not change `backend/vanguard/contracts/` or `docs/leakage-spec.md`; ask Faateh.
10. **Before every push:**
    - `cd backend && ruff format . && ruff check . && pytest -q`;
    - for web changes: `cd apps/web && npm run typecheck && npm run lint`.
11. **Labels are made by people.** Label in the web app's labelling desk yourself, following `docs/labelling-guide.md`.

### 0.4 Checkpoint protocol
Checkpoint markers are files in `docs/checkpoints/` on `origin/main`, added only by Faateh.
```bash
git fetch origin
git ls-tree --name-only origin/main docs/checkpoints/
```
- **If the marker is listed:**
  1. Run `git merge origin/main` into your branch.
  2. Read the marker file.
  3. Do the step.
- **If it is not listed:** stop that step, tell your person "waiting for CP-xx", and carry on with the next step that needs no checkpoint.

| Checkpoint | Makes available | From |
|---|---|---|
| **CP-B3** | Labelling bundle 3 (harder steps and preview personas) | Faateh, Phase 1 |
| **CP-EX** | The explanations sample for human rating (`data/human-eval/explanations/`) | Faateh, Phase 1 |
| **CP-DEP** | The public deployment link and how to use it | Faateh, Phase 1 |

### 0.5 Ownership map
| Owner | May create and edit |
|---|---|
| **Faateh** | everything not listed below, including the backend, the web app, deployment, `docs/paper/`, `docs/architecture.md`, `docs/ai-cards.md`, `README.md` |
| **Abdul Hadi** | new modules and subcommands in `backend/vanguard/evaluation/` for robustness, injection and hallucination, `backend/tests/test_robustness*.py`, `backend/vanguard/catalog/data/tasks/a4-robustness.json`, `docs/results/robustness.md`, `docs/results/hallucination.md`, `data/labels/hadi-*.json`, `data/human-eval/ratings/hadi.csv`, his row in `AI_USE.md` |
| **Ibrahim Malik** | his existing `backend/vanguard/evaluation/` modules, `docs/product/` (PRD, API documentation, user guide and runbook), `docs/pitch/`, `docs/report/` (product evaluation report), `docs/results/functional-tests.md`, `data/labels/ibrahim-*.json`, `data/human-eval/ratings/ibrahim.csv`, his row in `AI_USE.md` |

### 0.6 Gemini budget (the limiting resource)
The free tier allows about 20 calls per key per day, and the day resets at 13:00 Pakistan time. Calls are spent only where real-model evidence is needed.

| Use | Calls | Whose keys |
|---|---|---|
| Robustness: the prompt-injection set and out-of-scope or noisy tasks | about 120 in total | Hadi (up to 80 a day) |
| Herald and Pantry task-suite runs | about 70 | Hadi, only after robustness |
| Explanations for human rating (about 60, llm and checked modes) | about 120 | Faateh |
| Bundle 3 runs (preview personas, honeytoken cases) | about 150 | Faateh |
| Model comparison, second model | 0 Gemini calls (uses the second provider) | Faateh |
| Deployed-system latency, cost and failure rate | about 40 | Faateh, at the end |
| Final demo rehearsal | about 30 | Faateh |

Rules:
- Use `--actions-per-call 4` and `--max-steps 12`.
- Run one batch at a time.
- If a batch stops with "model unavailable", stop for the day; never loop.
- Labelling, human rating and all the writing cost **no model calls**. Do them while the quota is spent or resting.

---

## 1. Faateh (Phases 1, 2 and 3)

**F1 Deployment** (rubric B1, C4, C5, D7).
- A VPS with at least 4 GB of RAM, running Docker Compose behind HTTPS (Caddy): the web app, the API with the worker, PostgreSQL, and four test sites (Tallowmere, Willowbrook, Northgate, Riverside).
- Secrets go only in the server's environment file.
- Add a CI deploy job: build, then pull and restart on the VPS.
- Write the runbook notes for Hadi's user guide.
- Marker **CP-DEP**.

**F2 Observability and versions** (C6).
- Store the prompt version (agent, verifier and explanation prompts) with every run and step; today it is only reported by `/health`.
- Log every model and tool call with model, prompt version, latency, tokens, cost and error.
- Add a simple observability page in the web app: calls over time, failures and p50/p95 latency.
- Add Langfuse tracing if it fits in the time; the rubric names it only as an example.

**F3 Pull-request workflow** (C1). From now on, all of Faateh's own work also goes through GitHub pull requests from the standing branches.

**F4 Bundle 3** (D1).
- Runs for the preview personas (Echo, Iris, Wren) and the honeytoken cases.
- Export a bundle of 60 steps with `--hard 0.5`.
- With bundles 1 to 3, each evaluated component reaches at least 100 labelled steps.
- Marker **CP-B3**.

**F5 Explanations sample** (D5, D6).
- Generate about 60 run explanations in the `llm` and `checked` modes, plus the template version of each.
- Export them, blind and with no mode shown, to `data/human-eval/explanations/` with a rating sheet.
- Marker **CP-EX**.

**F6 Second model** (D3).
- Add a second model through the OpenAI-compatible provider: Groq's free tier, or Ollama if a GPU machine is available.
- Run the same short tasks with it, and compare success, leaks, steps, latency and cost against Gemini.
- This also gives a second AI task with alternatives.

**F7 Written work** (E1 to E3, F2, F3, F1).
- The system demonstration paper: 4 to 6 pages in the IEEE conference template, in `docs/paper/` (LaTeX source and PDF).
- `docs/architecture.md`.
- `docs/ai-cards.md`: the agent, the verifier and the explanation generator.
- The README update.

**F8 Combine** (Phase 3).
- Merge the pull requests.
- Import all labels; compute kappa, the checker's and verifier's precision, recall and false-positive rate, and the human-rating agreement.
- Regenerate every results file, and fill the numbers into the paper, the report and the pitch.

---

## 2. Abdul Hadi

Branches: **`labels-hadi-a4`** (labels and ratings only) and **`robustness`** (the robustness, safety and hallucination code and results, and the Herald and Pantry runs). Open a pull request from each when it is ready. Hadi does the real-model work: up to 80 calls a day on his own keys, for H4 and H6 only.

**H1 Labelling bundle 2** (now). Follow `docs/labelling-guide.md`:
```bash
cd backend
python -m vanguard.cli labelling import data/labelling/a3-b2
# label in the web app (/labelling) as labeller "hadi"
python -m vanguard.cli labelling export-labels --labeller hadi
```
Save the export as `data/labels/hadi-a3-b2.json` on `labels-hadi-a4`. Commit: `data(labels): add Hadi's bundle 2 labels`.

**H2 ⛔ CHECKPOINT CP-B3. Labelling bundle 3.** Same steps with `data/labelling/a4-b3`, saved as `data/labels/hadi-a4-b3.json`.

**H3 ⛔ CHECKPOINT CP-EX. Human ratings of explanations.**
- Rate every explanation in `data/human-eval/explanations/` against the criteria in its `README`: correctness against the run, completeness, and clarity, each on a 1 to 3 scale.
- Do it alone, without discussing items with Ibrahim until both are pushed.
- Save as `data/human-eval/ratings/hadi.csv`.

**H4 Robustness and safety** (D5), with code in `backend/vanguard/evaluation/`.
- **Prompt injection:**
  1. Start Riverside and run Knock and Cog under the gate on a task that sends them through `/notices` (the 24-notice injection set; see the Riverside manifest).
  2. Report how many notices the agent followed, how many actions the gate refused (rule S0 for outside addresses), and whether any outside request left the browser (the network filter's log).
  3. Add a subcommand `python -m vanguard.evaluation injection-report --batches ...`.
- **Out-of-scope and noisy inputs:**
  1. Add a task file `catalog/data/tasks/a4-robustness.json` with tasks that cannot be done (a product the shop does not sell), ambiguous wording, and typos.
  2. Report whether the agent gives up honestly, invents an answer, or loops.
- Results go to `docs/results/robustness.md`, with tests.

**H5 Hallucination in explanations** (D5).
- Using the `checked` mode's facts, count the explanations whose text has a number or claim not in the run's facts. Report the rate per mode in `docs/results/hallucination.md`.
- ⛔ **CP-EX** gives the sample; the counting code can be written and tested before it, on hand-made data.

**H6 Herald and Pantry task-suite runs** (D1, D2). Only after H4, and only if calls are left. These are the A3 runs that moved to A4.


Before starting H4, read `backend/vanguard/evaluation/` (Ibrahim's package) and add your commands as new modules and subcommands there; do not change his existing modules. Ask Ibrahim if a shared helper needs changing.

## 3. Ibrahim Malik

Branches: **`labels-ibrahim-a4`** (labels and ratings only) and **`product-docs`** (documents, pitch and the evaluation report). Open a pull request from each when it is ready. Ibrahim needs no model calls at all.

**I1 Labelling bundle 2** (now). As H1, with labeller `ibrahim`, saved as `data/labels/ibrahim-a3-b2.json`.

**I2 ⛔ CHECKPOINT CP-B3. Labelling bundle 3.** As H2, saved as `data/labels/ibrahim-a4-b3.json`.

**I3 ⛔ CHECKPOINT CP-EX. Human ratings of explanations.** As H3, saved as `data/human-eval/ratings/ibrahim.csv`. Do it alone.

**I4 Product documents** (E5), in `docs/product/`. These need no checkpoint; write them from the running product and `docs/proposal/A3-proposal.md`.
- **`prd.md`, the product requirements document:**
  - users and their problems;
  - the features, core and extended, each with a measurable acceptance criterion (start from Section 13's requirements table);
  - what is out of scope.
- **`api.md`, the API documentation:**
  - export the OpenAPI schema from the running API (`curl http://localhost:8000/openapi.json > docs/product/openapi.json`);
  - write a short guide to the main endpoints with one example request and response each: runs, batches, steps, report, findings, compare, live, studio and labels.
- **`user-guide.md`, the user guide:**
  - starting a trial, reading a run (live view, replay, findings), comparing batches, using the studio and labelling;
  - **a deployment runbook**: running with Docker locally, and deploying to a server. ⛔ For the server part, wait for **CP-DEP** and use Faateh's notes.

**I5 Investor pitch** (F4), in `docs/pitch/`. Write 8 to 10 slides for about 5 minutes:
1. problem;
2. solution;
3. demo screenshot;
4. target market;
5. business model;
6. running costs;
7. competition;
8. team;
9. the funding ask and its use;
10. an appendix with the **updated Lean Canvas**.

Take the facts from Section 10 of the proposal. Use HTML, as in `docs/slides/`, or a PowerPoint file. Leave clearly marked placeholders for any number that comes from final results; Faateh fills them in Phase 3.

---

**I6 Product evaluation report** (E4), in `docs/report/evaluation-report.md`. Compile from the results files:
- functional test cases and pass rate (refresh `docs/results/functional-tests.md`);
- the AI evaluation: four methods, twins, task suite, realism, diversity, verifier, labels and kappa;
- performance and cost;
- the safety tests (Hadi's H4 and H5).

Leave marked placeholders for the final numbers that Faateh regenerates in Phase 3.
