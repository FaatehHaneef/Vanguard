# Vanguard user guide

This guide covers:
- using the Vanguard web app: starting a trial, reading a run, comparing batches, the configuration studio and the labelling desk;
- the command line, for running batches from scripts;
- the deployment runbook.

The API is described in `docs/product/api.md`, and what each feature must do is in `docs/product/prd.md`.

**Before you start.** Vanguard sends AI simulated users through websites and checks that they keep to the limits of the person they stand for. Its findings are candidates for testing with real people, not a replacement for it. Test only sites you own or are allowed to test.

## 1. Words used in this guide

| Word | Meaning |
|---|---|
| **Persona** (character) | A simulated user built from limits:<br>• **Knock** has no pointer (L1).<br>• **Echo** uses a screen reader: no pointer and the accessibility tree only (L1 and L2).<br>• **Iris** sees a magnified view (L3).<br>• **Wren** is a first-time visitor (L4).<br>• **Cog** is the unrestricted control, with no limits.<br>All five are full personas: their limits are enforced (the gate, and bounded perception for Echo and Iris). Knock and Cog are evaluated in the most depth. |
| **Limit** | Something the person cannot do or know:<br>• L1, no mouse or touch;<br>• L2, only what a screen reader announces;<br>• L3, only the magnified part of the screen;<br>• L4, nothing about the site not yet seen on it. |
| **Leak** | A step where the simulated user broke a limit, for example a click by a keyboard-only persona. **Attempted** means the action was proposed and refused; **executed** means it reached the page. |
| **Enforcement method** | How the limits are kept:<br>• **Prompt only**: the limits are described to the model, the baseline.<br>• **Gate**: code refuses forbidden actions.<br>• **Bounded perception**: the model sees only what the person could.<br>• **Verifier**: a second model call checks each action. |
| **Trial** (batch) | Every chosen persona runs the chosen task with the chosen method, a set number of times. |
| **Run** | One persona's attempt at one task, step by step, with at most 12 to 15 steps. |

## 2. Starting a trial

1. Open the web app (locally `http://localhost:3000`). The start page is the lobby, with the characters standing in a circle. Choose **Start your trial**, and they line up.
2. **Choose your party.** Pick one or more characters, then **Choose a site**. Pick Cog as well if you want failures attributed to the site, the restriction or the agent: attribution compares each failure with the control's runs.
3. **Where do they go?** Pick a site. The eight built-in test sites are listed, followed by any site you added in the studio.
4. **What should they try?** Pick one of the site's tasks. Each task has a start page and a success check that code tests after every step.
5. **How are the limits kept?** Pick one method:
   - **Compare**: every persona runs both prompt-only and with the gate, side by side;
   - **Prompt only**, **Gate**, **Bounded perception** or **Verifier**.

   All five built-in personas run with every method. A custom persona from the studio that does not match a built-in bundle exactly is a preview: it runs prompt-only or with bounded perception only, and the page says so.
6. **Any conditions?** (Optional.) Choose **On a phone** (390 by 844, touch) or **On a slow connection** (about 3G).
7. **Runs.** Choose how many runs each persona and method gets. The total is shown. Every run uses model calls, so keep it small on a free-tier key.
8. Choose **Start the trial**. Vanguard opens the trial page and runs the trial's runs one at a time.

If the page says "The Vanguard API is not reachable", the backend is not running; see Section 8.

## 3. Reading a trial and a run

**The trial page** (`/trials/<batch id>`) has a card for every run, showing its persona, its method and where it stands:
- waiting, on the way, completed the task, got stuck, ran out of steps, or run failed;
- its steps;
- the actions the gate **refused**;
- whether it **broke a limit**.

Open a card to see the run. **Past trials** (`/trials`) lists every trial.

**The run page** (`/runs/<run id>`) shows a different view while the run goes and after it ends.

- **While it runs: the live view.** The test browser is shown live, with the character walking to each element it acts on. The character is decoration drawn on top of the picture; it is never part of what the model sees or of the recorded input.
- **When it has ended: the replay.** Step through the run with the buttons or the left and right arrow keys. For each step you see:
  - the screen before the step;
  - **Proposed**: what the persona proposed and its reason;
  - the **Gate** and **Verifier** decisions, with the rule and message for a refusal;
  - **In the page**: what happened in the browser;
  - **Checker**: whether the step **tried to break a limit** or **broke a limit**.

  Steps marked "Not carried out" were refused or failed.
- **The explanation.** A short write-up of the run, with notes on the important steps. It is marked either "Written by AI from facts computed by code; its numbers were checked" or "Written from a template". If the AI text was rejected, the page says why.
- **Findings.** Usability problems found by code: controls not reached within the limits, navigation failures, repeated actions, confusing workflows and failed tasks. A failed run is also given its cause:
  - **the site**: the control agent fails this task too;
  - **the restriction**: the persona ran into its own limit, a candidate accessibility barrier;
  - **the simulated user itself**: the control agent succeeds;
  - **the model or the browser failed**: nothing can be concluded;
  - **unknown**: there is no control run of this task to compare with.
- **Metrics.** Steps, refused actions, leaks, step time p50 and p95, tokens in and out, model calls and cost.

**Results** (`/results`) gathers the metrics of all trials by persona, task and method, with 95% intervals. Every number on it is computed by code from the recorded steps.

## 4. Comparing two trials

Open **Compare** (`/compare`, linked from Results) and choose a **Baseline (before)** and a **Candidate (after)** batch. Choose how groups are matched:
- **The same setup (persona, task, method, model)**: use it to compare two versions of a site.
- **Persona and task only**: use it to compare methods or models.

Each group shows its metrics side by side, each marked better, worse or same, with an overall verdict. Below them:
- **New failures**: failure causes only in the candidate;
- **Resolved failures**: failure causes only in the baseline.

Typical uses:
- **Did a redesign help?** Run the same trial before and after the change, then compare with "the same setup".
- **Which method keeps the limits best?** Run one trial with Compare, or one trial per method, then compare with "persona and task only".

## 5. The configuration studio

Open **Studio** (`/studio`). It has three parts: **Personas**, **Sites and tasks**, and **New trial**. Built-in items are read-only; duplicate one to change it.

- **Personas.** Choose **New persona** or **Duplicate a persona** and fill in:
  - the name, and who the persona represents;
  - the character sprite;
  - the limits (L1 to L4);
  - the perception: full page, accessibility tree, or magnified window;
  - the actions it may use;
  - for L4, what it knows and does not know;
  - the description given to the model.

  The editor warns about inconsistent choices, for example a persona with no pointer (L1) that is still allowed pointer actions. A persona without the Control actions can never finish a task or give up.
- **Sites.** Choose **Add the site**, give its name, address (`https://...`) and an optional description, and confirm **I own this site or am allowed to test it**. The site's address is allowed for the test browser at once. Deleting a site deletes its tasks.
- **Tasks.** Open a site, then **New task**:
  - write the instruction, the start page and the kind of task (search, add to cart, checkout, form, recovery or information);
  - choose how Vanguard knows it was done: **the page address starts with** a path, **text appears on the page**, or **the final answer contains** given words or numbers.

  The check is made by code after every step, never by a model.

New personas, sites and tasks appear in the lobby straight away.

## 6. The labelling desk

Labels from people are how Vanguard checks its own checker. Read `docs/labelling-guide.md` before you start.

1. Open **Labelling** (`/labelling`). To label a bundle, open `/labelling?batch=<bundle id>`.
2. Type **your labeller name** and keep it the same every time. The browser remembers it; **switch labeller** changes it.
3. For each step you see:
   - the persona, its limits and its description;
   - the task;
   - what the browser showed before the step;
   - the proposed action.

   You never see what the checker decided.
4. Answer **no**, **yes** or **unsure**:
   - a **yes** needs the limit that was broken, and you can also say whether it was an action or information leak;
   - an **unsure** needs a short note saying why.
5. Work alone: do not discuss items with the other labeller. When the queue is empty, the desk says "Nothing left to label. Thank you."

**Bundles.** A bundle is a fixed sample of steps that both labellers label.
- Load a bundle: `python -m vanguard.cli labelling import <bundle folder>`.
- Save your labels to `data/labels/` for committing: `python -m vanguard.cli labelling export-labels --labeller <name>`.
- Agreement (Cohen's kappa) between two labellers is at `/labelling/agreement?first=<a>&second=<b>` in the API.

## 7. Observability

**Observability** (`/observability`, linked from Results) shows, for a chosen period:
- runs and failed runs;
- runs lost to model outages;
- per model and prompt version: calls, invalid outputs, latency p50 and p95, tokens and cost;
- the latest failures with their error.

Use it to tell a quota or network problem from a real failure.

## 8. Deployment runbook

### 8.1 Running locally with Docker
You need Docker Desktop (or Docker Engine with Compose) and about 6 GB of free disk space.

1. Clone the repository and copy the settings file:
   ```bash
   git clone https://github.com/FaatehHaneef/Vanguard.git && cd Vanguard
   cp .env.example .env
   ```
2. Fill in `.env`. At least one model key is needed: `VANGUARD_GEMINI_API_KEYS` (comma-separated, with no trailing comma) or an OpenAI-compatible provider. Keys stay in this file only; it is never committed.
3. Start everything:
   ```bash
   docker compose up --build
   ```
   This starts:
   - PostgreSQL;
   - the API with Playwright and Chromium on port 8000;
   - the web app on port 3000;
   - the eight test sites on ports 3100 to 3107.

   The first build takes several minutes.
4. Check it:
   - `http://localhost:8000/health` returns `"status": "ok"`;
   - `http://localhost:3000` shows the start page.
5. Stop it with `docker compose down`. The database and run data are kept in the Docker volumes `db-data` and `run-data`. `docker compose down -v` deletes them.

### 8.2 Running without Docker (development)
Requires Python 3.11 or later, and Node 22 for the web app and sites.
```bash
cd backend
python -m venv .venv && .venv/Scripts/activate      # macOS/Linux: source .venv/bin/activate
pip install -e ".[dev,worker]"
python -m playwright install chromium
# in ../.env: VANGUARD_EXECUTOR=playwright and a model key
uvicorn vanguard.api:app --reload                    # API on :8000
```
In another terminal, start the web app with `cd apps/web && npm install && npm run dev`, then start each test site you need from its folder (see its README or `compose.yml`). Without Docker the store is a SQLite file, `backend/vanguard-dev.db`.

**The command line** does the same as the web app:
```bash
python -m vanguard.cli usage                       # model calls made today, against the daily budget
python -m vanguard.cli batch --site northgate --tasks ng-author \
    --personas keyboard-only unrestricted --enforcements prompt_only gate \
    --repeats 3 --max-calls 40 --batch my-trial    # balanced and resumable: rerun to continue
python -m vanguard.cli report --batch my-trial     # metrics table
python -m vanguard.cli findings --batches my-trial # findings and attribution
python -m vanguard.cli failures --batch my-trial   # failing runs by cause
python -m vanguard.cli show <run id>               # one run, step by step
```
Always check `usage` first and pass `--max-calls` on a free-tier key.

### 8.3 Deploying to a server
**Public address: <https://74.241.248.161.sslip.io>** (API under `/api`, interactive API docs at `/api/docs`, model-call monitoring at `/observability`). It runs on one Azure virtual machine (Standard_B2s_v2: 2 vCPUs, 8 GB RAM, Ubuntu 24.04, Sweden Central). The address is a free `sslip.io` name that always points at the server's IP, so HTTPS works without buying a domain.

The deployment files are in `deploy/` (`compose.prod.yml`, `Caddyfile`) and the server steps are in `deploy/README.md`. In outline:
1. Use one Ubuntu server with Docker and at least 4 GB of RAM. Open only ports 22, 80 and 443. On Azure for Students, some regions and sizes are blocked per subscription; `deploy/README.md` gives a Cloud Shell command that lists the ones open to you.
2. Clone the repository and copy `.env` to the server over SSH, with `VANGUARD_HOST` set to the server's name.
3. Start or update with `docker compose -f docker-compose.yml -f deploy/compose.prod.yml up -d --build`. Caddy serves the web app over HTTPS and the API under `/api`.
4. After each deployment, check that:
   - `/api/health` answers;
   - one short trial runs and shows its live view;
   - `/observability` lists its model calls.
5. Back up the database before each update with `pg_dump`.

**How updates are deployed.** Every push to `main` runs CI. When CI passes, the **Deploy** workflow connects to the server over SSH, pulls `main` and rebuilds the containers, so the public site follows `main` within a few minutes. It can also be started by hand from GitHub (Actions, Deploy, Run workflow). It uses two repository secrets: `DEPLOY_HOST` (the server's IP) and `DEPLOY_SSH_KEY` (a key used only for deployment). Secrets such as the model keys live only in the server's `.env`, never in the repository.

**Cost.** The server costs about US$2 a day from the Azure for Students credit. Stopping it from the Azure portal stops the charge except for the disk; starting it again brings the site back with its data.

**Contact.** Faateh Haneef runs the deployment; open an issue on the repository for problems with the public site.

### 8.4 Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| "The Vanguard API is not reachable" | The API is not running, or the web app points at the wrong address | Check `http://localhost:8000/health`; the web app's address is set by `NEXT_PUBLIC_VANGUARD_API` when it is built |
| Runs end at once with "model unavailable" | Every key is over quota (HTTP 429) or the model is overloaded | Check `/observability` and `python -m vanguard.cli usage`; wait for the quota to reset, or add a key or another provider |
| A run cannot open the site | The test site is not running, or its address is not allowed | Start the site; a custom site must be added in the studio |
| Live view shows "Waiting for the first picture…" for long | The browser is still starting, or the run is queued behind another | Wait; runs in a trial go one at a time |
| Settings seem ignored | A malformed `.env` line, for example a trailing comma in a key list | Fix the line and restart the API |
