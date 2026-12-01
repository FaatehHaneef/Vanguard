import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";
import { LobbyBackdrop } from "@/components/LobbyBackdrop";
import { TrialBoard } from "@/components/TrialBoard";

export const metadata: Metadata = {
  title: "Trial | Vanguard",
};

export default function TrialPage() {
  return (
    <main id="main" className="relative isolate mx-auto w-full max-w-[120rem] flex-1 px-4 py-10 sm:px-8 lg:px-12">
      <LobbyBackdrop />
      <nav className="mb-6 flex flex-wrap gap-3">
        <Link href="/lobby" className="pixel-button quiet">
          New trial
        </Link>
        <Link href="/trials" className="pixel-button quiet">
          Past trials
        </Link>
      </nav>
      <h1 className="font-display text-4xl font-bold text-parchment sm:text-5xl">The trial</h1>
      <p className="mt-3 text-lg text-parchment">Who got through, who was stopped, and why. Open a run to watch its replay.</p>
      <div className="mt-10">
        <Suspense fallback={<p className="text-mist">Loading…</p>}>
          <TrialBoard />
        </Suspense>
      </div>
    </main>
  );
}
