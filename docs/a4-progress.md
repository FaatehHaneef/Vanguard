# A4 progress: where to resume

Updated after every step. A new session starts here, then reads `docs/tasks-A4.md`.

## Settings in use (local `.env`, never committed)
- Gemini model for A4 runs: `gemini-3.5-flash-lite` (A3 results stay on `gemini-3.6-flash`, which was overloaded). Keys `GEMINI_KEY_17` to `GEMINI_KEY_36`, rebuilt into `VANGUARD_GEMINI_API_KEYS` by script.
- Second model: Groq `openai/gpt-oss-120b`, keys `GROQ_API_KEY` and `GROQ_API_KEY2` (two accounts, rotated).
- `VANGUARD_HEADLESS=false` for demos; tests force headless.
- Deployment SSH key: `~/.ssh/vanguard_azure` (public key sent to Ibrahim for the Azure VM).

## Done (on main)
- PR 1: A4 task file. PR 2: prompt versions and observability. PR 3: Groq provider. PR 4: bundle preview option, human-eval tools, paper draft, architecture doc, AI cards, README. PR 5: bundle 3 and **CP-B3**. PR 6: key rotation. PR 7: these notes. PR 8: deployment files (deploy/, runbook, deploy workflow). PR 9: Gemini request timeout.

## In progress
- Explanations sample (`python -m vanguard.cli explanations export ...`, 20 runs x 3 modes, Gemini). When `data/human-eval/explanations/` exists: commit it and add `docs/checkpoints/CP-EX.md`, by PR.
- Model comparison batches: `models-gemini-lite-callback` (Gemini 3.5-flash-lite) and `models-groq-callback` (Groq), Knock and Cog, prompt-only and gate, 3 repeats, Willowbrook `wb-callback`. Batches resume where they stopped: rerun the same `cli batch` command. Needs Willowbrook served on 3101 (`cd sites/willowbrook-clinic/public && python -m http.server 3101`).

## Next, in order
1. CP-EX (above).
2. `docs/results/models.md`: Gemini 3.5-flash-lite vs Groq on the comparison batches (`cli report --batch <id>`); add to the paper's model comparison paragraph.
3. Deployment prep: done (deploy/README.md is the runbook; Ibrahim's user guide links to it).
4. When Ibrahim sends the VM IP: deploy (`ssh -i ~/.ssh/vanguard_azure vanguard@<ip>`), then CP-DEP.
5. Phase 3 when teammates' PRs and labels arrive: import labels and ratings; kappa, checker and verifier precision/recall/FPR (`python -m vanguard.evaluation verifier-report`), `cli explanations report`, robustness and hallucination results; fill every `\TBD` in `docs/paper/vanguard-demo.tex` and every **[TBD]** in `docs/ai-cards.md`.
6. Phase 4: deployed latency, cost and failure rate; demo rehearsal with two failure cases; submit.

## Waiting on teammates
- Hadi: bundle 2 and 3 labels; explanation ratings (after CP-EX); robustness runs and a PR for branch `robustness`.
- Ibrahim: bundle 2 and 3 labels; ratings; PRD, API docs, user guide, pitch, evaluation report (PRs); the Azure VM.
