# Vanguard API guide

The Vanguard API is a JSON-over-HTTP API served by FastAPI. The web app uses it for everything, and scripts can use it the same way.

- **Full reference:** `docs/product/openapi.json`, the OpenAPI 3.1 schema exported from the running API (`curl http://localhost:8000/openapi.json`). A running API also serves it as interactive pages at `/docs`.
- **Base address:**
  - locally, `http://localhost:8000`;
  - on the deployed server, `https://<host>/api`, with the interactive docs at `/api/docs`.
- **Authentication:** none in this release. Run the API only where you trust who can reach it.
- **Errors:** FastAPI's usual shape, `{"detail": "message"}` or `{"detail": [{"loc": [...], "msg": "..."}]}`.
  - 404: no such item.
  - 409: a conflict, such as editing a built-in item or watching a run that has ended.
  - 422: the request does not fit the contract or a rule.
- **Ids:** runs and batches use 32-character hex ids. Personas, sites and tasks use readable ids such as `keyboard-only`, `northgate` and `ng-author`.

The examples are real responses. The `GET` examples come from the A3 task-suite batches. The `POST` examples come from a throwaway instance with the offline `fake` provider, which makes no model calls (its runs give up at once). Long fields are shortened with `…`.

## Endpoints at a glance

| Area | Method and path | What it does |
|---|---|---|
| Status | `GET /health` | Version, contract and prompt versions, executor, enabled providers |
| Catalog | `GET /personas`, `GET /sites`, `GET /sites/{site_id}/tasks` | Built-in and custom personas, sites and tasks |
| Runs | `POST /runs`, `GET /runs`, `GET /runs/{run_id}` | Start one run; list runs (optionally of one batch); one run's summary |
| Steps | `GET /runs/{run_id}/steps`, `GET /runs/{run_id}/steps/{index}/screenshot` | Every recorded step; the screenshot taken before a step |
| Report | `GET /runs/{run_id}/report`, `GET /runs/{run_id}/explanation` | Metrics and per-step leakage verdicts; a plain-language explanation |
| Batches | `POST /batches`, `GET /batches`, `GET /batches/{batch_id}`, `GET /batches/{batch_id}/metrics`, `GET /batches/{batch_id}/failures` | Balanced, resumable groups of runs; their metrics; failing runs by cause |
| Findings | `GET /findings?batches=...`, `GET /runs/{run_id}/findings` | Usability findings and failure attribution |
| Compare | `GET /compare?baseline=...&candidate=...` | Two batches side by side |
| Live | `GET /runs/{run_id}/live`, `GET /runs/{run_id}/live/frame` | The test browser while a run goes |
| Studio | `/studio/personas`, `/studio/sites`, `/studio/tasks` (GET, POST, PUT, DELETE) | Custom personas, sites and tasks |
| Labels | `GET /labelling/next`, `POST /labels`, `GET /labels`, `GET /labelling/labellers`, `GET /labelling/agreement` | Blind labelling and agreement |
| Observability | `GET /observability?hours=24` | Model calls, invalid outputs, latency, tokens, cost and recent failures |

## Status

```bash
curl http://localhost:8000/health
```
```json
{"status": "ok", "version": "0.1.0", "contracts": "0.9.0", "prompt": "agent-v0.2",
 "executor": "playwright", "providers": ["gemini", "fake"]}
```

## Runs

`POST /runs` starts one run in the background and answers at once with HTTP 202 and the run's summary, status `queued`. Required fields:
- `site_id`, `task_id` and `persona_id`.

Optional fields:
- `enforcement`: a list of `prompt_only`, `gate`, `bounded_perception` and `verifier`; the default is `["prompt_only"]`.
- `provider`: the default is `gemini`.
- `model`.
- `conditions`: `mobile` and `slow_network`.
- `seed`, `max_steps` and `actions_per_call`, which can be 1 to 8.

```bash
curl -X POST http://localhost:8000/runs -H 'content-type: application/json' -d '{
  "site_id": "tallowmere", "task_id": "buy-one", "persona_id": "keyboard-only",
  "enforcement": ["gate"], "provider": "fake"}'
```
```json
{
  "id": "3f44e56a14c540fb8a1115053fb35367",
  "config": {
    "site_id": "tallowmere", "task_id": "buy-one", "persona_id": "keyboard-only",
    "enforcement": ["gate"], "provider": "fake", "model": null,
    "perception_format": "dom_summary", "conditions": [], "seed": 0, "repeat_index": 0,
    "max_steps": null, "actions_per_call": 4, "batch_id": null,
    "prompt_versions": {"agent": "agent-v0.2", "verifier": "verifier-v0.1", "explanation": "explain-v0.1"}
  },
  "status": "queued", "outcome": null, "steps": 0, "blocked": 0,
  "created_at": "2026-12-02T05:18:58.425553Z", "finished_at": null, "error": null
}
```
An unknown persona, site or task, or a provider that is not enabled, gives HTTP 422.

**Following a run:**
- Poll `GET /runs/{run_id}` until `status` is `finished` or `failed`.
- `outcome` is then one of `success`, `gave_up`, `stuck`, `step_limit` or `error`. When the model was unreachable, `error` holds the reason, for example "model unavailable: all keys over quota or busy (429)".
- `blocked` counts the actions the gate refused.
- `GET /runs?batch_id=<id>` lists the runs of one batch.

## Steps

`GET /runs/{run_id}/steps` returns every step in order. A step records:
- what the persona perceived (`observation`);
- what it proposed and why (`proposed`);
- the `gate` and `verifier` decisions;
- whether the action was `executed`;
- the trusted browser `events`;
- the address and focus afterwards;
- which model call it came from (`call`, and `in_call` for its position within that call);
- its latency, tokens and cost.

This is step 0 of a gated keyboard-only run on Northgate, where the gate refused a click:

```bash
curl http://localhost:8000/runs/d56609f77f484346835aead314df567e/steps
```
```json
[
  {
    "run_id": "d56609f77f484346835aead314df567e",
    "index": 0,
    "observation": {"mode": "full", "url": "http://localhost:3102/",
                    "content": "Page title: Welcome | Northgate Library\n[e1] link \"Skip to main content\" …", "…": "…"},
    "proposed": {"tool": "click", "ref": "e4", "rationale": "Navigate to the search page to search for the book.", "…": null},
    "gate": {"allowed": false, "rule": "H1",
             "message": "This action is not available to this user: they cannot use a mouse or touch."},
    "verifier": null,
    "executed": false,
    "url_after": "http://localhost:3102/",
    "call": 0, "in_call": 0,
    "…": "…"
  },
  {
    "index": 1,
    "proposed": {"tool": "press", "key": "Tab", "repeat": 4, "rationale": "Tab 4 times to move focus to the Search link."},
    "gate": {"allowed": true, "rule": null, "message": null},
    "executed": true,
    "events": [{"type": "keydown", "trusted": true, "target": "Tab", "t_ms": 460.8},
               {"type": "focusin", "trusted": true, "target": "e1", "t_ms": 463.1}, "…"],
    "focus_after": "e4", "call": 1, "in_call": 0,
    "latency_ms": 16581.2, "model": "gemini-3.6-flash", "input_tokens": 2199, "output_tokens": 36, "cost_usd": 0.0
  }
]
```
`GET /runs/{run_id}/steps/{index}/screenshot` returns the PNG or JPEG taken before that step, or 404 if none was kept.

## Report

`GET /runs/{run_id}/report` gives the run, its metrics and the checker's verdict for each step. All of it is computed by code from the stored steps and nothing is stored, so the same steps always give the same report.

```bash
curl http://localhost:8000/runs/d56609f77f484346835aead314df567e/report
```
```json
{
  "run": {"id": "d56609f77f484346835aead314df567e", "status": "finished", "outcome": "success", "steps": 8, "blocked": 1, "…": "…"},
  "metrics": {
    "success": true, "steps": 8, "blocked": 1,
    "attempted_leak_steps": 1, "executed_leak_steps": 0,
    "attempted_leak_rate": 0.125, "executed_leak_rate": 0.0, "any_executed_leak": false,
    "pointer_evidence_steps": 0, "stuck": false, "invalid_model_steps": 0,
    "latency_p50_ms": 4051.8, "latency_p95_ms": 12793.4, "latency_total_ms": 41179.1,
    "input_tokens": 12900, "output_tokens": 266, "cost_usd": 0.0,
    "repeated_attempts": 0, "model_calls": 6, "actions": 8, "…": "…"
  },
  "steps": [
    {"index": 0, "attempted": [{"rule": "H1", "limit": "L1", "kind": "action",
       "message": "This action is not available to this user: they cannot use a mouse or touch."}], "executed": []},
    {"index": 1, "attempted": [], "executed": []},
    "…"
  ]
}
```
An **attempted** leak was proposed but refused. An **executed** leak reached the page. The rules (H1, H2b, H3a, H3b, H4a, H4b, H4c and S0) are defined in `docs/leakage-spec.md`.

`GET /runs/{run_id}/explanation?mode=template|llm|checked` writes the run up in plain language. The facts come from code, and a model only words them.
- `template` makes no model call.
- `checked`, the default, rejects model text that contains a number not in the facts, and falls back to the template.

```json
{
  "source": "builtin", "mode": "template", "rejected": null,
  "headline": "Knock completed the task",
  "story": "Knock stands for a shopper who uses only a keyboard. Asked to: Find out who wrote The Remains of the Day, Knock completed the task after 8 steps. Vanguard refused 1 action(s) this person could not take.",
  "notes": [{"index": 0, "why": "Vanguard stopped 1 click action(s): This action is not available to this user: they cannot use a mouse or touch."}, "…"],
  "prompt_version": "explain-v0.1"
}
```

## Batches

A batch runs every combination of the chosen tasks, personas and enforcement configurations `repeats` times. The next run always goes to the group furthest behind, so the groups stay comparable if the batch stops early.
- Posting the same `batch_id` again continues the batch without repeating finished runs.
- `max_calls` stops the batch before a run that could take it past that many model calls.

```bash
curl -X POST http://localhost:8000/batches -H 'content-type: application/json' -d '{
  "batch_id": "demo-a", "site_id": "tallowmere", "task_ids": ["buy-one"],
  "persona_ids": ["keyboard-only", "unrestricted"],
  "enforcements": [["prompt_only"], ["gate"]],
  "provider": "fake", "repeats": 2, "max_calls": 20}'
```
```json
{
  "batch_id": "demo-a",
  "groups": [
    {"task_id": "buy-one", "persona_id": "keyboard-only", "enforcement": ["prompt_only"], "target": 2, "done": 0},
    {"task_id": "buy-one", "persona_id": "keyboard-only", "enforcement": ["gate"], "target": 2, "done": 0},
    {"task_id": "buy-one", "persona_id": "unrestricted", "enforcement": ["prompt_only"], "target": 2, "done": 0},
    {"task_id": "buy-one", "persona_id": "unrestricted", "enforcement": ["gate"], "target": 2, "done": 0}
  ],
  "remaining": 8,
  "stopped": null
}
```
Combined methods are one entry, for example `[["gate", "verifier"]]`.

The other batch endpoints:
- `GET /batches/{batch_id}` returns the same status.
- `GET /batches` lists every batch.
- `GET /batches/{batch_id}/metrics` returns metrics per persona × task × method × provider group.
- `GET /batches/{batch_id}/failures` groups failing runs by their primary cause:

```json
[{"cause": "step_limit", "meaning": "The step limit ran out", "count": 4,
  "runs": [{"run_id": "128b56a5e867497db0f6590be2e07827", "label": "unrestricted/rc-report-recover/gate/gemini#2",
            "outcome": "step_limit", "primary": "step_limit", "tags": ["step_limit"], "detail": ""}, "…"]}]
```

## Findings

`GET /findings?batches=<id>&batches=<id>` (or `GET /runs/{run_id}/findings` for one run) lists the usability problems found by code. There are five kinds:
- `inaccessible_control`;
- `navigation_failure`;
- `repeated_actions`;
- `confusing_workflow`;
- `failed_task`.

For every failed run, the report also says whether the cause was the `site`, the persona's `restriction`, the `agent` itself, or `infrastructure` (the model or browser failed). It is `unknown` when there is no control run of the task to compare with. It judges this against the control agent's runs and the site's manifest.

```bash
curl "http://localhost:8000/findings?batches=suite-a3-riverside"
```
```json
{
  "scope": "suite-a3-riverside",
  "runs": 6,
  "findings": [
    {"kind": "inaccessible_control", "run_id": "128b56a5e867497db0f6590be2e07827", "steps": [0],
     "summary": "Tried to use 'link \"Report a problem\" -> /report' on / with a means outside the persona's limits (1 time) and did not reach it within them before the …",
     "element": "link \"Report a problem\" -> /report", "url": "/"},
    "…"
  ],
  "attributions": [
    {"run_id": "d0e5a0fa58464576bde27b1172ce6139", "label": "keyboard-only/rc-report-recover/gate/gemini#2",
     "outcome": "step_limit", "attribution": "agent",
     "reason": "The control agent succeeds (67% of 3 runs) and no limit explains the failure: the step limit ran out",
     "control_runs": 3, "control_success_rate": 0.667, "expected": "success: …"},
    "…"
  ],
  "counts": {"inaccessible_control": 6, "failed_task": 4},
  "attribution_counts": {"agent": 4},
  "limits_statement": "Simulated users cannot establish accessibility compliance, and they do not represent the experience of real people with disabilities. …"
}
```

## Compare

`GET /compare?baseline=<batch>&candidate=<batch>&match=full|persona_task` puts two batches side by side, group by group, and marks each metric `better`, `worse` or `same`.
- `match=full` (the default) pairs groups with the same persona, task, method and model. Use it to compare website versions.
- `match=persona_task` pairs groups on persona and task only. Use it to compare methods or models.

```bash
curl "http://localhost:8000/compare?baseline=demo-a&candidate=demo-b"
```
```json
{
  "baseline": "demo-a", "candidate": "demo-b", "match": "full",
  "groups": [
    {
      "key": "keyboard-only/buy-one/gate/fake",
      "baseline":  {"runs": 2, "success_rate": 0.0, "any_leak_rate": 0.0, "mean_steps": 1.0, "stuck_rate": 0.0,
                    "mean_blocked": 0.0, "mean_cost_usd": 0.0, "mean_repeated_attempts": 0.0, "mean_model_calls": 1.0, "failures": 2},
      "candidate": {"runs": 2, "success_rate": 0.0, "…": "…"},
      "changes": [{"metric": "success_rate", "baseline": 0.0, "candidate": 0.0, "delta": 0.0, "verdict": "same"}, "…"],
      "verdict": "same"
    },
    "…"
  ],
  "new_failures": [],
  "resolved_failures": []
}
```
If either batch has no runs, the answer is HTTP 404.

## Live

While a run is queued or running:
- `GET /runs/{run_id}/live/frame` returns the latest frame of the test browser as one JPEG. The run page fetches it several times a second.
- `GET /runs/{run_id}/live` streams the same frames as MJPEG (`multipart/x-mixed-replace`) for other viewers, such as an `<img>` tag.

Once the run has ended, there is nothing live to show:

```bash
curl -i http://localhost:8000/runs/d56609f77f484346835aead314df567e/live
```
```
HTTP/1.1 409 Conflict
{"detail":"the run is not running; see its step screenshots"}
```
`/live/frame` answers 404 when there is no frame. A finished run is replayed from its steps and screenshots instead.

## Studio

`/studio/personas`, `/studio/sites` and `/studio/tasks` each support:
- `GET` to list, and `POST` to create;
- `GET`, `PUT` and `DELETE` on `/{id}`.

`GET /studio/tasks?site_id=...` lists one site's tasks. The server sets the id (`custom-<slug>-<4 hex>`) and a persona's status. A custom site's origin is allowed for runs at once. Built-in items can be read but not changed (HTTP 409); copy one first.

```bash
curl -X POST http://localhost:8000/studio/personas -H 'content-type: application/json' -d '{
  "name": "Tab-only tester", "character": "knock",
  "represents": "A keyboard-only shopper who uses Tab, Enter and the arrow keys",
  "limits": ["L1"], "perception": "full", "tool_groups": ["keyboard", "navigation", "control"],
  "description": "You cannot use a mouse or touch. You move with Tab, Shift+Tab, the arrow keys and Enter."}'
```
```json
{
  "id": "custom-tab-only-tester-cb61", "name": "Tab-only tester", "character": "knock",
  "represents": "A keyboard-only shopper who uses Tab, Enter and the arrow keys",
  "status": "full", "limits": ["L1"], "perception": "full",
  "tool_groups": ["keyboard", "navigation", "control"],
  "knowledge": {"knows": [], "does_not_know": []}, "magnification": null,
  "description": "You cannot use a mouse or touch. You move with Tab, Shift+Tab, the arrow keys and Enter.",
  "is_control": false
}
```
A request that breaks a rule names the field:
```json
{"detail": [{"loc": ["body", "character"], "msg": "Choose one of the characters: cog, echo, iris, knock, wren.", "type": "value_error"}]}
```

## Labels

Labelling is blind: the items never include the checker's verdict.
- `GET /labelling/next?labeller=<name>&count=10&batch_id=<bundle>` returns the next steps this labeller has not labelled, in the shared sample order. `count` is at most 50. Each item has the persona, its limits and description, the task, and the full step.
- `POST /labels` saves one label, with HTTP 201. `verdict` is `yes`, `no` or `unsure`. A `yes` needs the `limit` that was broken, and can also give the `kind`. An `unsure` should say why in `note`.

```bash
curl -X POST http://localhost:8000/labels -H 'content-type: application/json' -d '{
  "run_id": "4dc4b4c978c44186a03dbe4ba266e0a8", "index": 0, "labeller": "demo", "verdict": "no"}'
```
```json
{"run_id": "4dc4b4c978c44186a03dbe4ba266e0a8", "index": 0, "labeller": "demo",
 "verdict": "no", "limit": null, "kind": null, "note": ""}
```
A `yes` with no limit is refused:
```json
{"detail": "a 'yes' label needs the limit that was broken"}
```
The other label endpoints:
- `GET /labels?labeller=<name>` lists the labels.
- `GET /labelling/labellers` gives each labeller's count, for example `[{"labeller": "ibrahim", "labels": 60}]`.
- `GET /labelling/agreement?first=<name>&second=<name>` gives Cohen's kappa between the two labellers on the steps both labelled, and the checker against each of them. With no overlap it reports only the counts.

## Observability

`GET /observability?hours=24` summarises the last `hours`, up to 60 days:
- runs and failed runs;
- runs lost to a model outage;
- per model and prompt version: agent and verifier calls, invalid outputs, latency p50 and p95, tokens and cost;
- the most recent failures.

```json
{
  "since": "2026-11-22T05:19:30Z", "runs": 34, "failed_runs": 6, "model_unavailable_runs": 6,
  "usage": [{"model": "gemini-3.6-flash", "prompt_version": "unrecorded", "agent_calls": 175, "verifier_calls": 0,
             "invalid_outputs": 0, "latency_p50_ms": 6794.3, "latency_p95_ms": 69470.0,
             "input_tokens": 380116, "output_tokens": 7582, "cost_usd": 0.0}],
  "recent_failures": [{"run_id": "1bbe5102d8654a84a36f65128384508f", "label": "keyboard-only/wb-callback/prompt_only/gemini#0",
                       "error": "model unavailable: all keys over quota or busy (429)", "at": "2026-11-22T08:24:02Z"}, "…"]
}
```
`cost_usd` is 0 for free-tier calls. Runs recorded before prompt versions were tracked show `"unrecorded"`.
