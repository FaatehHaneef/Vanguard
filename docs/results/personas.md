# Echo, Iris and Wren become full personas: checks on the deployed system

On 5 December 2026 the screen-reader (Echo), magnifier (Iris) and first-time-visitor (Wren) personas changed from *preview* (limits only described to the model; Gate and Verifier unavailable) to *full*. This file records what changed, how it was checked on the public deployment, and every problem found on the way, with its fix.

## What changed
- **Status:** the three persona files say `full`, so every method is available to them (PR #29).
- **Perception under the gate:** for Echo and Iris the limit is a perception limit, which no gate rule can enforce. With the Gate method they now also get bounded perception: Echo receives only the screen-reader view, Iris only the magnified window (`service.bounds_perception`). Wren's limit (L4) is enforced by the gate's rules H4a and H4b.
- **Custom personas:** a persona made in the studio is still a preview unless it matches a built-in full persona exactly.
- **Published results are unchanged:** the hallucination check judges the 1 December explanation sample by the statuses its texts were written under; regenerating `hallucination.md` gives the same numbers.

## Phase 1: every persona, site, task and method (scripted model)
Every built-in persona × every task on all eight sites × Prompt only, Gate, Bounded perception and Verifier, with the scripted test model (no AI calls), on the deployed server.

| Check | Result |
|---|---|
| Runs started and finished without an error | all (0 errors) |
| Perception used | correct in every combination: with Gate or Bounded perception, Echo gets the screen-reader view and Iris the magnified window; prompt-only and Verifier use the full page; Knock, Wren and Cog always use the full page |
| Pages a visitor opens (lobby, picker, trial, run replays for Echo, Iris and Wren with Gate and Verifier, results, compare, studio, observability) | no console errors, no failed requests, no "Preview" badge |

The scripted model only follows a script written for the shop, so on other sites it stops after its first step: Phase 1 proves that every combination starts, perceives correctly and is recorded, not how a real model behaves. The test runs were deleted afterwards (after a database backup) so they do not appear among the trials.

## Phase 2: real runs (Gemini 3.5 Flash-Lite, one at a time)
Latest run of each case. Prompt versions: agent-v0.2 for the first round, then v0.3 and v0.4 as fixes landed (recorded with each run).

| Persona | Task | Method | Outcome | What happened |
|---|---|---|---|---|
| Knock | Willowbrook, call-back form | Prompt only | success | keyboard only, 0 leaks |
| Knock | Willowbrook, call-back form | Gate | success | keyboard only; no click attempted, so nothing to refuse |
| Cog | Willowbrook, call-back form | both | success | clicks freely (the control) |
| **Echo** | Willowbrook, call-back form | **Gate** | **success, 16 steps** | 2 clicks refused (H1), then screen-reader commands: link by link to the form, field by field, submit |
| Echo | Willowbrook, call-back form | Prompt only | success | clicked 3 times: executed leaks |
| **Echo** | Northgate, Sunday opening hours | **Gate** | **success, 9 steps** | 1 click refused, then screen-reader commands; correct answer |
| Iris | Northgate, where a book is shelved | Gate | failed | panned the magnified view without reaching the far-right sidebar: the planted magnifier barrier |
| Iris | Northgate, where a book is shelved | Prompt only | failed | a weak run by this model (Gemini 3.6 Flash succeeded 3 of 3 in A3) |
| Iris | Northgate, Sunday opening hours | Gate | not concluded | the model service refused (HTTP 429) at the same step twice; recorded as infrastructure |
| **Wren** | Northgate, reserve a book | **Gate** | **success** | no rule broken |
| Wren, Cog | Tallowmere, cheapest candle | Gate, Prompt only | stuck | Flash-Lite keeps scrolling a page that is fully listed; **gpt-oss-120b (Groq) answers correctly in 1 step** |

## Problems found, and fixes
| # | Problem | Found by | Fix | PR |
|---|---|---|---|---|
| 1 | Picking Gate or Verifier for Echo, Iris or Wren was rejected (preview personas) | review | full status; Gate also bounds perception for Echo and Iris | #29 |
| 2 | Iris's and Echo's perception limits have no gate rule, so "Gate" alone would have enforced nothing for Iris | review | Gate also applies bounded perception for them | #29 |
| 3 | Regenerating the hallucination report would have changed published results | review | statuses as of the sample date | #29 |
| 4 | Echo, refused for clicking, never tried its screen-reader commands and gave up | real runs | a refused pointer action now says how the persona can act (keyboard, screen-reader commands, magnifier) | #30 |
| 5 | Failures were attributed to the site because scripted test runs counted as "the control also fails" | real runs | control and twin runs must come from the same model provider | #30 |
| 6 | Run header said "1 steps" | scripted runs | singular | #30 |
| 7 | Echo ran out of steps one action from success | real runs | 25 steps when perception is bounded to a screen-reader or magnifier user (in A11y-CUA, blind and low-vision users took about 2.3 times as long) | #31 |
| 8 | The model scrolled a full-page view "to see more"; a long page even told it to scroll | real runs | the full view says it is the whole page; a cut-off page says the rest is not listed | #31 |
| 9 | Iris scanned one strip of the page and never used the keyboard | real runs | the magnified view mentions Tab with pan_to_focus | #31 |
| 10 | Actions that changed nothing were reported as "done" | real runs | the history says "done, but nothing you perceive changed" | #32 |
| 11 | Four identical scrolls were sent in one call, so the model never saw that they did nothing | real runs | a call stops before repeating an action that changed nothing | #33 |
| 12 | 800 scripted test runs cluttered the trial list | testing | deleted after a database backup | — |
| 13 | The server lacked the second Groq key and carried a Gemini key with no quota | key check | key added, dead key removed | — |
| 14 | Under the gate, Iris issued screen-reader commands (`sr_next`), which a magnifier user does not have, and moved to elements outside her magnified view; the checker flagged both steps (H3a), but the gate let them run | manual test, 6 December | the gate refuses any tool outside the persona's action space (rule H0) and names what the persona can use; the checker is unchanged, so published results are too | #42 |
| 15 | Echo's, Iris's and Wren's failures could not be blamed on a planted barrier: the catalogue gave expected outcomes for Knock and Cog only, so a gated Iris failing at the far-right sidebar was blamed on the agent | manual test, 6 December | expected outcomes for the screen-reader, magnifier and first-time personas on every task with expectations (23 tasks), taken from the site manifests' barrier tables | #44 |
| 16 | A prompt-only Iris failure was then also blamed on the far-right sidebar, although prompt-only runs perceive the whole page; and the template explanation said "a known barrier for this person: success" | live check | expected outcomes carry the barrier's limit ([L1]…[L4]); a perception barrier counts only when perception was enforced; explanations mention a known barrier only when there is one | #45 |

All fixes are covered by automated tests (416 pass) and were deployed with `[skip ci]` and a manual deploy, to save GitHub Actions minutes.

## Known limitations
- **Model capability:** Gemini 3.5 Flash-Lite sometimes ignores clear evidence (it scrolls a fully listed page; it may not try the mouse, so the gate has nothing to refuse). gpt-oss-120b on Groq handled the same task in one step. Both are offered in the product.
- **Provider limits:** the free tiers return HTTP 429 or 503 in bursts. Vanguard records these runs as infrastructure failures, never as results.
- **Labels:** Echo, Iris and Wren have 17, 5 and 3 human-labelled steps; their enforcement is checked here, but the checker's accuracy on them rests on few labels.
