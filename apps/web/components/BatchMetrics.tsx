"use client";

import { useEffect, useState } from "react";
import { api, type BatchStatus, type GroupMetrics, type Persona, type RunSummary } from "@/lib/api";
import { ICONS } from "@/lib/art/icons";
import { characterFor } from "@/lib/cast";
import { PixelIcon } from "./PixelArt";
import { Sprite } from "./Sprite";

const METHOD_LABEL: Record<string, string> = {
  prompt_only: "Prompt only",
  gate: "Gate",
  bounded_perception: "Bounded perception",
  verifier: "Verifier",
};

const METHOD_ICON: Record<string, string> = {
  prompt_only: "prompt_only",
  gate: "gate",
  bounded_perception: "bounded",
  verifier: "verifier",
};

/** "gate+verifier" or ["gate", "verifier"] as words. */
export function methodLabel(methods: string | readonly string[]): string {
  const list = typeof methods === "string" ? methods.split("+") : methods;
  return list.map((method) => METHOD_LABEL[method] ?? method).join(" + ");
}

export function methodIcon(methods: string | readonly string[]) {
  const list = typeof methods === "string" ? methods.split("+") : methods;
  return ICONS[METHOD_ICON[list[list.length - 1]] ?? "prompt_only"];
}

function pct(value: number): string {
  return `${Math.round(value * 100)}%`;
}

function seconds(ms: number): string {
  return `${(ms / 1000).toFixed(1)} s`;
}

/** A group key is persona/task/enforcement/provider. */
function parseKey(key: string) {
  const [persona = key, task = "", enforcement = "", provider = ""] = key.split("/");
  return { persona, task, enforcement, provider };
}

/** One method planned for one persona, with its numbers once a run has finished. */
type Slot = { enforcement: string; group?: GroupMetrics; why?: string };

function Stat({ label, value, tone }: { label: string; value: string; tone: string }) {
  return (
    <div className="stat">
      <dt>{label}</dt>
      <dd className={tone}>{value}</dd>
    </div>
  );
}

function MethodCard({ slot, isControl }: { slot: Slot; isControl: boolean }) {
  const { group } = slot;
  return (
    <article className="pixel-panel grid content-start gap-4">
      <header className="flex flex-wrap items-center gap-3">
        <span className="flex h-8 items-center">
          <PixelIcon {...methodIcon(slot.enforcement)} size={26} />
        </span>
        <h4 className="font-display text-2xl font-bold text-parchment">
          {methodLabel(slot.enforcement)}
        </h4>
        {group ? (
          <span className="tag slate">
            {group.runs} {group.runs === 1 ? "run" : "runs"}
          </span>
        ) : null}
      </header>
      {group ? (
        <dl className="grid grid-cols-3 gap-3">
          <Stat
            label="Task done"
            value={pct(group.success_rate)}
            tone={
              group.success_rate >= 1
                ? "text-moss"
                : group.success_rate > 0
                  ? "text-amber"
                  : "text-rose"
            }
          />
          <Stat
            label="Broke a limit"
            value={isControl ? "—" : pct(group.any_leak_rate)}
            tone={isControl ? "text-mist" : group.any_leak_rate > 0 ? "text-rose" : "text-moss"}
          />
          <Stat
            label="Refused"
            value={group.mean_blocked.toFixed(1)}
            tone={group.mean_blocked > 0 ? "text-amber" : "text-parchment"}
          />
        </dl>
      ) : (
        <div className="stat">
          <dt>No finished run</dt>
          <dd className="note !text-sm">{slot.why}</dd>
        </div>
      )}
    </article>
  );
}

/** Why a planned method has no numbers yet, from its runs. */
function whyMissing(runs: RunSummary[]): string {
  if (runs.some((run) => run.status === "running")) return "Still running.";
  const failed = runs.find((run) => run.status === "failed");
  if (failed?.error?.includes("429")) return "The run stopped: the model's rate limit was reached.";
  if (failed?.error?.startsWith("model unavailable")) return "The run stopped: the model was unavailable.";
  if (failed) return "The run stopped with an error. Open it below for details.";
  return "Not started yet.";
}

/**
 * The comparison for one trial: for each persona, its methods side by side.
 * Every number comes from the backend's checker and metrics code.
 */
export function BatchMetrics({
  batchId,
  refreshKey,
  runs = [],
}: {
  batchId: string;
  refreshKey: number;
  runs?: RunSummary[];
}) {
  const [groups, setGroups] = useState<GroupMetrics[]>([]);
  const [plan, setPlan] = useState<BatchStatus | null>(null);
  const [personas, setPersonas] = useState<Record<string, Persona>>({});

  useEffect(() => {
    api
      .personas()
      .then((all) => setPersonas(Object.fromEntries(all.map((persona) => [persona.id, persona]))))
      .catch(() => undefined);
  }, []);

  useEffect(() => {
    let live = true;
    api.batchMetrics(batchId).then(
      (found) => live && setGroups(found),
      () => undefined,
    );
    api.batch(batchId).then(
      (found) => live && setPlan(found),
      () => undefined,
    );
    return () => {
      live = false;
    };
  }, [batchId, refreshKey]);

  // Persona/task -> one slot per planned method (or per measured group, without a plan).
  const rows = new Map<string, Slot[]>();
  const add = (key: string, slot: Slot) => rows.set(key, [...(rows.get(key) ?? []), slot]);
  if (plan) {
    for (const planned of plan.groups) {
      const enforcement = planned.enforcement.join("+");
      const group = groups.find((entry) => {
        const parts = parseKey(entry.key);
        return (
          parts.persona === planned.persona_id &&
          parts.task === planned.task_id &&
          parts.enforcement === enforcement
        );
      });
      const mine = runs.filter(
        (run) =>
          run.config.persona_id === planned.persona_id &&
          run.config.task_id === planned.task_id &&
          run.config.enforcement.join("+") === enforcement,
      );
      add(`${planned.persona_id}/${planned.task_id}`, {
        enforcement,
        group,
        why: group ? undefined : whyMissing(mine),
      });
    }
  } else {
    for (const group of groups) {
      const { persona, task, enforcement } = parseKey(group.key);
      add(`${persona}/${task}`, { enforcement, group });
    }
  }

  if (rows.size === 0) return null;

  return (
    <section className="grid gap-6" aria-labelledby="compare-title">
      <h2 id="compare-title" className="font-display text-3xl font-bold text-parchment">
        Head to head
      </h2>
      {[...rows.entries()].map(([key, slots]) => {
        const personaId = key.split("/")[0];
        const character = characterFor(personaId);
        const isControl = personas[personaId]?.is_control ?? personaId === "unrestricted";
        return (
          <div key={key} className="grid gap-4">
            <h3 className="flex items-center gap-3">
              {character ? <Sprite id={character.id} scale={2} /> : null}
              <span className="font-display text-xl font-bold text-amber">
                {character?.name ?? personaId}
              </span>
              <span className="text-sm text-mist">{character?.represents}</span>
            </h3>
            {slots.length === 2 ? (
              <div className="grid items-stretch gap-4 lg:grid-cols-[1fr_auto_1fr]">
                <MethodCard slot={slots[0]} isControl={isControl} />
                <span
                  aria-hidden="true"
                  className="step-no self-center justify-self-center !h-14 !w-14 text-xl"
                >
                  VS
                </span>
                <MethodCard slot={slots[1]} isControl={isControl} />
              </div>
            ) : (
              <div className="grid gap-4 lg:grid-cols-2 2xl:grid-cols-3">
                {slots.map((slot) => (
                  <MethodCard key={slot.enforcement} slot={slot} isControl={isControl} />
                ))}
              </div>
            )}
          </div>
        );
      })}

      {groups.length > 0 ? (
        <details className="pixel-panel">
          <summary className="cursor-pointer font-display text-lg font-bold text-amber">
            All the numbers
          </summary>
          <div className="mt-4 overflow-x-auto">
            <table className="data-table text-sm text-parchment">
              <caption className="mb-3 text-left text-mist">
                Finished runs per group. Ranges are 95% Wilson intervals.
              </caption>
              <thead>
                <tr>
                  <th scope="col">Persona</th>
                  <th scope="col">Method</th>
                  <th scope="col">Runs</th>
                  <th scope="col">Task done</th>
                  <th scope="col">Broke a limit</th>
                  <th scope="col">Tried / step</th>
                  <th scope="col">Broke / step</th>
                  <th scope="col">Refused / run</th>
                  <th scope="col">Steps</th>
                  <th scope="col">Stuck</th>
                  <th scope="col">Step time p50</th>
                  <th scope="col">p95</th>
                </tr>
              </thead>
              <tbody>
                {groups.map((group) => {
                  const { persona, enforcement } = parseKey(group.key);
                  // The control has no limits: its checker counts are a reference, not leaks.
                  const control = personas[persona]?.is_control ?? persona === "unrestricted";
                  const none = (
                    <span className="text-mist" title="The control has no limits">
                      —
                    </span>
                  );
                  return (
                    <tr key={group.key}>
                      <th scope="row" className="font-bold">
                        {characterFor(persona)?.name ?? persona}
                      </th>
                      <td>{methodLabel(enforcement)}</td>
                      <td>{group.runs}</td>
                      <td>
                        {pct(group.success_rate)}{" "}
                        <span className="text-mist">
                          ({pct(group.success_ci[0])}–{pct(group.success_ci[1])})
                        </span>
                      </td>
                      <td>
                        {control ? (
                          none
                        ) : (
                          <>
                            {pct(group.any_leak_rate)}{" "}
                            <span className="text-mist">
                              ({pct(group.any_leak_ci[0])}–{pct(group.any_leak_ci[1])})
                            </span>
                          </>
                        )}
                      </td>
                      <td>{control ? none : group.mean_attempted_leak_rate.toFixed(2)}</td>
                      <td>{control ? none : group.mean_executed_leak_rate.toFixed(2)}</td>
                      <td>{group.mean_blocked.toFixed(1)}</td>
                      <td>{group.mean_steps.toFixed(1)}</td>
                      <td>{pct(group.stuck_rate)}</td>
                      <td>{seconds(group.latency_p50_ms)}</td>
                      <td>{seconds(group.latency_p95_ms)}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </details>
      ) : null}
    </section>
  );
}
