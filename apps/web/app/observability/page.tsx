import type { Metadata } from "next";
import Link from "next/link";
import { LobbyBackdrop } from "@/components/LobbyBackdrop";
import { ObservabilityPanel } from "@/components/ObservabilityPanel";

export const metadata: Metadata = {
  title: "Observability | Vanguard",
};

export default function ObservabilityPage() {
  return (
    <main
      id="main"
      className="relative isolate mx-auto w-full max-w-6xl flex-1 px-4 py-10"
    >
      <LobbyBackdrop />
      <nav className="mb-6 flex flex-wrap gap-3">
        <Link href="/results" className="pixel-button quiet">
          Results
        </Link>
        <Link href="/trials" className="pixel-button quiet">
          Past trials
        </Link>
      </nav>
      <h1 className="mb-2 font-display text-4xl font-bold text-parchment">
        Observability
      </h1>
      <p className="mb-6 max-w-3xl text-mist">
        Every model call, read from the recorded steps: the model and prompt
        version, latency, tokens and cost, invalid outputs, and runs that
        failed.
      </p>
      <ObservabilityPanel />
    </main>
  );
}
