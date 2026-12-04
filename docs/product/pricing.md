# Commercial cost model and pricing proposal

3 December 2026. **Status: agreed for the pitch** (decisions in Section 8). These are predicted prices for a commercial product, not charges. The project itself spends nothing: every run so far used free tiers, so the real cost to date is $0. This document predicts what Vanguard would cost to run as a paid product, and suggests how to charge for it.

Reproduce the cost tables with `python backend/scripts/cost_model.py`. The prices and run profiles are written down in that script.

## 1. What a run costs today (measured)

Measured from the finished runs in the dev database (14 runs on Gemini 3.5 Flash-Lite, 30 on gpt-oss-120b):

| Model | Steps per run | Model calls per run | Input tokens per call | Output tokens per call |
|---|---:|---:|---:|---:|
| Gemini 3.5 Flash-Lite | 9.7 | 6.1 | 2,226 | 51 |
| gpt-oss-120b (Groq) | 8.0 | 8.0 | 1,580 | 245 |

gpt-oss writes about five times as many output tokens per call, because its reasoning is billed as output.

Today's runs are small: short tasks on small test sites, a text view of the page, and no LLM verifier. At paid prices one such run would cost about **half a cent**.

## 2. What a commercial run would look like (assumptions)

On customers' real sites, runs grow in every direction: longer tasks, bigger pages, richer personas, more checks. There are two assumed run sizes:

| | Today (measured) | Standard (assumed) | Deep (assumed) |
|---|---|---|---|
| Agent calls per run | 6 | 30 | 80 |
| Input tokens per agent call | 2,200 | 6,000 (bigger pages, longer persona, more history) | 10,000 (adds a screenshot per step) |
| Output tokens per agent call | 50 | 150 | 300 |
| LLM verifier | none | about 1 step in 5 (6 calls) | every step (80 calls) |
| Written explanation | template | 1 LLM call per run | 1 longer LLM call |
| Total tokens per run (Gemini) | 13 K in, 0.3 K out | 206 K in, 6.7 K out | 1.06 M in, 42 K out |

These sizes are estimates, not measurements. A pilot with one real customer site would replace them.

## 3. Prices used (list prices per million tokens, read 3 December 2026)

| Model | Input | Output | Cached input | Source |
|---|---:|---:|---:|---|
| Gemini 3.5 Flash-Lite | $0.30 | $2.50 | $0.03 | [Gemini API pricing](https://aistudio.google.com/docs/pricing) |
| Gemini 3.6 Flash (from 1 Jan 2027) | $1.50 | $7.50 | $0.15 | same ($0.75 / $3.75 until 31 Dec 2026) |
| gpt-oss-120b on Groq | $0.33 | $0.71 | $0.17 | [Groq model page](https://console.groq.com/docs/model/openai/gpt-oss-120b) |
| Claude Haiku 5.5 | $0.10 | $0.50 | not confirmed | Anthropic price list (prompts up to 100K tokens) |
| Claude Sonnet 5.5 | $2.00 | $10.00 | $0.10 | Anthropic price list |
| Claude Opus 5.5 | $4.00 | $20.00 | $0.20 | Anthropic price list |

Batch processing halves the price on Gemini and Claude. It suits checks that run after the run ends (verifier re-checks, reports), but not the live agent.

## 4. Predicted model cost per run, three options

| Option | Who does what | Today run | Standard run | Deep run | Standard, cached | Deep, cached |
|---|---|---:|---:|---:|---:|---:|
| **1. Gemini paid** | agent Flash-Lite; verifier and explanation 3.6 Flash | $0.005 | $0.12 | $0.82 | $0.08 | $0.49 |
| **2. Gemini + Groq** | agent gpt-oss-120b (deep runs: Flash-Lite, because Groq takes no images); verifier gpt-oss; explanation 3.6 Flash | $0.005 | $0.11 | $0.47 | $0.09 | $0.32 |
| **3a. Claude, Haiku + Sonnet** | agent Haiku 5.5; verifier and explanation Sonnet 5.5 | $0.002 | $0.14 | $1.17 | $0.12 | $0.89 |
| **3c. Claude, Haiku first** | agent and verifier Haiku 5.5; explanation Sonnet 5.5 | $0.002 | $0.07 | $0.25 | $0.07 | $0.25 |
| 3b. Claude, Sonnet only (quality ceiling) | everything Sonnet 5.5 | $0.035 | $0.61 | $3.37 | $0.39 | $2.18 |

"Cached" assumes 60% of each call's input repeats from the previous call (system prompt, persona, tool list, earlier steps) and is billed at the cached price.

**Reading the table:**
- **Every option costs cents per standard run.** Model cost is not what decides the business; the quality of the agent is.
- **Option 2 is cheapest among the models we already use**, mainly for deep runs, because Groq's output tokens are cheap.
- **Option 3c (Claude Haiku first) is the cheapest overall on paper.** It also keeps one provider and one API. But two of its numbers are assumptions: Haiku's output tokens (thinking counts as output) and whether Haiku is good enough as a verifier. Anthropic has no free tier, so checking this costs money: about 20 standard runs, under $2.
- **Sonnet everywhere (3b) costs about 5 to 8 times more.** Keep it as a "premium accuracy" setting, not the default.
- Opus 5.5 is not needed for any part of a run. At most it would write a few final reports.

**Recommendation for the pitch:** quote option 2 as the plan we have already built and measured, and option 3c as the cost-down path once we can afford a small measurement. Say **"about $0.10 per standard run and $0.30 to $0.80 per deep run"**.

## 5. Free tiers: what they are good for

| | Gemini free tier | Groq free tier |
|---|---|---|
| Limits | Per Google Cloud **project**, not per key (resets midnight Pacific) | Measured today: 1,000 requests a day and 8,000 tokens a minute per key |
| What it handles | Our current development and demos | About one standard agent call per minute, so demos only |
| Commercial use | Not a plan: limits are small, and free-tier prompts may be used by Google to improve its products, which is wrong for customers' sites | Same: too small to serve customers |

**Where free tiers do fit commercially:** the **Free plan below runs only on our own eight public test sites.** That has no customer data, so a free tier's data terms don't matter there, and quick runs are tiny. Free-tier quota could carry most Free-plan traffic until it outgrows it.

Stacking many free projects to multiply quota is fine for a student project, but it isn't a business plan, and the pitch should not rely on it.

**Credits instead of cash:** Google for Startups Cloud credits (proposal Section 10) and similar startup or research credit programmes from Anthropic and Groq would cover a pilot without real spend. Eligibility must be checked on each official page before claiming it.

## 6. Server cost

Model tokens are only part of it. Each run also drives a real Chromium browser.
- **Pilot:** one VPS at **$20 to $40 a month** (proposal Section 10), enough for a few runs at once.
- **At scale:** about one browser per concurrent run (roughly 1 vCPU and 1 GB of memory). A standard run takes a few minutes, so one 4-vCPU server handles a few thousand standard runs a day. That is **well under $0.01 per run** in server cost. The exact server prices still need checking on the provider's calculator.

## 7. Pricing proposal (suggestions to choose from)

**Core idea: a monthly plan plus credits.**
- 1 standard run = 1 credit.
- 1 deep run = 5 credits.
- A quick run on the public test sites = free.
- A premium persona costs **+1 credit per run**. This covers the persona levels you asked about: personas that need screenshots or screen-reader or magnifier perception cost more tokens to simulate, so they cost more credits, without a separate price list per character.

This keeps one simple unit that follows our real cost, which grows with run depth and persona type.

| Plan | Price (suggested) | Includes | Our model cost at the plan's full use (option 1 / option 2 cached) | Gross margin on model cost |
|---|---:|---|---:|---:|
| **Free** | $0 | Our 8 public test sites only; quick runs (30 a month); core personas; live view and replay | ≈ $0.15 | n/a (marketing) |
| **Starter** | $39 / month | 1 verified own site; 100 credits; core personas (keyboard-only, low vision, first-time, unrestricted); findings report | $12 / $9 | 69% / 78% |
| **Team** | $149 / month | 3 sites; 400 credits; all personas including premium; method comparison; PDF and email reports; 3 seats | $48 / $34 | 68% / 77% |
| **Pro** | $399 / month | 10 sites; 1,200 credits; deep runs; **customisation** (studio: custom personas, tasks and sites); API and CI hook | $145 / $103 | 64% / 74% |
| **Institution** | from $1,200 a year per lab or course | Research labs and courses: pooled credits, labelling desk, exportable data for papers, many seats | depends on the pool | |
| **Add-ons** | extra credits at about $0.35 each (packs of 100) | Top-ups for any paid plan | $0.12 / $0.09 | 66% / 75% |

Margins exclude the server, payment fees and support. A healthy software business aims for about 70% after those, which is why the suggested prices sit a little above the cost floor.

**Ways to gate, and what to use each for:**
- **By run volume (credits):** the main lever, because it follows real cost.
- **By persona:** core personas on every paid plan, premium personas from Team up. Premium personas also cost +1 credit.
- **By customisation:** custom personas, tasks and sites in the studio only on Pro and Institution. This is what serious UX teams and researchers pay for.
- **By sites and seats:** number of verified own sites and team members.
- **Annual billing:** two months free.

**Later: mobile and desktop apps.** Testing native apps needs emulators or a device farm, which costs far more per run than a browser, plus a different perception layer (the platform's accessibility tree instead of the page's). Sell it as a separate add-on with its own credit rate once it exists, not as part of the base plans. In the pitch it belongs in the roadmap, not the price list.

**Payments:** sandbox only (project rule). The existing Braintree sandbox could take plan subscriptions and credit top-ups, with a credit ledger deducting per run. That is a build task, not part of this document.

## 8. Decisions (agreed 3 December 2026)

1. The pitch quotes **option 2 (Gemini + Groq)** as the main cost line, since it is built and measured, and **option 3c (Claude Haiku first)** as the cost-down path.
2. Plans and credits as in Section 7: Free, Starter $39, Team $149, Pro $399 a month; institutional licence from $1,200 a year.
3. Premium personas are gated **both** by plan (Team and up) and by credits (+1 per run).
4. **No spend:** Claude Haiku 5.5 is not measured. Option 3c's numbers stay marked as an estimate.
5. Funding ask in the pitch: **US$25,000 for 12 months**, split 30% pilot model and server costs (10 pilot labs and teams at about 400 standard runs a month each is about $5,300 in model use, plus a larger server), 45% own-site testing and PDF reports, 25% studies with real users. This is a planning figure, not a quote.
