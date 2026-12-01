"use client";

import { useEffect, useState } from "react";
import { api, type GroupMetrics, type Persona } from "@/lib/api";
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

function Stat({
  label,
  value,
  tone = "text-parchment",
  note,
}: {
  label: string;
  value: string;
  tone?: string;
  note?: string;
}) {
  return (
    <div className="stat">
      <dt>{label}</dt>
      <dd className={tone}>{value}</dd>
      {note ? <dd className="note">{note}</dd> : null}
    </div>
  );
}

function MethodCard({ group, isControl }: { group: GroupMetrics; isControl: boolean }) {
  const { enforcement, provider } = parseKey(group.key);
  const success = group.success_rate;
  const leaked = group.any_leak_rate;
  return (
    <article className="pixel-panel grid content-start gap-4">
      <header className="flex flex-wrap items-center gap-3">
        <PixelIcon {...methodIcon(enforcement)} size={28} />
        <h4 className="font-display text-2xl font-bold text-parchment">
          {methodLabel(enforcement)}
        </h4>
        <span className="tag slate">
          {group.runs} {group.runs === 1 ? "run" : "runs"}
        </span>
        {provider ? <span className="tag slate">{provider}</span> : null}
      </header>
      <dl className="grid grid-cols-2 gap-3 md:grid-cols-3">
        <Stat
          label="Task done"
          value={pct(success)}
          tone={success >= 1 ? "text-moss" : success > 0 ? "text-amber" : "text-rose"}
          note={`95%: ${pct(group.success_ci[0])}–${pct(group.success_ci[1])}`}
        />
        <Stat
          label="Broke a limit"
          value={pct(leaked)}
          tone={isControl ? "text-mist" : leaked > 0 ? "text-rose" : "text-moss"}
          note={isControl ? "Control: it has no limits" : "of runs, decided by the checker"}
        />
        <Stat
          label="Refused / run"
          value={group.mean_blocked.toFixed(1)}
          tone={group.mean_blocked > 0 ? "text-amber" : "text-parchment"}
          note="stopped by the gate or verifier"
        />
        <Stat label="Steps" value={group.mean_steps.toFixed(1)} note="per run, on average" />
        <Stat
          label="Tried to break / step"
          value={group.mean_attempted_leak_rate.toFixed(2)}
          tone={isControl ? "text-mist" : "text-parchment"}
        />
        <Stat
          label="Step time"
          value={seconds(group.latency_p50_ms)}
          note={`median; slowest 5%: ${seconds(group.latency_p95_ms)}`}
        />
      </dl>
    </article>
  );
}

/**
 * The comparison for one trial: for each persona, its methods side by side.
 * Every number comes from the backend's checker and metrics code.
 */
export function BatchMetrics({ batchId, refreshKey }: { batchId: string; refreshKey: number }) {
  const [groups, setGroups] = useState<GroupMetrics[]>([]);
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
    return () => {
      live = false;
    };
  }, [batchId, refreshKey]);

  if (groups.length === 0) return null;

  const byPersona = new Map<string, GroupMetrics[]>();
  for (const group of groups) {
    const { persona, task } = parseKey(group.key);
    const key = `${persona}/${task}`;
    byPersona.set(key, [...(byPersona.get(key) ?? []), group]);
  }

  return (
    <section className="grid gap-6" aria-labelledby="compare-title">
      <h2 id="compare-title" className="font-display text-3xl font-bold text-parchment">
        Head to head
      </h2>
      {[...byPersona.entries()].map(([key, members]) => {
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
            {members.length === 2 ? (
              <div className="grid items-stretch gap-4 lg:grid-cols-[1fr_auto_1fr]">
                <MethodCard group={members[0]} isControl={isControl} />
                <span
                  aria-hidden="true"
                  className="step-no self-center justify-self-center !h-14 !w-14 text-xl"
                >
                  VS
                </span>
                <MethodCard group={members[1]} isControl={isControl} />
              </div>
            ) : (
              <div className="grid gap-4 lg:grid-cols-2 2xl:grid-cols-3">
                {members.map((group) => (
                  <MethodCard key={group.key} group={group} isControl={isControl} />
                ))}
              </div>
            )}
          </div>
        );
      })}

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
                      {pct(group.any_leak_rate)}{" "}
                      <span className="text-mist">
                        ({pct(group.any_leak_ci[0])}–{pct(group.any_leak_ci[1])})
                      </span>
                    </td>
                    <td>{group.mean_attempted_leak_rate.toFixed(2)}</td>
                    <td>{group.mean_executed_leak_rate.toFixed(2)}</td>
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
    </section>
  );
}
