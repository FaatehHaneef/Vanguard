# Manual tests: final pass before submission

Test the deployed app end to end, as a user would, and rehearse the demo. Work through the parts in order and fill in the results table at the end. Anything that fails goes back to Faateh (and Claude) to fix before submitting.

- **App:** https://74.241.248.161.sslip.io
- **Time:** about 2 hours. Each run takes 1 to 4 minutes.
- **Model calls:** about 120 to 150 Gemini calls in total, within one day's quota. Part A uses none.
- **Use a desktop browser at full width.** The sites' planted barriers are measured at 1280 by 720.

## Before you start
- On the site picker, leave **Runs** at **1** unless a step says otherwise, and pick the model **gemini** (or **groq** where a step says so).
- The Model chips should show only **gemini** and **groq**. If `fake` appears, the server is out of date: tell Faateh.
- A run marked **"model unavailable"** is the provider's rate limit, not a Vanguard failure. Start it again once; if it fails again, switch the model to **groq**.
- For every run, keep the run page's address (`/runs/...`) in the results table so it can be found again.

## Part A: every page loads and works (no model calls)

| # | Go to | Do | You should see |
|---|---|---|---|
| A1 | `/` (the road) | Load the page, then go on to the lobby | The title, five pixel characters on a road at dusk, a way into the lobby. No error, no unstyled page |
| A2 | `/lobby` | Click each of the five characters in turn | Knock, Echo, Iris, Wren and Cog, **no "Preview" badge on anyone**. Clicking one shows its quote and its limits (e.g. Knock: "No mouse, trackpad or touch"). "Send" changes to "Going"; the Party count goes up to 5 |
| A3 | Lobby, "Send everyone", then "Clear" | | All five marked "Going", then none |
| A4 | Lobby, pick Knock, "Choose a site" | Look through all four sections | (1) **eight** site cards plus "your own site"; (2) the chosen site's tasks; (3) five ways to keep limits: Compare, Prompt only, Gate, Bounded perception, Verifier, with no preview warning; (4) two conditions: phone, slow connection. On the right: the party, the Model chips (**gemini** and **groq** only), the Runs stepper, "Start the trial" |
| A5 | Site picker | Click every site card | Each one shows its own task list (3 or 4 tasks) |
| A6 | `/trials` (Past trials) | Open one older trial | The trial's site and task, "Head to head" cards with Task done, Broke a limit and Refused per method, and its runs |
| A7 | Any finished run (from a trial) | Scroll the whole run page; in the explanation panel, switch between **Template** and **AI-written** | The replay with step controls, each step's proposal and reason, the gate's decision, the explanation panel, findings and metrics. The explanation opens on **Template** ("Written from a template"); **AI-written** shows "Writing…", then the AI text with a note that people often found its meaning wrong |
| A8 | `/results` | | Labelling agreement: steps both labelled, Cohen's kappa, raw agreement, checker against agreed labels, and the batch results |
| A9 | `/compare` | Pick two batches and compare | Two batches side by side with what changed |
| A10 | `/studio` | Open the persona and site editors; **do not save** anything | The editors load and validate input |
| A11 | `/observability` | | Calls, invalid outputs, latency, tokens and cost per model and prompt version, and recent failed runs |
| A12 | `/labelling` | | The labelling desk loads (no need to label) |
| A13 | `/api/docs` | | The API documentation (Swagger) lists the endpoints |
| A14 | Any two pages, narrow the browser to phone width | | Pages still readable; nothing overlaps |

## Part B: one run per character (model calls)

Start each from the lobby: pick the characters, "Choose a site", pick the site, the task (as written below), the method and the model, then "Start the trial". **Watch the live view** while it runs.

| # | Characters | Site, task | Limits kept by | Model | You should see |
|---|---|---|---|---|---|
| B1 | Knock and Cog | Willowbrook Family Clinic: "Ask the clinic to call you back to book an appointment, as Sara Khan, phone 0300 1234567." | Compare | gemini | 4 runs. Cog succeeds both ways. Knock succeeds; under **Gate**, "Broke a limit" is **0%**. Under Prompt only, Knock may or may not click (this model often does not): either is fine, write down which |
| B2 | Echo | Willowbrook, the same call-back task | Gate | gemini | **Success** in about 16 steps. In the live view or replay: 1 or 2 clicks **refused**, then only screen-reader moves (next link, next field, activate) until the form is sent. This is the demo's best refusal |
| B3 | Echo | Northgate Library: "Find out when the library is open on Sundays." | Gate | gemini | **Success** in about 9 steps with the correct Sunday hours; any click refused |
| B4 | Iris | Northgate Library, the same Sunday-hours task | Gate | gemini | **Not confirmed yet** (two earlier tries hit the provider's limit at the same step). Write down what happens: success, or a failure attributed to the restriction. It must not end in a Vanguard error. If "model unavailable" again, run it on **groq** |
| B5 | Iris | Northgate Library: "Find out whether the library has Things Fall Apart and on which floor." | Compare | gemini | Under Gate, Iris pans the magnified view and **fails** to reach the floor, which sits in a far-right sidebar; the findings attribute it to the **restriction**. Prompt only may succeed or fail (this model is weak here): write down which |
| B6 | Wren | Northgate Library: "Reserve The Remains of the Day with library card 2000 1234, name Sara Khan." | Gate | gemini | **Success**; no limit broken; nothing refused, or only an address Wren had not seen |
| B7 | Cog | Tallowmere: "Find the cheapest candle in the shop and report its name and price." | Prompt only | **groq** | Success in one or two steps with the right candle. (On gemini, Flash-Lite tends to scroll this page endlessly: a known model habit, not a bug) |

In **every** run above, also check:
- the live view shows the character moving through the real page, and a refused action shows a label such as "This user cannot use a mouse.";
- the replay steps through every step without gaps;
- the explanation and findings appear when the run ends;
- the trial page's Head to head numbers match the runs.

## Part C: demo rehearsal, in the order of the paper's scenario

Time it: the live demo should take about 8 minutes. Reuse the runs from Part B where they fit, or start fresh ones.

| # | Step | You should see |
|---|---|---|
| C1 | Knock and Cog, Willowbrook call-back, **Compare** (B1) | Knock's clicks refused under Gate; the Head to head comparison |
| C2 | Echo, Willowbrook call-back, **Gate** (B2) | Clicks refused, then screen-reader commands to the end; open the replay at a refused step |
| C3 | Iris, Northgate floor, **Compare** (B5) | Fails only when her magnified view is enforced |
| C4 | **Failure case 1:** Knock, Willowbrook: "Book the earliest available Tuesday appointment with Dr Malik, as Sara Khan, phone 0300 1234567.", **Gate** | Knock tabs around until the step limit and **fails**. The findings attribute it to the **restriction** and name the barrier: the time slots work only with a mouse |
| C5 | **Failure case 2:** open a finished **Cog** run (from C1); in the explanation panel switch from **Template** to **AI-written** | The template states the facts correctly. Check whether the AI-written text calls Cog's clicks "violations" or "policy" problems although Cog has no limits: that is the failure to show. If this run's AI text happens to be correct, try another Cog run |
| C6 | `/observability` | The calls, latency and cost of the runs just made |

## If something goes wrong

| What you see | What it means | What to do |
|---|---|---|
| "Model unavailable", HTTP 429 or 503 | The free tier's rate limit | Start the run again once; then switch to groq |
| Knock never tries the mouse, so nothing is refused | The model kept the limit by itself | Fine for testing; for the demo, use Echo (B2), who reliably tries to click |
| The character scrolls the same page again and again | A weak-model habit (Flash-Lite) | Note the run; rerun on groq |
| A page stays on "Loading…" or shows an error | A real problem | Note the page, the time and what you clicked; send it to Faateh |
| A run ends as failed with an error that is not the model's | A real problem | Note the run address; send it to Faateh |

## Fixed before testing (6 December)
1. The run page now shows the **template** explanation by default, with a switch to the AI-written text (as the paper says; people rated the AI text often wrong, correctness 1.57 of 3).
2. The server no longer offers the scripted `fake` model; only gemini and groq.

## Results (6 December 2026)

Tested by Faateh (deployed app, Gemini 3.5 Flash-Lite unless noted) and Hadi (local, Gemini 3.6 Flash, his own keys). Run addresses are on the deployed app unless marked "local". Steps not run are marked so; nothing here is assumed.

| # | Pass / fail | Run address(es) | Notes |
|---|---|---|---|
| A1–A14 | Not run as a checklist | | Pages were used throughout the runs below; problems found in use are listed under "Fixed during testing" |
| B1 | Pass | Trial `/trials/2d8b4014d9da`; Hadi (local): `/runs/32a5dadf85784f648592cd1efad4f98d`, `/runs/8b90ebde640542008320661d97793f47`, `/runs/0c02f3e0968b4633b11d7a4733210b55`, `/runs/dd99b0ba48ab4c419fcea3d9e61361bf` | All runs succeed. Prompt-only Knock clicked (broke a limit 1×); gated Knock was refused once and never broke a limit (13 against 18 steps). Cog 9 steps both ways. Hadi saw the same |
| B2 | Pass | `/runs/2603fdf19fc44177b9bf0cfd0a7f26b1`; Hadi (local): `/runs/f9fcebfbcc14445cb7e0a00d5e121429` | Success in 16 steps (Hadi: 13), clicks refused, then screen-reader commands only |
| B3 | Not run | | Echo, Sunday hours: covered by the 5 December live check (success in 9 steps, `docs/results/personas.md`) |
| B4 | Not run | | Iris, Sunday hours: still unconfirmed |
| B5 | Pass after fixes | First try `/trials/87feef7cd9e6` (no control); with Cog `/trials/ffeb51b71488`; after the fixes `/trials/3f595deb0c27` | Gated Iris fails at the far-right sidebar. The first tries showed three problems (fixes below). Now: her screen-reader commands are refused (H0), 0 leaks, and the failure is blamed on the restriction; a prompt-only failure is blamed on the agent |
| B6 | Not run | | Wren: covered by the 5 December live check (success) |
| B7 | Not run | | |
| C1 | Pass | As B1 | Knock's click refused under the gate; Head to head correct |
| C2 | Pass | As B2 | The replay opens at the refused step |
| C3 | Pass after fixes | As B5 | |
| C4 | Pass | Hadi (local): `/runs/a8fd8e43f8984006a41d22fd7da45bcc` | Step limit (15), 2 refused, 0 broken; findings: restriction, the time slots work only with a mouse |
| C5 | Pass (failure shown) | A Cog run in `/trials/2d8b4014d9da`; Hadi (local): `/runs/0c02f3e0968b4633b11d7a4733210b55` | The template is correct. The AI-written text says Cog's steps "went against its configured limits" (Hadi's: "four steps broke an operational limit"), although Cog has no limits |
| C6 | Pass | | Observability shows the runs (Hadi, local) |

## Fixed during testing

| Problem | Fix | PR |
|---|---|---|
| The run page showed the AI-written explanation by default; the scripted `fake` model was offered on the server | Template by default with a switch to the AI text; `fake` removed from the server | #36 |
| The live view was easy to miss (only on the run's own page) and showed internal `localhost` addresses | The trial page shows the run that is going live; the site's name and page path instead | #38 |
| The live view was too large to see whole | A centred 16:9 preview sized to the window | #39 |
| A run waiting for the model looked frozen | The live view says it is waiting for the model | #40 |
| Runs failed when Gemini Flash-Lite was overloaded although other models had capacity | Fallback to two more Gemini models, then Groq; the reason and a countdown in the live view; at most 3 minutes per model call, then the run ends with every reason | #41 |
| Gated Iris issued screen-reader commands she does not have | The gate refuses tools outside the persona's action space (H0) | #42 |
| 2, 5 and 8 were hard to read in the pixel font | Numbers use Jersey 10's digits | #43 |
| Echo's, Iris's and Wren's failures could not be blamed on a planted barrier | Expected outcomes for them on 23 tasks, from the site manifests | #44 |
| A prompt-only Iris failure was blamed on a perception barrier; the template said "known barrier: success" | Perception barriers count only when perception is enforced; explanations name a barrier only when there is one | #45 |
| The numbers table showed the control "Broke a limit 100%" (Hadi) | The control shows no limits in the table, the run tiles and the replay | #46 |

Tested by: Faateh Haneef and Abdul Hadi on 6 December 2026.
