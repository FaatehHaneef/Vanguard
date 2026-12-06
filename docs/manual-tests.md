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

## Results

| # | Pass / fail | Run address(es) | Notes |
|---|---|---|---|
| A1 | | | |
| A2 | | | |
| A3 | | | |
| A4 | | | |
| A5 | | | |
| A6 | | | |
| A7 | | | |
| A8 | | | |
| A9 | | | |
| A10 | | | |
| A11 | | | |
| A12 | | | |
| A13 | | | |
| A14 | | | |
| B1 | | | |
| B2 | | | |
| B3 | | | |
| B4 | | | |
| B5 | | | |
| B6 | | | |
| B7 | | | |
| C1 | | | |
| C2 | | | |
| C3 | | | |
| C4 | | | |
| C5 | | | |
| C6 | | | |

Tested by: ____________ on ____________ (date)
