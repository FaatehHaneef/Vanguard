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

## Checkpoint, 5 December 2026 (night): resume here
**Everything is merged (PRs #27 to #34) and deployed.** The server reports prompt `agent-v0.4`. PRs #28 to #34 carried `[skip ci]` and were deployed by hand, to save GitHub Actions minutes.

### Done
- **Paper:** 5 pages, compiled with Tectonic; `docs/paper/vanguard-demo.pdf` is committed (#27). Feedback response, error analysis, dataset sizes, pitch PDF and AI declaration in the same PR.
- **Favicon:** amber shield with a cursor cut out (#28). The option sheets were deleted.
- **All five personas full** (#29): Gate enforces each one. Echo perceives only the screen-reader view and her clicks are refused; Iris sees only the magnified window; Wren's guessed addresses and unseen codes are refused.
- **Fixes from real Gemini runs** (#30 to #33): refusals say how the persona can act; findings compare control runs of the same model provider only; 25 steps for screen-reader and magnifier users; the full view says it is the whole page; the history marks actions that changed nothing; a call stops before repeating one. All 13 problems and fixes are in `docs/results/personas.md` (#34).
- **Checks:** scripted model, every persona × task on all 8 sites × method, 0 errors; then the 800 test runs were deleted (database backed up). 416 automated tests pass.

### Demo notes
- Best live refusal: **Echo + Gate on Willowbrook's call-back form** (2 clicks refused, then screen-reader commands, success in 16 steps).
- Gemini 3.5 Flash-Lite may not try the mouse (nothing to refuse) and scrolls endlessly on Tallowmere `cheapest`. If a run looks wrong, switch the model to Groq (answered `cheapest` in 1 step).
- Gemini quota resets at about 13:00 Pakistan time.

### Next
1. Retry Iris + Gate on Northgate Sunday hours (two HTTP 429s at the same step; unconfirmed).
2. Team: manual runs of all five characters on the live site; plan and rehearse the demo with two failure cases.
3. Submission: instructor access to the repository, self-evaluation form, upload what the brief asks.
4. Optional: a run on an external site we did not build (W3C's BAD demo site), if model calls allow.
5. Stop the Azure VM after the evaluation period (about US$2 a day).

## Checkpoint, 4 December 2026 (night)
**All deployed runs are done and every number is filled.** PR #26 (`docs`) holds the work; after it merges, `main` has everything and the server redeploys itself.

**GitHub Actions minutes are almost used up.** CI skips docs-only changes (`.github/workflows/ci.yml`, `paths-ignore`). Push rarely; never push just to test.

### Done
- **CP-DEP:** live at https://74.241.248.161.sslip.io (section above); user guide server section, deploy notes, product README.
- **Deployed batches complete** (`docs/results/deployed.md`): 6 batches, 77 runs, 48 finished (Gemini Flash-Lite 32, gpt-oss-120b 16). Prompt-only Knock used the mouse in 5 of 8 Gemini runs; gated Knock in 0 of 12. Latency per model call: Gemini p50 2.7 s, p95 9.3 s; Groq 10.6 s, 22.0 s. Cost per run at list price: $0.0062 (Gemini), $0.0098 (Groq). 0 runs failed because of Vanguard; 29 of 77 lost to free-tier rate limits.
- **Filled:** paper (deployed paragraph), pitch slide 6, PRD quality targets, evaluation report summary and performance table, README results and observability screenshot. `git grep "\[FINAL\|TBD{"` finds only task files.
- **Functional tests:** 376 of 376 (cost fixes merged: per-model prices, `VANGUARD_MODEL_PRICES`; the server's `.env` sets the Groq price).
- **Pricing:** `docs/product/pricing.md`, `backend/scripts/cost_model.py`; plans and the US$25,000 ask are in the pitch.
- **Scripts:** `backend/scripts/deployed_stats.py` (now measures latency over every model call of the deployed batches), `resume_deployed_batches.py`, `check_keys.py`.

### Waiting on teammates
- Nothing.
