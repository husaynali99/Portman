import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Security",
  description: "Portman's process termination safeguards, permission handling, and disclosure policy.",
};

export default function SecurityPage() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-14 sm:px-6 space-y-10">
      <div className="space-y-3">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white sm:text-4xl">
          Security &amp; Safety Model
        </h1>
        <p className="text-slate-600 dark:text-slate-300">
          Portman is designed to prevent accidental system instability and PID-reuse race conditions.
        </p>
      </div>

      <section className="grid grid-cols-1 gap-6 md:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 dark:border-navy-800 bg-white dark:bg-navy-900/60 p-6 space-y-2">
          <h2 className="font-semibold text-slate-900 dark:text-white">
            Hard-Blocked Core OS Processes
          </h2>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            PID 0, Windows PID 4, Linux/macOS PID 1, systemd, launchd, critical Windows session processes, and the Portman process itself are permanently blocked—even with <code>--danger-system</code> or <code>--force</code>.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-navy-800 bg-white dark:bg-navy-900/60 p-6 space-y-2">
          <h2 className="font-semibold text-slate-900 dark:text-white">
            PID-Reuse Protection
          </h2>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Before sending any termination signal, Portman revalidates the target PID&apos;s creation time, process name, and executable path against the discovered snapshot.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-navy-800 bg-white dark:bg-navy-900/60 p-6 space-y-2">
          <h2 className="font-semibold text-slate-900 dark:text-white">
            No Automatic Privilege Escalation
          </h2>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Portman never invokes sudo/UAC automatically, never uses <code>shell=True</code>, and redacts sensitive CLI token/password patterns from diagnostic logs.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-navy-800 bg-white dark:bg-navy-900/60 p-6 space-y-2">
          <h2 className="font-semibold text-slate-900 dark:text-white">
            Responsible Disclosure
          </h2>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Please report security vulnerabilities privately via GitHub Security Advisories as documented in <code>SECURITY.md</code> rather than opening public issues.
          </p>
        </div>
      </section>
    </div>
  );
}
