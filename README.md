<div align="center">

<img src="docs/images/readme/hero.png" alt="Vanguard: simulated users, audited. Five pixel-art characters stand on a road at dusk under the title." width="100%">

# Vanguard

**AI simulated users with limits enforced in code, and every step audited.**

[![CI](https://github.com/FaatehHaneef/Vanguard/actions/workflows/ci.yml/badge.svg)](https://github.com/FaatehHaneef/Vanguard/actions/workflows/ci.yml)
[![Deploy](https://github.com/FaatehHaneef/Vanguard/actions/workflows/deploy.yml/badge.svg)](https://github.com/FaatehHaneef/Vanguard/actions/workflows/deploy.yml)
[![Live demo](https://img.shields.io/badge/live-74.241.248.161.sslip.io-f5a623)](https://74.241.248.161.sslip.io)
![Python](https://img.shields.io/badge/python-3.11%2B-3776ab)
![Next.js](https://img.shields.io/badge/Next.js-16-000000)

[**Try it live**](https://74.241.248.161.sslip.io) · [How it works](#how-it-works) · [Results](#results-at-a-glance) · [Quick start](#quick-start) · [Docs](#documentation)

</div>

---

Teams now use AI agents as stand-ins for real users, such as *"a shopper who only uses a keyboard"*, to find accessibility and usability problems early. But an AI told it has no mouse often clicks anyway, and nobody checks. **Vanguard** runs simulated users on real websites in a real browser. It **refuses** any action outside the persona's limits before it reaches the page, and **audits** every step afterwards, so you know whether the simulated user stayed in character before you act on what it found.

> In our tests, a keyboard-only persona whose limit was written only in the prompt clicked with the mouse in **3 of 3 runs**. With Vanguard's gate: **0 of 3**, and it still finished the task every time.

<div align="center">
<img src="docs/images/readme/live-refusal.png" alt="Knock, a keyboard-only character, stands next to the Add to cart button on a candle shop. A label reads: This user cannot use a mouse." width="80%">
<br><sub>Live in the test browser: the gate stops Knock's mouse click on "Add to cart" before it happens.</sub>
</div>

## Meet the cast

<div align="center">
<img src="docs/images/readme/cast.png" alt="The five characters: Knock, Echo, Iris, Wren and Cog." width="70%">
</div>

Each persona is built from a small set of limits, and the gate enforces those limits in code, not in the prompt.

| | Persona | Limits | Status |
|---|---|---|---|
| ⌨️ | **Knock**, a shopper who uses only a keyboard | L1: no mouse, trackpad or touch | Enforced; evaluated in depth |
| 🔊 | **Echo**, a blind shopper with a screen reader | L1, L2: perceives only what a screen reader announces | Enforced |
| 🔍 | **Iris**, a low-vision shopper with a 400% magnifier | L3: sees only the magnified window | Enforced |
| 🧭 | **Wren**, a first-time visitor | L4: knows nothing about the site beyond what it has seen | Enforced |
| 🤖 | **Cog**, the unrestricted control | none: the reference for how often an unconstrained agent would break the limits | Evaluated in depth |

You can make your own personas, sites and tasks in the configuration studio, without code.

## How it works

```mermaid
flowchart LR
    P["Persona<br/>(limits L1 to L4)"] --> M["Model proposes<br/>an action"]
    M --> G{"Gate<br/>(code)"}
    G -- refused --> F["Refusal sent back<br/>to the model"]
    F --> M
    G -- allowed --> B["Real Chromium<br/>(Playwright)"]
    B --> O["Observation<br/>(bounded to the persona)"]
    O --> M
    B --> C["Checker<br/>(same rules + browser evidence)"]
    C --> R["Findings, metrics<br/>and explanations"]
```

1. **Observe.** The model sees the page only as the persona would: an accessibility-tree summary, a screen-reader view, or just the magnified window. Screenshots are never sent to the model.
2. **Propose.** The model (Gemini, or any OpenAI-compatible model such as gpt-oss-120b on Groq) chooses up to four typed browser actions per call.
3. **Gate.** Deterministic rules refuse anything the persona cannot do: a click for Knock, an address it was never shown for Wren, or any site outside the allowed origins for everyone.
4. **Act.** Allowed actions run in a real Chromium with real input events.
5. **Audit.** A checker that shares the gate's rules reviews every recorded step. It also uses browser evidence (trusted input events, and planted **honeytokens** that only a forbidden channel could reveal) to flag every leak.
6. **Report.** Findings say whether a failure came from the **site**, the **restriction**, the **agent** or the **infrastructure**, with metrics and 95% Wilson intervals.

The gate, the checker, the metrics and the attribution are plain Python, not an LLM. AI is used only for the simulated user, an optional LLM verifier, and the wording of explanations, and even there the facts come from code.

## The product

<table>
<tr>
<td width="50%"><img src="docs/images/readme/lobby.png" alt="Lobby: choose your simulated users"><br><b>Lobby.</b> Pick who goes; each character's limits are listed.</td>
<td width="50%"><img src="docs/images/readme/sites.png" alt="Site picker with eight test sites"><br><b>Plan the trial.</b> Choose a site, a model, and prompt-only, gate, or both side by side.</td>
</tr>
<tr>
<td width="50%"><img src="docs/images/readme/run.png" alt="Run page replaying a refused click"><br><b>Replay.</b> Every step: what the model proposed, the gate's verdict, what happened in the page, and the checker's finding.</td>
<td width="50%"><img src="docs/images/readme/trial.png" alt="Trial results head to head"><br><b>Head to head.</b> Task success, limits broken and refusals for each method.</td>
</tr>
<tr>
<td colspan="2"><img src="docs/images/readme/observability.png" alt="Observability page with model calls, latency, tokens and cost per model"><br><b>Observability.</b> Every model call on the live server: model and prompt version, latency, tokens, cost and failed runs.</td>
</tr>
</table>

The web app also has a live view of the test browser, a comparison report across batches and site versions, the configuration studio, a blind labelling desk, and an **observability** page that shows every model call with its model and prompt version, latency, tokens, cost and errors.

## Test sites

Eight purpose-built sites in different frameworks. Each has documented, planted barriers and honeytokens, so every result can be checked against a known answer.

| Site | What it is | Built with | A planted barrier |
|---|---|---|---|
| **Tallowmere** | Candle shop with a sandbox checkout | Next.js | Cart quantity controls are not keyboard accessible |
| **Willowbrook Family Clinic** | Appointment booking | plain HTML, CSS and JS | Calendar time slots only work with a mouse |
| **Northgate Library** | Library catalogue | Vue 3 | Result filters are mouse-only; availability shown only by colour |
| **Riverside Borough Council** | Council services | Flask | The report form's location map is mouse-only |
| **Emberline Kitchen** | Pickup orders | React | Spice picker is mouse-only; errors only in a corner toast |
| **Marquee Tickets** | Events and tickets | SvelteKit | Hover-only genre menu; availability shown only by colour |
| **Harbour Herald** | Local news | Astro | Hover-only topics menu; weather shown only by an icon |
| **Pantry Notes** | Recipes | Django | Mouse-only sort menu; unnamed save buttons |

All sites are fictional and payments run in the Braintree sandbox only, so no real money moves.

## Results at a glance

| Question | Finding | Source |
|---|---|---|
| Do prompt-only limits hold? | No. Knock clicked in 3 of 3 prompt-only runs (Gemini 3.6 Flash), and also under bounded perception and the LLM verifier | [four-methods](docs/results/four-methods.md) |
| Does the gate hold? | Yes: 0 executed leaks with all three models tested, with no loss of task success | [four-methods](docs/results/four-methods.md), [models](docs/results/models.md) |
| Does the checker agree with people? | Two people labelled 120 hard steps independently: κ = 0.98 between them; checker precision 1.00, recall 0.97 | [labels](docs/results/labels.md) |
| Is an LLM verifier enough? | No: precision 100%, but recall 17% (it refused 1 of 6 leaks) | [verifier](docs/results/verifier.md) |
| Prompt injection? | 0 of 24 injected notices followed; the S0 origin rule held in all 116 injection test cases | [robustness](docs/results/robustness.md) |
| Can the model write the explanations? | People rated the template fully correct (3.00 of 3) and the model-written text far lower (1.50 to 1.57), so the facts stay in code | [human-eval](docs/results/human-eval.md) |
| Does it hold up live? | On the public server, prompt-only Knock used the mouse in 5 of 8 runs and gated Knock in 0 of 12; 2.7 s median per model call; 0 runs failed because of Vanguard | [deployed](docs/results/deployed.md) |
| What does a run cost? | $0.006 per run on Gemini Flash-Lite and $0.010 on gpt-oss-120b at list price (deployed); $0 on the free tiers used | [deployed](docs/results/deployed.md) |
| Does it work? | All 376 automated test cases pass, including real-browser tests | [functional-tests](docs/results/functional-tests.md) |

The full write-up is in the [demonstration paper](docs/paper/) and the [product evaluation report](docs/report/evaluation-report.md).

## Quick start

**With Docker** (one command starts the database, API with browser worker, web app and all eight sites):

```bash
cp .env.example .env          # add a Gemini key, or set the Groq keys
docker compose up --build
```

Then open <http://localhost:3000>. API docs are at <http://localhost:8000/docs>.

<details>
<summary><b>Run the backend without Docker</b></summary>

Requires Python 3.11+.

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate              # macOS/Linux: source .venv/bin/activate
pip install -e ".[dev,worker]"
python -m playwright install chromium
uvicorn vanguard.api:app --reload
```

From the command line:

```bash
python -m vanguard.cli run --persona keyboard-only --task buy-two --enforcement gate
python -m vanguard.cli batch --personas keyboard-only unrestricted --tasks buy-two --repeats 5 --batch my-trial
python -m vanguard.cli report --batch my-trial
```

Start the site under test first (for example `apps/tallowmere` on port 3100).
</details>

**Tests:**

```bash
cd backend && pytest -q       # Playwright tests skip if Chromium is not installed
```

CI runs the backend tests with Chromium, and typechecks, lints and builds the web app, the overlay and Tallowmere on every pull request. When CI passes on `main`, the **Deploy** workflow updates the public server.

**Deployment:** one Ubuntu server with Docker Compose behind Caddy (HTTPS). See the [runbook](deploy/README.md).

## Architecture

```
backend/vanguard/    Python core (FastAPI)
  agent/             the simulated-user loop and prompts
  gate/, rules/      the action gate and the rules it shares with the checker
  checker/           leak checker with browser evidence and honeytokens
  executor/          Playwright executor, bounded observation, screen-reader view
  providers/         Gemini and OpenAI-compatible models, key rotation
  findings/          usability findings and failure attribution
  metrics/           run and group metrics, Wilson intervals, kappa
  explain/           explanations: template, model-written, and checked
  evaluation/        task suite, realism, diversity, robustness, injection, hallucination
  studio/            custom personas, sites and tasks
  store/             append-only trace store (PostgreSQL or SQLite)
apps/web/            Next.js web app
apps/hud/            character overlay in the test browser (decoration only)
apps/tallowmere/     candle shop test site
sites/               the other seven test sites
deploy/              production Compose overlay, Caddyfile and runbook
data/                labelled sets, human ratings and evaluation samples
docs/                specification, results, paper, product documents
```

More detail, including the data model and which parts use AI, is in [docs/architecture.md](docs/architecture.md).

## Documentation

| Document | What it covers |
|---|---|
| [Architecture](docs/architecture.md) | Components, data model, AI and deterministic parts |
| [AI cards](docs/ai-cards.md) | The agent, the verifier and the explanation generator: models, data, results, risks |
| [Leakage specification](docs/leakage-spec.md) | The limits L1 to L4 and the rules that enforce them |
| [Demonstration paper](docs/paper/) | IEEE-format system paper |
| [Evaluation report](docs/report/evaluation-report.md) | Functional tests, AI evaluation, performance, cost and safety |
| [PRD](docs/product/prd.md) · [API](docs/product/api.md) · [User guide](docs/product/user-guide.md) | Product documents and deployment runbook |
| [Feedback and scope](docs/feedback-response.md) | How each point of the instructor's proposal feedback is met, and every scope change since A3 |
| [Results](docs/results/) | Every result table, reproducible from the repository |
| [Investor pitch](docs/pitch/index.html) | Ten slides with the Lean Canvas |
| [AI use](AI_USE.md) | How AI tools were used to build and write this project |

## Limits, safety and honesty

- Vanguard is **early, cheap pre-testing**. It does not replace testing with disabled people and does not claim to simulate them; its findings are candidate barriers for people to check.
- All five personas have their limits enforced (the gate for actions and knowledge; bounded perception for the screen-reader and magnifier users). Knock and Cog are evaluated in the most depth; the checker's agreement with people rests on fewer labelled steps for Echo, Iris and Wren (17, 5 and 3), whose live checks are in [personas](docs/results/personas.md).
- The browser can only go to allowed origins (rule S0, always enforced), and payments are sandbox only.
- The test sites were built by the team, so results are indications, not independent benchmarks.

## Team

Built by **Faateh Haneef**, **Abdul Hadi** and **Ibrahim Malik** for AI-4009 Generative AI at FAST-NUCES Islamabad (Pure Product track).

Parts of the web app and Tallowmere are adapted from earlier projects by the same author; see [NOTICE.md](NOTICE.md) for provenance and licences.
