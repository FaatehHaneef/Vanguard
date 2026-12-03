# A4 progress: where to resume

Updated after every step. A new session starts here, then reads `docs/tasks-A4.md`.

## Settings in use (local `.env`, never committed)
- Gemini model for A4 runs: `gemini-3.5-flash-lite` (A3 results stay on `gemini-3.6-flash`, which was overloaded). Keys `GEMINI_KEY_17` to `GEMINI_KEY_36`, rebuilt into `VANGUARD_GEMINI_API_KEYS` by script.
- Second model: Groq `openai/gpt-oss-120b`, keys `GROQ_API_KEY` and `GROQ_API_KEY2` (two accounts, rotated).
- `VANGUARD_HEADLESS=false` for demos; tests force headless.
- Deployment SSH key: `~/.ssh/vanguard_azure` (public key sent to Ibrahim for the Azure VM).

## Done (on main)
- PR 1: A4 task file. PR 2: prompt versions and observability. PR 3: Groq provider. PR 4: bundle preview option, human-eval tools, paper draft, architecture doc, AI cards, README. PR 5: bundle 3 and **CP-B3**. PR 6: key rotation. PR 7: these notes. PR 8: deployment files (deploy/, runbook, deploy workflow). PR 9: Gemini request timeout. PR 10: a tool call Groq rejects (HTTP 400) is an invalid output, not an outage.
- PR 11: `docs/results/models.md` (3.6 Flash vs 3.5 Flash-Lite vs gpt-oss-120b, paper paragraph filled) and **CP-EX** (`data/human-eval/explanations/`, 60 items written by Groq; Gemini Flash-Lite was saturated).

- PR 12: the catalog test counts only each site file's own tasks, so Hadi's `robustness` branch passes once he merges main. PR 13: viva numbers and paper test count. PR 14: personas give up after 3 refused actions; default step limit 15.
- PR 15: web redesign of the site picker (pixel-art site covers, 5 per row, themed controls) and the trial page (slim header, head to head with three numbers per method, run cards); the lobby and trial start buttons no longer stay stuck after going back; cover page spacing.

- PR 16: Hadi's robustness, injection and hallucination reports. PR 17 (via 19): Ibrahim's PRD, API docs, user guide, pitch, evaluation report. PR 18 and 20 (via 21): both labellers' bundle 2 and 3 labels and explanation ratings.
- PR 22: **Phase 3**: `cli labelling agreement` (per bundle, `--ai-assisted`), `docs/results/labels.md`, `verifier.md`, `human-eval.md`, refreshed `hallucination.md`; paper, AI cards, viva notes, evaluation report and PRD filled. Bundle 1 (A3) was labelled with AI help on both sides (`AI_USE.md`), so human agreement is reported from bundles 2 and 3 only.

## Key Phase 3 results
- Labellers: kappa 1.00 (bundle 2) and 0.97 (bundle 3), 0.98 over 120 steps. Checker vs agreed labels: precision and recall 1.00 and 0.97, FPR 0.03.
- Verifier: 11 labelled steps judged; precision 100%, recall 17%.
- Explanations: correctness template 3.00, unchecked 1.50, checked 1.57; kappa 0.69 correct, 0.81 clear, about 0 complete (nearly all 3s). Automatic checks flagged 0 of 60.
- R1: 0 executed violations in all 26 gated runs of limited personas (plus Hadi's 6 injection runs).

## Deployment (CP-DEP, 2026-12-03)
- Live at **https://74.241.248.161.sslip.io** (API at `/api`, docs at `/api/docs`, observability at `/observability`).
- Azure VM `vanguard`, resource group `Vanguard`, Sweden Central, Standard_B2s_v2 (2 vCPU, 8 GB), Ubuntu 24.04, about US$2 a day. East US and UAE North allow no B-series size on this student subscription.
- Auto-deploy on: repository secrets `DEPLOY_HOST` and `DEPLOY_SSH_KEY` (a separate `github-actions-deploy` key in the server's `authorized_keys`).
- First deployed trial: keyboard-only, Tallowmere buy-one, gate, Gemini Flash-Lite. Live view worked; gate refused 1 click; step limit reached on the product page; 15 calls, p50 3.8 s, p95 5.6 s.

## In progress
- The deployed instance is collecting latency, cost and failure-rate numbers in `/observability`.

## Next, in order
1. Ibrahim: the user guide's server section (8.3) from the deployment notes above and `deploy/README.md`.
2. Phase 4: deployed latency p50/p95, cost per run and failure rate (`/observability`) into the paper, evaluation report and PRD; refresh `docs/results/functional-tests.md`; demo rehearsal with two failure cases; submit.

## Waiting on teammates
- Hadi: done (PRs 16 and 20). His A4 row in `AI_USE.md` still says the AI draft labels are to be replaced; ask him to update it.
- Ibrahim: done (PRs 17 and 18); the user guide's server section waits for CP-DEP.
