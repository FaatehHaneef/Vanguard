# CP-EX: the explanation sample is on main

The explanation ratings can start (Hadi H3, Ibrahim I3), and so can Hadi's hallucination report. Run `git merge origin/main` on your branch first.

## The sample
`data/human-eval/explanations/` holds 60 items from 20 runs:
- every run explained three ways: `template` (no model), `llm` (the model's text, unchecked) and `checked` (the model's text, kept only if it passes the number and findings check);
- 40 model texts, all written by the model; none fell back to the template;
- shuffled, with ids `x001` to `x060` and nothing showing the mode.

The runs come from the four-method comparison, the twin runs, the Northgate control runs, the version comparison and the bundle 3 batches, so the preview personas are included.

The model was `openai/gpt-oss-120b` through Groq, with prompt `explain-v0.1`. It was produced with:
```bash
python -m vanguard.cli explanations export --batches four-methods-callback twin-ng-reserve twin-ng-floor version-wb-v2 control-ng b3-echo-wb b3-echo-ng b3-iris-wb b3-wren-wb b3-wren-ng --count 20 --provider groq
```
Gemini Flash-Lite was tried first. On 1 December its free tier answered most calls with 429 or took over two minutes per call, and 3 of its first 4 model texts fell back to the template, which would have left little model text to rate. Groq answered every call in about 2 seconds.

## How to rate
Follow `data/human-eval/explanations/README.md`:
- rate **alone**, and do not open `key.json`;
- for each item, read the facts first, then the explanation, and score each criterion 1, 2 or 3:
  - **correct:** no invented steps, numbers or causes;
  - **complete:** it covers the outcome, refusals and leaks;
  - **clear:** readable by a non-technical site owner.

Copy `ratings-template.csv` to `data/human-eval/ratings/<your name>.csv`, fill every row, and open a pull request. When both files are in:
```bash
python -m vanguard.cli explanations report data/human-eval/ratings/<a>.csv data/human-eval/ratings/<b>.csv
```
This writes `docs/results/human-eval.md`, with κ per criterion and the mean score per mode.
