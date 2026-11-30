"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { API_BASE } from "@/lib/api";

type Usage = {
  model: string;
  prompt_version: string;
  agent_calls: number;
  verifier_calls: number;
  invalid_outputs: number;
  latency_p50_ms: number;
  latency_p95_ms: number;
  input_tokens: number;
  output_tokens: number;
  cost_usd: number;
};

type Report = {
  since: string;
  runs: number;
  failed_runs: number;
  model_unavailable_runs: number;
  usage: Usage[];
  recent_failures: {
    run_id: string;
    label: string;
    error: string;
    at: string;
  }[];
};

const WINDOWS = [
  [24, "Last day"],
  [24 * 7, "Last week"],
  [24 * 30, "Last month"],
] as const;

/** Every model call, from the recorded steps: calls, failures, latency, tokens, cost. */
export function ObservabilityPanel() {
  const [hours, setHours] = useState<number>(24);
  const [report, setReport] = useState<Report | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let live = true;
    fetch(`${API_BASE}/observability?hours=${hours}`)
      .then((response) =>
        response.ok ? response.json() : Promise.reject(response.status),
      )
      .then((data: Report) => live && setReport(data))
      .catch(() => live && setError("The Vanguard API is not reachable."));
    return () => {
      live = false;
    };
  }, [hours]);

  if (error) return <p className="font-bold text-rose">{error}</p>;
  if (!report) return <p className="text-mist">Loading…</p>;

  const failureRate = report.runs ? report.failed_runs / report.runs : 0;
  return (
    <div className="grid gap-6">
      <div
        className="flex flex-wrap gap-2"
        role="group"
        aria-label="Time window"
      >
        {WINDOWS.map(([value, label]) => (
          <button
            key={value}
            type="button"
            aria-pressed={hours === value}
            onClick={() => setHours(value)}
            className={`pixel-button ${hours === value ? "" : "quiet"}`}
          >
            {label}
          </button>
        ))}
      </div>

      <dl className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        {[
          ["Runs", String(report.runs)],
          [
            "Failed runs",
            `${report.failed_runs} (${Math.round(failureRate * 100)}%)`,
          ],
          ["Model unavailable", String(report.model_unavailable_runs)],
          [
            "Model calls",
            String(
              report.usage.reduce(
                (n, u) => n + u.agent_calls + u.verifier_calls,
                0,
              ),
            ),
          ],
        ].map(([label, value]) => (
          <div key={label} className="pixel-panel">
            <dt className="text-sm text-mist">{label}</dt>
            <dd className="font-display text-2xl text-parchment">{value}</dd>
          </div>
        ))}
      </dl>

      <section
        className="pixel-panel overflow-x-auto"
        aria-labelledby="usage-title"
      >
        <h2
          id="usage-title"
          className="mb-3 font-display text-xl font-bold text-amber"
        >
          Per model and prompt version
        </h2>
        <table className="w-full text-left text-sm text-parchment">
          <thead className="text-mist">
            <tr>
              <th className="p-2">Model</th>
              <th className="p-2">Prompt</th>
              <th className="p-2">Agent calls</th>
              <th className="p-2">Verifier calls</th>
              <th className="p-2">Invalid outputs</th>
              <th className="p-2">p50 / p95 latency</th>
              <th className="p-2">Tokens in / out</th>
              <th className="p-2">Cost</th>
            </tr>
          </thead>
          <tbody>
            {report.usage.map((u) => (
              <tr
                key={`${u.model}-${u.prompt_version}`}
                className="border-t border-slate"
              >
                <td className="p-2">{u.model}</td>
                <td className="p-2">{u.prompt_version}</td>
                <td className="p-2">{u.agent_calls}</td>
                <td className="p-2">{u.verifier_calls}</td>
                <td className="p-2">{u.invalid_outputs}</td>
                <td className="p-2">
                  {(u.latency_p50_ms / 1000).toFixed(1)} s /{" "}
                  {(u.latency_p95_ms / 1000).toFixed(1)} s
                </td>
                <td className="p-2">
                  {u.input_tokens} / {u.output_tokens}
                </td>
                <td className="p-2">${u.cost_usd.toFixed(4)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {report.recent_failures.length > 0 ? (
        <section className="pixel-panel" aria-labelledby="failures-title">
          <h2
            id="failures-title"
            className="mb-3 font-display text-xl font-bold text-amber"
          >
            Recent failed runs
          </h2>
          <ul className="grid gap-2 text-sm">
            {report.recent_failures.map((f) => (
              <li key={f.run_id}>
                <Link
                  href={`/runs/${f.run_id}`}
                  className="text-amber underline"
                >
                  {f.label}
                </Link>{" "}
                <span className="text-mist">{f.error}</span>
              </li>
            ))}
          </ul>
        </section>
      ) : null}
    </div>
  );
}
