# Feedback on the proposal, and scope changes since Assignment 3

The instructor's feedback on the original proposal (Dr. Akhtar Jamil, 22 November 2026; the email is in `submission/emails/`) raised twenty points. The A3 proposal answered each one in its Appendix B, which was not part of the A3 submission. This document records where each point now stands in the **deployed product** and the **A4 evidence** for it. Part 2 lists every change to the scope planned in the A3 proposal, with the reason.

## Part 1. The twenty points

| # | Point (in short) | In the product | A4 evidence |
|---|---|---|---|
| 1 | Separate action, perception and knowledge violations | Limits L1 (action), L2 and L3 (perception) and L4 (knowledge), each with its own rules and detection: the gate and trusted input events for actions, bounded observations and honeytokens for perception, link and address checks and honeytokens for knowledge | `docs/leakage-spec.md`; `backend/vanguard/rules/`; checker accuracy per persona in `docs/results/labels.md` |
| 2 | Define each persona's capabilities and expected behaviour separately | Five personas, each a JSON specification of its limits, its perception and its tools; every task states the expected outcome per persona | `backend/vanguard/catalog/data/personas/`; `expected` in every task file; `docs/leakage-spec.md` |
| 3 | Explain how the perception filter keeps hidden information out | The observation is built from what the user could perceive (Chrome's accessibility tree for Echo, only the magnified window for Iris); it is never a filtered copy of the full page, and screenshots are never sent to the model | Tests that plant hidden strings and check they never reach the model (`test_playwright_executor.py`); Iris's twin runs (`docs/results/twins-and-versions.md`) |
| 4 | Enforcing restrictions is not the same as realistic behaviour | Realism is measured separately: each persona's input profile against real users' logs (A11y-CUA) | `docs/results/realism.md`: Knock 0.0% pointer actions against 0.1% for blind and low-vision users; Cog 14.7% against 60.8% for sighted users |
| 5 | Define the diversity metrics | Normalised edit distance between action sequences, entropy of action types, spread of steps and navigation paths, within and between personas | `docs/results/diversity.md`; `backend/vanguard/evaluation/diversity.py` |
| 6 | Same user with and without enforced restrictions | Twin runs: one persona with its limits described only, and with them enforced | `docs/results/twins-and-versions.md`: Iris found the book's floor in 3 of 3 runs with the whole page, 0 of 3 with her magnified view |
| 7 | Report usability problems, not only violations | Findings report: inaccessible controls, navigation failures, confusing workflows, repeated actions and failed tasks, found by code | Findings panel on every run page; `GET /runs/{id}/findings`; `test_findings.py` |
| 8 | Interactive trace viewer | Live view of the test browser, and a step-by-step replay of every run: screen, perception, proposal and reason, gate and verifier decisions, page result, checker finding | Run pages on the deployed site; README screenshot "Replay" |
| 9 | Tell interface, agent and restriction failures apart | Failure attribution for every failed run: site, restriction, agent or infrastructure, judged against the control's runs and the site manifest | `backend/vanguard/findings/`; deployed examples in `docs/results/deployed.md` (Tallowmere: restriction; Riverside: site) |
| 10 | Task-level evaluation across scenarios | A task suite by scenario: search, add to cart, checkout, form, error recovery, information | `docs/results/task-level.md`; deployed batches on four sites (`deployed.md`) |
| 11 | Compare the four enforcement approaches carefully | One condition changes at a time; the agent, model, prompt, tasks and sites stay fixed | `docs/results/four-methods.md`: Table I of the paper |
| 12 | Verifier precision, recall and false-positive rate against labels | The verifier's decisions are scored against the two labellers' agreed labels and against the hard rules | `docs/results/verifier.md`: precision 1.00, recall 0.17 on the 11 labelled steps it judged |
| 13 | Completion, actions, repeated attempts, latency and cost | Every results table reports task success, steps and actions, model calls, repeated attempts, refusals, latency and cost | `four-methods.md`, `task-level.md`, `models.md`, `deployed.md` |
| 14 | Configurable website URL and task definitions | Configuration studio: add any website by its address and define tasks with a success check, without code | `/studio` on the deployed site; `test_studio.py` |
| 15 | Create, edit and save simulated-user profiles | The studio creates, edits and saves personas from limits L1 to L4 | `/studio/personas`; custom personas join the lobby at once |
| 16 | Compare results across runs or website versions | Comparison report: two batches side by side, better or worse per metric, new and resolved failures | `/compare`; the Willowbrook version comparison in `twins-and-versions.md` |
| 17 | Simulated users are not real users with disabilities | Stated on every findings report, the landing page, the README, the paper and the pitch | Limits statement in the product; paper Section VI |
| 18 | Prioritise a working workflow with a few well-defined personas | Two personas (Knock and the control Cog) were enforced, checked and evaluated first, while the other three ran as previews; Echo, Iris and Wren became full on 5 December after live checks | AI cards; `labels.md` |
| 19 | Framework, deployment, database, costs, business model, milestones, 60 to 75% split | Specified in the A3 proposal; A4 adds the public deployment, measured costs and a pricing model | `docs/architecture.md`; `deploy/README.md`; `docs/product/pricing.md`; `deployed.md` |
| 20 | Every member understands the system | Each member owns and presents a part, and every module was reviewed by the others before merging | Commit history and pull requests from all three members; the viva |

## Part 2. Scope changes since the A3 proposal

The A3 proposal (Section "A3 / A4 split") planned the following for A4. Each row says what was done and why it changed.

| Planned for A4 | Status | Reason, and what was done instead |
|---|---|---|
| Public deployment on a VPS with HTTPS | Done | Azure, Docker Compose behind Caddy, with automatic deployment from CI |
| Model comparison, including a local model | Changed | Compared three models; the open model `gpt-oss-120b` ran through Groq instead of locally, because no team member has a GPU that can run it at useful speed. The provider is the same OpenAI-compatible interface a local model would use (`models.md`) |
| A fine-tuned local model as a fifth enforcement method | Not built | No GPU and no labelled training set large enough; the four methods already separate the questions (the gate removes every leak). Recorded as out of scope in the PRD |
| Full checks and labels for the three preview personas | Partly | Their limits are now enforced in code: on 5 December Echo, Iris and Wren became full personas (the gate for actions and knowledge, bounded perception for the screen-reader and magnifier users), after a check of every persona, site and method on the deployed system and live runs (`docs/results/personas.md`). Their labelled sets stayed small (Echo 17, Iris 5, Wren 3), so the headline metrics still come from Knock and Cog |
| At least 100 labelled steps per component | Partly | The checker has 120 human-labelled steps. The explanation generator has 60 rated items and the verifier 11 labelled steps; see "Dataset sizes" in the evaluation report |
| Explanation evaluation | Done | 60 explanations rated by two people, plus automatic hallucination checks (`human-eval.md`, `hallucination.md`) |
| Five repeats per group and longer tasks | Changed | Free-tier model quotas allowed 2 to 3 repeats per group; results carry Wilson intervals and are reported as directions. The step limit was raised to 15 |
| Task-suite runs on Harbour Herald and Pantry Notes | Not run | Planned only "if calls are left"; the calls went to the deployed batches and the robustness and injection sets |
| Own-site testing with a verification snippet | Not built | The studio already tests any added site, behind a confirmation that the user owns it or may test it; an automatic ownership check needs a hosted verification service. Listed as a funded milestone in the pitch |
| PDF and email reports | Not built | Reports are web pages and JSON from the API; export is a funded milestone in the pitch |
| More test sites from outside the team | Not done | All eight sites were built by the team, to a written kit; this is stated as a limitation in the paper and the evaluation report |
| Peer usability test | Not done | Time went to the evaluation; the team's own manual runs on the deployed site replace it |

**Added in A4 beyond the plan:** the evaluation on the deployed system (77 runs, `deployed.md`); robustness, prompt-injection and hallucination sets (`robustness.md`, `hallucination.md`); the observability page with prompt versions and per-model cost; the commercial cost model and plans (`pricing.md`).
