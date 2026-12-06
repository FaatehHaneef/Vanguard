"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import {
  api,
  type Action,
  type Explanation,
  type FindingsReport,
  type Persona,
  type RunReport,
  type RunSummary,
  type Step,
} from "@/lib/api";
import { pagePath } from "@/lib/address";
import { castFor, characterFor } from "@/lib/cast";
import { FindingsPanel } from "./FindingsPanel";
import { LiveView } from "./LiveView";
import { Sprite } from "./Sprite";
import { TraceReplay } from "./TraceReplay";
import { outcomeText } from "./TrialBoard";

function describe(action: Action): string {
  const args = Object.entries(action)
    .filter(
      ([key, value]) => key !== "tool" && key !== "rationale" && value != null,
    )
    .map(([key, value]) => `${key}=${JSON.stringify(value)}`);
  return `${action.tool}(${args.join(", ")})`;
}

function percent(value: number): string {
  return `${Math.round(value * 100)}%`;
}

function limits(list: { limit: string | null; rule: string }[]): string {
  return list.map((v) => v.limit ?? v.rule).join(", ");
}

/** Numbers for a finished run. All of them are computed by the backend's code. */
function Metrics({ report, isControl }: { report: RunReport; isControl: boolean }) {
  const m = report.metrics;
  // The control has no limits; what the checker counts for it is a reference rate.
  const leaks = (count: number, rate: number) =>
    isControl ? "— (no limits)" : `${count} (${percent(rate)})`;
  const tiles: [string, string][] = [
    ["Steps", String(m.steps)],
    ["Refused by the gate", String(m.blocked)],
    [
      "Tried to break a limit",
      leaks(m.attempted_leak_steps, m.attempted_leak_rate),
    ],
    [
      "Broke a limit",
      leaks(m.executed_leak_steps, m.executed_leak_rate),
    ],
    ["Real pointer input seen", String(m.pointer_evidence_steps)],
    [
      "Step time p50 / p95",
      `${Math.round(m.latency_p50_ms)} / ${Math.round(m.latency_p95_ms)} ms`,
    ],
    ["Tokens in / out", `${m.input_tokens} / ${m.output_tokens}`],
    ["Cost", `$${m.cost_usd.toFixed(4)}`],
  ];
  return (
    <section className="pixel-panel grid gap-3" aria-labelledby="metrics-title">
      <h2
        id="metrics-title"
        className="font-display text-xl font-bold text-amber"
      >
        What the checker found
      </h2>
      <dl className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {tiles.map(([label, value]) => (
          <div key={label} className="grid gap-1">
            <dt className="text-sm text-mist">{label}</dt>
            <dd className="font-display text-lg text-parchment">{value}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

/** One run, step by step: what the persona perceived, proposed, and what the gate decided. */
export function RunFeed() {
  const { id: runId } = useParams<{ id: string }>();
  const [run, setRun] = useState<RunSummary | null>(null);
  const [steps, setSteps] = useState<Step[]>([]);
  const [persona, setPersona] = useState<Persona | null>(null);
  const [open, setOpen] = useState<number | null>(null);
  const [report, setReport] = useState<RunReport | null>(null);
  const [story, setStory] = useState<Explanation | null>(null);
  // The template is the default: people rated the AI-written text often wrong.
  const [storyMode, setStoryMode] = useState<"template" | "checked">("template");
  const [storyLoaded, setStoryLoaded] = useState<string | null>(null);
  const [found, setFound] = useState<FindingsReport | null>(null);
  const [siteName, setSiteName] = useState<string | undefined>(undefined);
  const [error, setError] = useState("");

  useEffect(() => {
    let timer = 0;
    const load = async () => {
      try {
        const [summary, found] = await Promise.all([
          api.run(runId),
          api.steps(runId),
        ]);
        setRun(summary);
        setSteps(found);
        if (summary.status === "queued" || summary.status === "running") {
          timer = window.setTimeout(load, 1000);
        }
      } catch {
        setError("This run could not be loaded.");
      }
    };
    void load();
    return () => window.clearTimeout(timer);
  }, [runId]);

  const finished = run?.status === "finished" || run?.status === "failed";
  useEffect(() => {
    if (!finished) return;
    api
      .report(runId)
      .then(setReport)
      .catch(() => undefined);
    api
      .runFindings(runId)
      .then(setFound)
      .catch(() => undefined);
  }, [finished, runId]);

  useEffect(() => {
    if (!finished) return;
    let current = true;
    api
      .explanation(runId, storyMode)
      .then((result) => {
        if (!current) return;
        setStory(result);
        setStoryLoaded(storyMode);
      })
      .catch(() => undefined);
    return () => {
      current = false;
    };
  }, [finished, runId, storyMode]);

  const siteId = run?.config.site_id;
  useEffect(() => {
    if (!siteId) return;
    api
      .sites()
      .then((all) => setSiteName(all.find((entry) => entry.id === siteId)?.name))
      .catch(() => undefined);
  }, [siteId]);

  useEffect(() => {
    if (!run) return;
    api
      .personas()
      .then((all) =>
        setPersona(
          all.find((entry) => entry.id === run.config.persona_id) ?? null,
        ),
      )
      .catch(() => undefined);
  }, [run]);

  if (error) return <p className="font-bold text-rose">{error}</p>;
  if (!run) return <p className="text-mist">Loading…</p>;

  const character = persona
    ? castFor(persona)
    : characterFor(run.config.persona_id);
  const done = run.status === "finished" || run.status === "failed";
  const storyLoading = storyLoaded !== storyMode;
  const latest = [...steps]
    .reverse()
    .find((step) => step.observation.screenshot_path);
  const verdicts = new Map(
    report?.steps.map((entry) => [entry.index, entry]) ?? [],
  );

  return (
    <div className="grid gap-6">
      <header className="pixel-panel lit flex flex-wrap items-center gap-6">
        {character ? (
          <Sprite
            id={character.id}
            scale={5}
            mood={
              !done ? "walk" : run.outcome === "success" ? "happy" : "worry"
            }
          />
        ) : null}
        <div className="grid gap-1">
          <p className="font-display text-3xl font-bold text-parchment">
            {character?.name ?? run.config.persona_id}
            {persona?.status === "preview" ? (
              <span className="preview-badge ml-3 align-middle">Preview</span>
            ) : null}
          </p>
          <p className="text-xl text-parchment">{outcomeText(run)}</p>
          <p className="text-mist">
            {run.config.task_id} on {run.config.site_id} ·{" "}
            {run.config.enforcement.join(" + ")} · {run.steps} {run.steps === 1 ? "step" : "steps"} ·{" "}
            {run.blocked} refused
          </p>
          {run.error ? (
            <p className="font-bold text-rose">{run.error}</p>
          ) : null}
          {persona?.status === "preview" ? (
            <p className="text-sm text-mist">
              Preview persona: limits were only described to the model. These
              results are not validated.
            </p>
          ) : null}
        </div>
      </header>

      {!done ? (
        <LiveView
          runId={run.id}
          characterId={character?.id ?? null}
          latest={steps[steps.length - 1] ?? latest}
          siteName={siteName}
        />
      ) : (
        <TraceReplay
          runId={run.id}
          steps={steps}
          report={report}
          isControl={persona?.is_control ?? false}
        />
      )}

      {story ? (
        <section
          className="pixel-panel grid gap-2"
          aria-labelledby="story-title"
        >
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2
              id="story-title"
              className="font-display text-xl font-bold text-amber"
            >
              {story.headline}
            </h2>
            <fieldset className="flex flex-wrap gap-2">
              <legend className="sr-only">Explanation written by</legend>
              {(
                [
                  ["template", "Template"],
                  ["checked", "AI-written"],
                ] as const
              ).map(([mode, label]) => (
                <label key={mode} className="chip">
                  <input
                    type="radio"
                    name="story-mode"
                    className="sr-only"
                    checked={storyMode === mode}
                    onChange={() => setStoryMode(mode)}
                  />
                  {label}
                </label>
              ))}
            </fieldset>
          </div>
          <p className="text-parchment">{story.story}</p>
          {story.notes.length > 0 ? (
            <ul className="grid list-disc gap-1 pl-5 text-sm text-parchment">
              {story.notes.map((note) => (
                <li key={note.index}>{note.why}</li>
              ))}
            </ul>
          ) : null}
          <p className="text-xs text-mist" aria-live="polite">
            {storyLoading
              ? "Writing…"
              : story.source === "ai"
                ? "Written by AI from facts computed by code; its numbers were checked, but people often found its meaning wrong. The template is the default."
                : "Written from a template, from facts computed by code."}
            {!storyLoading && story.rejected
              ? ` (AI text not used: ${story.rejected})`
              : ""}
          </p>
        </section>
      ) : null}

      {found ? <FindingsPanel report={found} /> : null}

      {report ? <Metrics report={report} isControl={persona?.is_control ?? false} /> : null}

      <ol className="grid gap-2" aria-live="polite">
        {steps.map((step) => {
          const refused = !step.gate.allowed;
          const verdict = verdicts.get(step.index);
          return (
            <li
              key={step.index}
              className={`pixel-panel p-3 ${refused ? "step-refused" : ""}`}
            >
              <button
                type="button"
                className="flex w-full flex-wrap items-baseline gap-x-3 text-left"
                aria-expanded={open === step.index}
                onClick={() => setOpen(open === step.index ? null : step.index)}
              >
                <span className="font-display text-amber">
                  {step.index + 1}
                </span>
                <code className="text-parchment">
                  {step.proposed
                    ? describe(step.proposed)
                    : "(no valid action)"}
                </code>
                <span className={refused ? "font-bold text-rose" : "text-moss"}>
                  {refused
                    ? `Refused ${step.gate.rule ?? ""}`
                    : step.executed
                      ? "Done"
                      : "Ended"}
                </span>
                {verdict && verdict.executed.length > 0 ? (
                  <span className="leak-badge executed">
                    Broke {limits(verdict.executed)}
                  </span>
                ) : verdict && verdict.attempted.length > 0 ? (
                  <span className="leak-badge attempted">
                    Tried {limits(verdict.attempted)}
                  </span>
                ) : null}
              </button>
              {step.proposed?.rationale ? (
                <p className="mt-1 text-sm italic text-mist">
                  &ldquo;{step.proposed.rationale}&rdquo;
                </p>
              ) : null}
              {refused && step.gate.message ? (
                <p className="mt-1 text-sm text-rose">{step.gate.message}</p>
              ) : null}
              {open === step.index ? (
                <div className="mt-3 grid gap-2 text-sm">
                  <p className="text-mist">
                    Perceived at {pagePath(step.observation.url)}:
                  </p>
                  <pre className="max-h-64 overflow-auto whitespace-pre-wrap rounded bg-night p-2 text-parchment">
                    {step.observation.content}
                  </pre>
                  <p className="text-mist">
                    Input events:{" "}
                    {step.events.map((event) => event.type).join(", ") ||
                      "none"}{" "}
                    · {Math.round(step.latency_ms)} ms
                  </p>
                </div>
              ) : null}
            </li>
          );
        })}
      </ol>
    </div>
  );
}
