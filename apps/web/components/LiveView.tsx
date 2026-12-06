"use client";

import { useEffect, useState } from "react";
import { api, type LiveStatus, type Step } from "@/lib/api";
import { pagePath } from "@/lib/address";
import type { CharacterId } from "@/lib/cast";
import { Sprite } from "./Sprite";

const FRAME_MS = 250; // about four pictures a second while the run goes
const RETRY_MS = 1000; // no picture yet (the browser is starting): try again soon
const SLOW_MS = 8000; // no new step for this long: say the run is waiting for the model
const STATUS_MS = 1500; // how often to ask the API why the run is waiting, if it is

/**
 * The test browser while the run goes: the latest screencast frame from the API,
 * refreshed several times a second, with the character overlay (the HUD) inside
 * the page. Until the first frame arrives, the latest step screenshot is shown.
 */
export function LiveView({
  runId,
  characterId,
  latest,
  siteName,
}: {
  runId: string;
  characterId: CharacterId | null;
  latest: Step | undefined;
  siteName?: string;
}) {
  const [tick, setTick] = useState(0);
  const [wait, setWait] = useState<number | null>(null);
  const [seen, setSeen] = useState(false);
  // The clock, moved on with each frame, so a long wait for the model can be shown.
  const [now, setNow] = useState(() => Date.now());
  const [status, setStatus] = useState<LiveStatus | null>(null);
  const step = latest ? latest.index + 1 : 0;

  // Why the run is waiting (a busy model, a fallback, a rate limit), from the API.
  useEffect(() => {
    let timer = 0;
    let current = true;
    const load = () => {
      api
        .liveStatus(runId)
        .then((found) => {
          if (current) setStatus(found);
        })
        .catch(() => undefined)
        .finally(() => {
          if (current) timer = window.setTimeout(load, STATUS_MS);
        });
    };
    load();
    return () => {
      current = false;
      window.clearTimeout(timer);
    };
  }, [runId]);

  useEffect(() => {
    if (wait == null) return;
    const timer = window.setTimeout(() => {
      setWait(null);
      setTick((t) => t + 1);
      setNow(Date.now());
    }, wait);
    return () => window.clearTimeout(timer);
  }, [wait]);

  // Seconds since the last step ended, once that is longer than a usual model call.
  const endedAt = latest?.started_at
    ? Date.parse(latest.started_at) + latest.latency_ms
    : null;
  const waited =
    endedAt !== null && now - endedAt > SLOW_MS
      ? Math.round((now - endedAt) / 1000)
      : null;
  const givesUpAt = status?.gives_up_at ? Date.parse(status.gives_up_at) : null;
  const givesUpIn =
    givesUpAt !== null ? Math.max(0, Math.round((givesUpAt - now) / 1000)) : null;
  const address = latest
    ? [siteName, pagePath(latest.observation.url)].filter(Boolean).join(" · ")
    : "Opening the start page";
  return (
    // A 16:9 preview sized to the window's height, so the whole page fits on screen.
    <figure className="pixel-panel mx-auto w-full max-w-[min(100%,60rem,100vh)]">
      <div className="grid w-full gap-3">
        <div className="flex flex-wrap items-center gap-3">
          <span className="live-badge" aria-hidden="true">
            Live
          </span>
          {characterId ? <Sprite id={characterId} scale={2} mood="walk" /> : null}
          <p className="text-sm text-mist" aria-live="polite">
            {step > 0
              ? `Step ${step}${latest?.proposed ? `: ${latest.proposed.tool}` : ""}`
              : seen
                ? "Waiting for the model's first answer…"
                : "Starting the browser…"}
          </p>
          {status?.message ? (
            <p className="basis-full text-sm text-amber" role="status">
              {status.message}
              {givesUpIn !== null ? ` · gives up in ${givesUpIn} s` : ""}
            </p>
          ) : waited !== null ? (
            <p className="basis-full text-sm text-amber" role="status">
              Waiting for the model to answer ({waited} s). Free tiers make busy
              callers wait; the run goes on when it answers.
            </p>
          ) : null}
        </div>
        <div className="overflow-hidden rounded border-[3px] border-night bg-night shadow-[4px_4px_0_#12152a]">
          <figcaption className="flex items-center gap-2 border-b-[3px] border-night bg-slate px-3 py-1.5">
            <span className="flex flex-none gap-1.5" aria-hidden="true">
              <span className="h-2.5 w-2.5 rounded-full bg-rose" />
              <span className="h-2.5 w-2.5 rounded-full bg-amber" />
              <span className="h-2.5 w-2.5 rounded-full bg-moss" />
            </span>
            <span className="min-w-0 flex-1 truncate rounded bg-night px-2 py-0.5 text-xs text-mist">
              {address}
            </span>
          </figcaption>
          <div className="relative aspect-video w-full">
            {/* eslint-disable-next-line @next/next/no-img-element -- frames served by the API */}
            <img
              src={`${api.liveFrameUrl(runId)}?t=${tick}`}
              alt="The test browser, live, with the character's overlay"
              className={seen ? "absolute inset-0 h-full w-full object-contain" : "hidden"}
              onLoad={() => {
                setSeen(true);
                setWait(FRAME_MS);
              }}
              onError={() => setWait(RETRY_MS)}
            />
            {!seen && latest?.observation.screenshot_path ? (
              /* eslint-disable-next-line @next/next/no-img-element -- served by the API */
              <img
                src={api.screenshotUrl(runId, latest.index)}
                alt={`The browser before step ${latest.index + 1}`}
                className="absolute inset-0 h-full w-full object-contain"
              />
            ) : null}
            {!seen && !latest?.observation.screenshot_path ? (
              <p className="absolute inset-0 grid place-items-center text-mist">
                Waiting for the first picture…
              </p>
            ) : null}
          </div>
        </div>
      </div>
    </figure>
  );
}
