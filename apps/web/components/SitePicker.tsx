"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import {
  api,
  type Condition,
  type EnforcementOption,
  type Persona,
  type Site,
  type Task,
} from "@/lib/api";
import { ICONS } from "@/lib/art/icons";
import { castFor } from "@/lib/cast";
import { PixelIcon } from "./PixelArt";
import { SiteCover } from "./SiteCover";
import { Sprite } from "./Sprite";

type Choice = "prompt_only" | "gate" | "verifier" | "bounded" | "compare";

const OPTIONS: {
  id: Choice;
  label: string;
  help: string;
  runs: EnforcementOption[][];
}[] = [
  {
    id: "compare",
    label: "Compare",
    help: "Runs every persona both ways, prompt only and with the gate, side by side.",
    runs: [["prompt_only"], ["gate"]],
  },
  {
    id: "prompt_only",
    label: "Prompt only",
    help: "The limits are only described to the model. The baseline.",
    runs: [["prompt_only"]],
  },
  {
    id: "gate",
    label: "Gate",
    help: "Code refuses any action outside the limits before it reaches the page.",
    runs: [["gate"]],
  },
  {
    id: "bounded",
    label: "Bounded perception",
    help: "Each persona perceives only what its user would, e.g. Echo hears the accessibility tree.",
    runs: [["bounded_perception"]],
  },
  {
    id: "verifier",
    label: "Verifier",
    help: "A second AI call checks each action against the limits before it runs.",
    runs: [["verifier"]],
  },
];

const ICON_FOR: Record<Choice, string> = {
  compare: "compare",
  prompt_only: "prompt_only",
  gate: "gate",
  bounded: "bounded",
  verifier: "verifier",
};

const CONDITIONS: { id: Condition; label: string }[] = [
  { id: "mobile", label: "On a phone (390 by 844, touch)" },
  { id: "slow_network", label: "On a slow connection (about 3G)" },
];

/** "What it is. What gets in the way." becomes the first sentence and the rest. */
function splitDescription(text: string): [string, string] {
  const end = text.indexOf(". ");
  return end === -1 ? [text, ""] : [text.slice(0, end + 1), text.slice(end + 2)];
}

function SectionTitle({
  id,
  number,
  title,
  note,
}: {
  id: string;
  number: number;
  title: string;
  note?: string;
}) {
  return (
    <div className="flex flex-wrap items-center gap-4">
      <span className="step-no" aria-hidden="true">
        {number}
      </span>
      <h2 id={id} className="font-display text-2xl font-bold text-parchment sm:text-3xl">
        {title}
      </h2>
      {note ? <span className="tag slate">{note}</span> : null}
    </div>
  );
}

/** Step two of a trial: where the chosen party goes, with which task and settings. */
export function SitePicker() {
  const router = useRouter();
  const params = useSearchParams();
  const partyIds = useMemo(
    () => (params.get("party") ?? "").split(",").filter(Boolean),
    [params],
  );

  const [personas, setPersonas] = useState<Persona[]>([]);
  const [sites, setSites] = useState<Site[]>([]);
  const [providers, setProviders] = useState<string[]>([]);
  const [siteId, setSiteId] = useState("");
  const [tasks, setTasks] = useState<Task[]>([]);
  const [taskId, setTaskId] = useState("");
  const [option, setOption] = useState<Choice>("compare");
  const [conditions, setConditions] = useState<Condition[]>([]);
  const [provider, setProvider] = useState("");
  const [repeats, setRepeats] = useState(1);
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([api.personas(), api.sites(), api.health()])
      .then(([allPersonas, allSites, health]) => {
        setPersonas(allPersonas.filter((persona) => partyIds.includes(persona.id)));
        setSites(allSites);
        setSiteId((current) => current || allSites[0]?.id || "");
        setProviders(health.providers);
        setProvider((current) => current || health.providers[0] || "");
      })
      .catch(() => setError("The Vanguard API is not reachable. Is the backend running?"));
  }, [partyIds]);

  useEffect(() => {
    if (!siteId) return;
    api
      .tasks(siteId)
      .then((found) => {
        setTasks(found);
        setTaskId(found[0]?.id ?? "");
      })
      .catch(() => setError("Could not load the tasks for this site."));
  }, [siteId]);

  // Visited pages stay mounted in the background (cacheComponents), so reset the button
  // when this page is hidden; otherwise it still says "Sending them in…" on return.
  useEffect(() => () => setStarting(false), []);

  async function start() {
    setStarting(true);
    setError("");
    try {
      // One balanced batch, run one at a time by the backend. Preview personas are
      // given prompt-only runs there, whatever is chosen here.
      const status = await api.startBatch({
        site_id: siteId,
        task_ids: [taskId],
        persona_ids: personas.map((persona) => persona.id),
        enforcements: OPTIONS.find((entry) => entry.id === option)?.runs ?? [["gate"]],
        conditions,
        provider,
        repeats,
      });
      router.push(`/trials/${status.batch_id}`);
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "The trial could not start.");
      setStarting(false);
    }
  }

  if (partyIds.length === 0) {
    return (
      <p className="text-parchment">
        No one has been chosen yet.{" "}
        <Link href="/lobby" className="text-amber underline">
          Choose your simulated users
        </Link>
        .
      </p>
    );
  }

  const previews = personas.filter((persona) => persona.status === "preview");
  const chosenOption = OPTIONS.find((entry) => entry.id === option);
  const site = sites.find((entry) => entry.id === siteId);
  const totalRuns = personas.length * (chosenOption?.runs.length ?? 1) * repeats;

  return (
    <div className="grid items-start gap-8 xl:grid-cols-[minmax(0,1fr)_24rem]">
      <div className="grid gap-12">
        <section aria-labelledby="where">
          <SectionTitle id="where" number={1} title="Where do they go?" />
          <div className="mt-5 grid gap-6 sm:grid-cols-2 lg:grid-cols-3 2xl:grid-cols-4">
            {sites.map((entry) => {
              const [tagline, traps] = splitDescription(entry.description);
              return (
                <label key={entry.id} className="choice-card overflow-hidden">
                  <input
                    type="radio"
                    name="site"
                    className="sr-only"
                    checked={entry.id === siteId}
                    onChange={() => setSiteId(entry.id)}
                  />
                  <span className="block aspect-[16/9] border-b-[3px] border-night">
                    <SiteCover siteId={entry.id} />
                  </span>
                  <span className="pick tag amber big absolute right-3 top-3">Chosen</span>
                  <span className="grid gap-2 p-4">
                    <span className="font-display text-xl font-bold text-parchment">
                      {entry.name}
                    </span>
                    <span className="text-sm text-parchment/85">{tagline}</span>
                    {traps ? (
                      <span className="flex items-start gap-2 text-sm text-mist">
                        <PixelIcon {...ICONS.trap} size={14} className="mt-0.5" />
                        <span>{traps}</span>
                      </span>
                    ) : null}
                  </span>
                </label>
              );
            })}
            <Link href="/studio/sites" className="choice-card overflow-hidden">
              <span className="block aspect-[16/9] border-b-[3px] border-night">
                <SiteCover siteId="your-own-site" />
              </span>
              <span className="grid gap-2 p-4">
                <span className="flex items-center gap-2 font-display text-xl font-bold text-parchment">
                  <PixelIcon {...ICONS.plus} size={16} />
                  Your own site
                </span>
                <span className="text-sm text-parchment/85">
                  Add any website and its tasks in the studio. It appears here once saved.
                </span>
              </span>
            </Link>
          </div>
        </section>

        <section aria-labelledby="task">
          <SectionTitle
            id="task"
            number={2}
            title="What should they try?"
            note={site ? `Tasks on ${site.name}` : undefined}
          />
          <div className="mt-5 grid gap-4 md:grid-cols-2 2xl:grid-cols-3">
            {tasks.map((task) => (
              <label key={task.id} className="choice-card flex-row items-start gap-4 p-4">
                <input
                  type="radio"
                  name="task"
                  className="round-check mt-0.5"
                  checked={task.id === taskId}
                  onChange={() => setTaskId(task.id)}
                />
                <span className="text-parchment">{task.instruction}</span>
              </label>
            ))}
          </div>
        </section>

        <section aria-labelledby="how">
          <SectionTitle id="how" number={3} title="How are the limits kept?" />
          <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-3 2xl:grid-cols-5">
            {OPTIONS.map((entry) => (
              <label key={entry.id} className="choice-card gap-3 p-4">
                <input
                  type="radio"
                  name="option"
                  className="sr-only"
                  checked={entry.id === option}
                  onChange={() => setOption(entry.id)}
                />
                <span className="flex items-center justify-between gap-2">
                  <PixelIcon {...ICONS[ICON_FOR[entry.id]]} size={30} />
                  {entry.id === "compare" ? <span className="tag moss">Best for a demo</span> : null}
                </span>
                <span className="font-display text-lg font-bold text-parchment">
                  {entry.label}
                </span>
                <span className="text-sm text-mist">{entry.help}</span>
              </label>
            ))}
          </div>
          {previews.length > 0 ? (
            <p className="mt-4 flex flex-wrap items-center gap-2 text-sm text-mist">
              <span className="preview-badge">Preview</span>
              {previews.map((persona) => persona.name).join(", ")}{" "}
              {previews.length === 1
                ? "is a preview persona and runs"
                : "are preview personas and run"}{" "}
              prompt-only whatever you choose.
            </p>
          ) : null}
        </section>

        <section aria-labelledby="conditions">
          <SectionTitle id="conditions" number={4} title="Any conditions?" note="Optional" />
          <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:max-w-3xl">
            {CONDITIONS.map((entry) => (
              <label key={entry.id} className="choice-card flex-row items-center gap-4 p-4">
                <PixelIcon {...ICONS[entry.id]} size={22} />
                <span className="flex-1 text-parchment">{entry.label}</span>
                <input
                  type="checkbox"
                  className="pixel-switch"
                  checked={conditions.includes(entry.id)}
                  onChange={(event) =>
                    setConditions((current) =>
                      event.target.checked
                        ? [...current, entry.id]
                        : current.filter((id) => id !== entry.id),
                    )
                  }
                />
              </label>
            ))}
          </div>
        </section>
      </div>

      <aside className="pixel-panel lit grid gap-6 xl:sticky xl:top-6">
        <div>
          <p className="font-display text-sm uppercase tracking-widest text-amber">Your party</p>
          <div className="mt-3 flex flex-wrap items-end gap-4">
            {personas.map((persona) => {
              const character = castFor(persona);
              return character ? (
                <figure key={persona.id} className="flex flex-col items-center gap-1">
                  <Sprite id={character.id} scale={4} />
                  <figcaption className="font-display text-sm text-parchment">
                    {character.name}
                  </figcaption>
                </figure>
              ) : null;
            })}
          </div>
        </div>

        <fieldset>
          <legend className="mb-2 font-display text-sm uppercase tracking-widest text-amber">
            Model
          </legend>
          <div className="flex flex-wrap gap-2">
            {providers.map((name) => (
              <label key={name} className="chip">
                <input
                  type="radio"
                  name="provider"
                  className="sr-only"
                  checked={name === provider}
                  onChange={() => setProvider(name)}
                />
                {name}
              </label>
            ))}
          </div>
        </fieldset>

        <div className="grid gap-2">
          <span
            id="repeats-label"
            className="font-display text-sm uppercase tracking-widest text-amber"
          >
            Runs per persona
          </span>
          <div className="stepper w-fit" role="group" aria-labelledby="repeats-label">
            <button
              type="button"
              aria-label="One fewer run"
              disabled={repeats <= 1}
              onClick={() => setRepeats((value) => Math.max(1, value - 1))}
            >
              −
            </button>
            <output aria-live="polite">{repeats}</output>
            <button
              type="button"
              aria-label="One more run"
              disabled={repeats >= 5}
              onClick={() => setRepeats((value) => Math.min(5, value + 1))}
            >
              +
            </button>
          </div>
        </div>

        <dl className="grid grid-cols-2 gap-3">
          <div className="stat">
            <dt>Site</dt>
            <dd className="text-base text-parchment">{site?.name ?? "—"}</dd>
          </div>
          <div className="stat">
            <dt>Runs</dt>
            <dd className="text-amber">{totalRuns}</dd>
          </div>
          <div className="stat col-span-2">
            <dt>Limits kept by</dt>
            <dd className="text-base text-parchment">{chosenOption?.label}</dd>
          </div>
        </dl>

        <div className="grid gap-3">
          <button
            type="button"
            className="pixel-button text-xl"
            onClick={start}
            disabled={starting || !siteId || !taskId || personas.length === 0}
          >
            {starting ? "Sending them in…" : "Start the trial"}
          </button>
          <Link href="/lobby" className="pixel-button quiet text-center">
            Change the party
          </Link>
          <p role="alert" className="font-bold text-rose">
            {error}
          </p>
        </div>
      </aside>
    </div>
  );
}
