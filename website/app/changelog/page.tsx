import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Changelog",
  description: "Release history for Portman.",
};

export default function ChangelogPage() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-14 sm:px-6 space-y-8">
      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white sm:text-4xl">
          Changelog
        </h1>
        <p className="text-slate-600 dark:text-slate-300">
          All notable changes to Portman are documented here.
        </p>
      </div>

      <article className="rounded-2xl border border-slate-200 dark:border-navy-800 bg-white dark:bg-navy-900/60 p-6 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-bold text-slate-900 dark:text-white">
            v0.1.0
          </h2>
          <span className="rounded-full bg-cyan-500/10 px-3 py-1 text-xs font-semibold text-cyan-500">
            Initial Release
          </span>
        </div>
        <ul className="list-disc pl-6 space-y-2 text-sm text-slate-600 dark:text-slate-300">
          <li>Implemented CLI commands: <code>ls</code>, <code>who</code>, <code>kill</code>, <code>free</code>, <code>next</code>, <code>doctor</code>, <code>version</code>, <code>config</code>, <code>completion</code>, and <code>watch</code>.</li>
          <li>Added typed public Python API: <code>list_listeners</code>, <code>inspect_port</code>, <code>is_port_free</code>, <code>find_next_port</code>, and <code>kill_port</code>.</li>
          <li>Implemented Windows, Linux, and macOS platform adapters with critical OS process protection and PID-reuse verification.</li>
          <li>Added JSON and TSV machine-readable formatters without terminal escape codes.</li>
          <li>Added Next.js documentation website and interactive simulated terminal demo.</li>
        </ul>
      </article>
    </div>
  );
}
