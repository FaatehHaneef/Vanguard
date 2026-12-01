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

## In progress
- Nothing running. Azure: Faateh has Contributor on Ibrahim's "Azure for Students" subscription (directory `mibrahimalikoutlook.onmicrosoft.com`); the VM is not created yet, to save credit.

## Next, in order
1. Create the VM (settings in `deploy/README.md`; region Central India, else UAE North or East US), deploy, then CP-DEP. Leave at least a day before submission.
2. Phase 3 when teammates' PRs and labels arrive: import labels and ratings; kappa, checker and verifier precision/recall/FPR (`python -m vanguard.evaluation verifier-report`), `cli explanations report`, robustness and hallucination results; fill every `\TBD` in `docs/paper/vanguard-demo.tex` and every **[TBD]** in `docs/ai-cards.md`.
3. Phase 4: deployed latency, cost and failure rate; demo rehearsal with two failure cases; submit.

## Waiting on teammates
- Hadi: bundle 2 and 3 labels; explanation ratings; robustness runs and a PR for branch `robustness` (it merges cleanly, but `test_catalog.py` fails: Riverside has 13 tasks against the 2 to 4 allowed; he should exempt the A4 robustness tasks).
- Ibrahim: bundle 2 and 3 labels; ratings; PRD, API docs, user guide, pitch, evaluation report (PRs); the Azure VM.
