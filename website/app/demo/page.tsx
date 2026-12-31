import type { Metadata } from "next";
import { TerminalDemo } from "@/components/TerminalDemo";

export const metadata: Metadata = {
  title: "Interactive Demo",
  description: "Try simulated Portman CLI commands safely in your browser.",
};

export default function DemoPage() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-14 sm:px-6 space-y-8">
      <div className="space-y-3">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white sm:text-4xl">
          Interactive Terminal Demo
        </h1>
        <p className="text-slate-600 dark:text-slate-300">
          Experiment with <code className="font-mono text-cyan-500">portman ls</code>,{" "}
          <code className="font-mono text-cyan-500">portman who 5000</code>,{" "}
          <code className="font-mono text-cyan-500">portman kill 5000</code>,{" "}
          <code className="font-mono text-cyan-500">portman free 5000</code>, and{" "}
          <code className="font-mono text-cyan-500">portman next 8000</code>.
        </p>
        <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 p-4 text-sm text-amber-800 dark:text-amber-200">
          <strong>Simulation Notice:</strong> This browser demo uses deterministic simulated data. It does not inspect your computer&apos;s network sockets or terminate any local processes.
        </div>
      </div>

      <TerminalDemo />
    </div>
  );
}
