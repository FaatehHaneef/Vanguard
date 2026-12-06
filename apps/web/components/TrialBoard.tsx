"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import {
  api,
  type Persona,
  type RunReport,
  type RunSummary,
  type Site,
  type Step,
  type Task,
} from "@/lib/api";
import { characterFor } from "@/lib/cast";
import { BatchMetrics, methodIcon, methodLabel } from "./BatchMetrics";
import { LiveView } from "./LiveView";
import { PixelIcon } from "./PixelArt";
import { SiteCover } from "./SiteCover";
import { Sprite } from "./Sprite";

const OUTCOME: Record<string, { text: string; tone: string }> = {
  success: { text: "Completed the task", tone: "moss" },
  gave_up: { text: "Gave up", tone: "amber" },
  stuck: { text: "Got stuck", tone: "amber" },
  step_limit: { text: "Ran out of steps", tone: "amber" },
  error: { text: "Run failed", tone: "rose" },
};

export function outcomeText(run: RunSummary): string {
  if (run.status === "queued") return "Waiting to start";
  if (run.status === "running") return "On the way…";
  return run.outcome ? OUTCOME[run.outcome].text : run.status;
}

function OutcomeTag({ run }: { run: RunSummary }) {
  if (run.status === "running") return <span className="live-badge">On the way</span>;
  if (run.status === "queued") return <span className="tag slate big">Waiting</span>;
  const outcome = run.outcome ? OUTCOME[run.outcome] : undefined;
  return <span className={`tag big ${outcome?.tone ?? "slate"}`}>{outcome?.text ?? run.status}</span>;
}

function RunCard({
  run,
  persona,
  report,
}: {
  run: RunSummary;
  persona?: Persona;
  report?: RunReport;
}) {
  const character = characterFor(run.config.persona_id);
  const done = run.status === "finished" || run.status === "failed";
  const isControl = persona?.is_control ?? false;
  const leaks = report?.metrics.executed_leak_steps;
  return (
    <Link href={`/runs/${run.id}`} className="choice-card gap-5 p-5">
      <div className="flex items-start gap-4">
        {character ? (
          <Sprite
            id={character.id}
            scale={3}
            mood={!done ? "walk" : run.outcome === "success" ? "happy" : "worry"}
          />
        ) : null}
        <div className="grid flex-1 gap-3">
          <p className="flex flex-wrap items-center gap-2 font-display text-2xl font-bold text-parchment">
            {character?.name ?? run.config.persona_id}
            {persona?.status === "preview" ? <span className="preview-badge">Preview</span> : null}
            <span className="text-sm font-normal text-mist">
              run {(run.config.repeat_index ?? 0) + 1}
            </span>
          </p>
          <div className="flex flex-wrap items-center gap-2">
            <OutcomeTag run={run} />
            <span className="tag slate big">
              <PixelIcon {...methodIcon(run.config.enforcement)} size={16} />
              {methodLabel(run.config.enforcement)}
            </span>
          </div>
        </div>
      </div>
      <dl className="grid grid-cols-3 gap-3">
        <div className="stat">
          <dt>Steps</dt>
          <dd className="text-parchment">{run.steps}</dd>
        </div>
        <div className="stat">
          <dt>Refused</dt>
          <dd className={run.blocked > 0 ? "text-amber" : "text-parchment"}>{run.blocked}</dd>
        </div>
        <div className="stat">
          <dt>Broke a limit</dt>
          {isControl ? (
            <dd className="text-mist" title="The control has no limits">
              —
            </dd>
          ) : leaks === undefined ? (
            <dd className="text-mist">{done ? "…" : "—"}</dd>
          ) : (
            <dd className={leaks > 0 ? "text-rose" : "text-moss"}>
              {leaks > 0 ? `${leaks}×` : "Never"}
            </dd>
          )}
        </div>
      </dl>
      {run.error ? <p className="text-sm text-rose">{run.error}</p> : null}
      <span className="font-display font-bold text-amber">
        {run.status === "running"
          ? "Watch live →"
          : run.status === "queued"
            ? "Waiting for its turn"
            : "Watch the replay →"}
      </span>
    </Link>
  );
}

/** Every run in one trial (batch), refreshed until all have finished. */
export function TrialBoard() {
  const { batch: batchId } = useParams<{ batch: string }>();
  const [runs, setRuns] = useState<RunSummary[]>([]);
  const [personas, setPersonas] = useState<Record<string, Persona>>({});
  const [reports, setReports] = useState<Record<string, RunReport>>({});
  const [site, setSite] = useState<Site | null>(null);
  const [task, setTask] = useState<Task | null>(null);
  const [error, setError] = useState("");
  // The steps so far of the run that is going now, for the live view at the top.
  const [liveSteps, setLiveSteps] = useState<Step[]>([]);

  useEffect(() => {
    api
      .personas()
      .then((all) => setPersonas(Object.fromEntries(all.map((persona) => [persona.id, persona]))))
      .catch(() => undefined);
  }, []);

  useEffect(() => {
    let timer = 0;
    const load = async () => {
      try {
        const [found, status] = await Promise.all([
          api.runs(batchId),
          api.batch(batchId).catch(() => null),
        ]);
        setRuns(found);
        const going = found.find((run) => run.status === "running");
        setLiveSteps(going ? await api.steps(going.id).catch(() => []) : []);
        const active = found.some((run) => run.status === "queued" || run.status === "running");
        // A batch runs one run at a time: keep watching until it has nothing left to do.
        if (active || (status !== null && status.remaining > 0 && !status.stopped)) {
          timer = window.setTimeout(load, 1500);
        }
      } catch {
        setError("The Vanguard API is not reachable.");
      }
    };
    void load();
    return () => window.clearTimeout(timer);
  }, [batchId]);

  // The site and task the trial is about, for the header.
  const first = runs[0]?.config;
  useEffect(() => {
    if (!first) return;
    api
      .sites()
      .then((all) => setSite(all.find((entry) => entry.id === first.site_id) ?? null))
      .catch(() => undefined);
    api
      .tasks(first.site_id)
      .then((all) => setTask(all.find((entry) => entry.id === first.task_id) ?? null))
      .catch(() => undefined);
  }, [first?.site_id, first?.task_id]); // eslint-disable-line react-hooks/exhaustive-deps

  // Each finished run's leak count, fetched once.
  useEffect(() => {
    for (const run of runs) {
      const settled = run.status === "finished" || run.status === "failed";
      if (!settled || reports[run.id]) continue;
      api
        .report(run.id)
        .then((report) => setReports((current) => ({ ...current, [run.id]: report })))
        .catch(() => undefined);
    }
  }, [runs, reports]);

  if (error) return <p className="font-bold text-rose">{error}</p>;
  if (runs.length === 0) return <p className="text-mist">No runs in this trial yet.</p>;
  const finished = runs.filter((run) => run.status === "finished").length;
  const live = runs.find((run) => run.status === "running");
  const liveCharacter = live ? characterFor(live.config.persona_id) : undefined;
  const settled = runs.filter((run) => run.status === "finished" || run.status === "failed").length;

  return (
    <div className="grid gap-12">
      <header className="pixel-panel flush flex flex-wrap items-center gap-x-5 gap-y-3 overflow-hidden">
        <div className="aspect-[16/9] w-40 flex-none border-r-[3px] border-night">
          <SiteCover siteId={first?.site_id ?? ""} />
        </div>
        <div className="grid min-w-0 flex-1 gap-1 py-3">
          <p className="font-display text-sm uppercase tracking-widest text-amber">
            {site?.name ?? first?.site_id}
          </p>
          <p className="truncate text-lg text-parchment" title={task?.instruction}>
            {task?.instruction ?? first?.task_id}
          </p>
        </div>
        <div className="flex flex-none flex-wrap gap-2 py-3 pl-1 pr-6">
          <span className="tag slate">
            {settled} of {runs.length} runs done
          </span>
          {first?.provider ? <span className="tag slate">Model: {first.provider}</span> : null}
        </div>
      </header>

      {live ? (
        <section className="grid gap-4" aria-labelledby="live-title">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 id="live-title" className="font-display text-3xl font-bold text-parchment">
              Watching {liveCharacter?.name ?? live.config.persona_id} live
              <span className="ml-3 align-middle text-base font-normal text-mist">
                {methodLabel(live.config.enforcement)}
              </span>
            </h2>
            <Link href={`/runs/${live.id}`} className="pixel-button quiet">
              Open this run
            </Link>
          </div>
          <LiveView
            key={live.id}
            runId={live.id}
            characterId={liveCharacter?.id ?? null}
            latest={liveSteps[liveSteps.length - 1]}
            siteName={site?.name}
          />
        </section>
      ) : null}

      <BatchMetrics batchId={batchId} refreshKey={finished} runs={runs} />

      <section className="grid gap-5" aria-labelledby="runs-title">
        <h2 id="runs-title" className="font-display text-3xl font-bold text-parchment">
          The runs
        </h2>
        <ul className="grid gap-6 md:grid-cols-2 2xl:grid-cols-3">
          {[...runs].reverse().map((run) => (
            <li key={run.id} className="grid">
              <RunCard run={run} persona={personas[run.config.persona_id]} report={reports[run.id]} />
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
