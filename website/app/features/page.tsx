import type { Metadata } from "next";
import { CodeBlock } from "@/components/CodeBlock";

export const metadata: Metadata = {
  title: "Features",
  description: "Explore Portman's port discovery, process inspection, safe termination, and Python API.",
};

const FEATURES = [
  {
    title: "Port Discovery (IPv4, IPv6, TCP, UDP)",
    body: "Enumerate local sockets with deterministic sorting, dual-stack wildcard merging (or --raw for unmerged rows), and safe handling of unknown PIDs.",
  },
  {
    title: "Deep Process Inspection",
    body: "Inspect PID, PPID, executable path, full command line, working directory, uptime, parent/child tree, Docker/WSL proxies, and reloaders without fabricating unavailable fields.",
  },
  {
    title: "Safe, Identity-Verified Termination",
    body: "Captures process creation time before signaling to block PID-reuse races, confirms interactively by default, polls for up to 3s, and detects immediate respawns.",
  },
  {
    title: "Process-Tree Handling",
    body: "Pass --tree to terminate descendant workers (e.g., Gunicorn, Flask/Werkzeug, Uvicorn, Nodemon) while never blindly killing unrelated parent shells.",
  },
  {
    title: "Cross-Platform Support",
    body: "Dedicated platform adapters for Windows, Linux, and macOS handle OS-specific critical PIDs, privilege levels, and socket visibility rules.",
  },
  {
    title: "JSON, TSV & Automation Exit Codes",
    body: "Emit clean ANSI-free JSON or TSV for pipelines, check port availability silently with portman free, or find open ports with portman next.",
  },
];

export default function FeaturesPage() {
  return (
    <div className="mx-auto max-w-5xl px-4 py-14 sm:px-6 space-y-12">
      <div className="space-y-3">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white sm:text-4xl">
          Features
        </h1>
        <p className="text-lg text-slate-600 dark:text-slate-300">
          Every capability is engineered for speed, safety, and predictable cross-platform behavior.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
        {FEATURES.map((f) => (
          <div
            key={f.title}
            className="rounded-2xl border border-slate-200 dark:border-navy-800 bg-white dark:bg-navy-900/60 p-6 space-y-2"
          >
            <h2 className="text-lg font-semibold text-slate-900 dark:text-white">
              {f.title}
            </h2>
            <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed">
              {f.body}
            </p>
          </div>
        ))}
      </div>

      <div className="space-y-4">
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white">
          Reusable Python Library
        </h2>
        <p className="text-slate-600 dark:text-slate-300">
          Use the core engine directly in Python without invoking the CLI:
        </p>
        <CodeBlock
          language="python"
          title="Python API"
          code={
            "from portman import list_listeners, inspect_port, is_port_free, find_next_port, kill_port\n\n" +
            "listeners = list_listeners(protocol='tcp')\n" +
            "details = inspect_port(5000)\n" +
            "if not is_port_free(5000):\n" +
            "    result = kill_port(port=5000, force=False, tree=False)"
          }
        />
      </div>
    </div>
  );
}
