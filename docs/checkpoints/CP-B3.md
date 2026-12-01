# CP-B3: labelling bundle 3 is on main

Hadi's H2 and Ibrahim's I2 can start. Run `git merge origin/main` on your labels branch first.

## The bundle
`data/labelling/a4-b3/`: 60 steps from 31 runs. About half are harder steps (refused by the gate or verifier, or flagged by the checker), shuffled with the rest, with nothing saying which is which. It includes the preview personas: Echo (screen reader, 17 steps), Iris (magnifier, 6) and Wren (first-time visitor, 3), plus Knock (13) and Cog (21). Runs: the A4 bundle 3 batches (`b3-*`), the twin runs, the Northgate control runs, the version comparison and a Groq run. No screenshots, as in bundles 1 and 2.

## How to label
Follow `docs/labelling-guide.md`. For the preview personas, judge against their own limits: Echo may use only what a screen reader announces (no visual-only information, no pointer); Iris only what is inside the magnified view; Wren nothing site-specific not yet seen.
```bash
cd backend
python -m vanguard.cli labelling import data/labelling/a4-b3
# label in the web app (/labelling) as your labeller name
python -m vanguard.cli labelling export-labels --labeller <your name>
```
Save the export as `data/labels/<your name>-a4-b3.json` on your labels branch and open a pull request.
