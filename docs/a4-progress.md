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

## Checkpoint, 3 December 2026 (night): resume here
**Branch `docs` (PR #26, open) holds all unmerged work, and 8 local commits on it are not pushed yet.** Local `main` matches GitHub. Start with `git switch docs` and check that `git status` is clean.

**GitHub Actions minutes are almost used up (about 2,800 of 3,000).** Push once, open no extra PRs, and never push just to test. CI now skips docs-only changes (`.github/workflows/ci.yml`, `paths-ignore`), so the next push runs CI one last time for that file only.

### Done today
- CP-DEP: live at https://74.241.248.161.sslip.io (section above). The user guide's server section, deploy notes, product README and functional tests (374/374) are in PR #26.
- Server prices set: `/observability` shows cost (Flash-Lite $0.30/$2.50, gpt-oss-120b $0.33/$0.71 per million tokens).
- `docs/product/pricing.md` + `backend/scripts/cost_model.py`: predicted cost per run for Gemini paid, Gemini + Groq and Claude, and the agreed plans (Free, Starter $39, Team $149, Pro $399, licence from $1,200 a year, run credits, funding ask US$25,000). Decisions are in its Section 8.
- Pitch filled except slide 6 (running costs); AI cards' TBD note removed.
- Scripts in `backend/scripts/`: `deployed_stats.py` (cost, failures and latency from the public API), `resume_deployed_batches.py` (finishes the deployed batches), `check_keys.py` (which keys have quota; prints names only).

### Deployed batches (2 personas x 2 options x 2 repeats = 8 runs each)
| Batch | Model | Missing |
|---|---|---|
| deployed-willowbrook, deployed-northgate | Gemini Flash-Lite | 0 |
| deployed-groq-tallowmere | Groq | 0 |
| deployed-riverside | Gemini Flash-Lite | 4 |
| deployed-tallowmere | Gemini Flash-Lite | 8 |
| deployed-groq-riverside | Groq | 4 |

All missing runs failed only on free-tier 429s: Groq's daily token cap (about 200K a day; a Groq run uses about 21K) and the server's Gemini keys. There were 0 other failures.

Numbers so far (`python backend/scripts/deployed_stats.py`): Gemini 17 finished runs, $0.0030 per run, p50 3.0 s, p95 8.2 s, 0 invalid outputs. Groq 12 finished runs, $0.0085 per run, p50 9.6 s, p95 22.0 s, 11 invalid outputs in 150 calls.

### Next, in order (4 December)
1. `python backend/scripts/check_keys.py` (from the repo root) to see which local keys have quota. The server has its own `.env`, so a key that works locally may still be spent on the server.
2. `python backend/scripts/resume_deployed_batches.py` finishes the riverside and tallowmere batches. Run it in the background; it takes about 1 to 2 hours.
3. `python backend/scripts/deployed_stats.py` gives the final numbers. Write `docs/results/deployed.md` with them, then fill the last placeholders from it:
   - pitch slide 6 (`docs/pitch/index.html`, the "Deployed figures" line, plus the comment at the top);
   - paper `docs/paper/vanguard-demo.tex`, lines 195 to 196 (p50, p95, cost per run, failure rate);
   - evaluation report `docs/report/evaluation-report.md`, lines 10, 21 and 168;
   - PRD `docs/product/prd.md`, lines 10 and 78 to 80 (cost, latency, availability).
   Report two failure rates: Vanguard's own failures (0 so far) and runs lost to model rate limits, on separate lines as in every Vanguard report.
4. Check: `grep -rn "\[FINAL\|TBD" docs README.md` should find only the task files.
5. Update this file, then **one push** of `docs` and merge PR #26.
6. Final manual runs and human checks by the team on the deployed site.

### Waiting on teammates
- Nothing. Hadi's `AI_USE.md` row was updated (PR #24). The user guide's server section was written by us (PR #26).
