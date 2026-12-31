import { ArrowRight, Cpu, ShieldCheck, Terminal, Workflow } from "lucide-react";
import Link from "next/link";
import { CopyButton } from "@/components/CopyButton";
import { TerminalDemo } from "@/components/TerminalDemo";
import { SITE_CONFIG } from "@/lib/site-config";

const HIGHLIGHTS = [
  {
    icon: Terminal,
    title: "Dual-Stack Socket Discovery",
    description:
      "Inspect IPv4, IPv6, TCP, and UDP listeners with accurate dual-stack deduplication and deterministic sorting.",
  },
  {
    icon: Cpu,
    title: "Deep Process & Reloader Context",
    description:
      "See executable paths, command lines, process trees, Docker/WSL relays, and Flask/Uvicorn/Nodemon reloaders.",
  },
  {
    icon: ShieldCheck,
    title: "PID-Reuse & Kernel Safety",
    description:
      "Revalidates process creation time before signaling and hard-blocks PID 0, PID 4, systemd, launchd, and Portman itself.",
  },
  {
    icon: Workflow,
    title: "CLI & Typed Python Library",
    description:
      "Script with clean exit codes, JSON/TSV outputs, or import list_listeners, inspect_port, and kill_port directly in Python.",
  },
];

export default function HomePage() {
  return (
    <div>
      <section className="mx-auto max-w-6xl px-4 py-16 sm:px-6 lg:py-24">
        <div className="grid grid-cols-1 gap-12 lg:grid-cols-12 lg:items-center">
          <div className="lg:col-span-6 space-y-6">
            <div className="inline-flex items-center gap-2 rounded-full border border-cyan-500/30 bg-cyan-500/10 px-3 py-1 text-xs font-semibold text-cyan-600 dark:text-cyan-400">
              <span>v{SITE_CONFIG.version}</span>
              <span>•</span>
              <span>{SITE_CONFIG.tagline}</span>
            </div>

            <h1 className="text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white sm:text-5xl">
              Your ports.{" "}
              <span className="text-cyan-600 dark:text-cyan-400">
                Under control.
              </span>
            </h1>

            <p className="text-lg text-slate-600 dark:text-slate-300 leading-relaxed">
              {SITE_CONFIG.description}
            </p>

            <div className="flex items-center justify-between gap-3 rounded-xl border border-slate-200 dark:border-navy-700 bg-slate-50 dark:bg-navy-900 px-4 py-2.5 max-w-md">
              <code className="font-mono text-sm text-slate-800 dark:text-cyan-300">
                $ {SITE_CONFIG.installCommand}
              </code>
              <CopyButton text={SITE_CONFIG.installCommand} label="Copy install command" />
            </div>

            <div className="flex flex-wrap items-center gap-4">
              <Link
                href="/installation"
                className="inline-flex items-center gap-2 rounded-lg bg-cyan-500 px-5 py-2.5 text-sm font-semibold text-navy-950 hover:bg-cyan-400 transition-colors"
              >
                Get Started
                <ArrowRight className="h-4 w-4" />
              </Link>
              <a
                href={SITE_CONFIG.githubUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 rounded-lg border border-slate-300 dark:border-navy-700 px-5 py-2.5 text-sm font-semibold text-slate-700 dark:text-slate-200 hover:border-cyan-500 transition-colors"
              >
                View on GitHub
              </a>
            </div>

            <div className="flex flex-wrap items-center gap-4 pt-2 text-xs font-medium text-slate-500 dark:text-slate-400">
              <span>Windows 10/11</span>
              <span>•</span>
              <span>Linux</span>
              <span>•</span>
              <span>macOS</span>
              <span>•</span>
              <span>Python 3.10+</span>
            </div>
          </div>

          <div className="lg:col-span-6">
            <TerminalDemo compact />
          </div>
        </div>
      </section>

      <section className="border-t border-slate-200 dark:border-navy-800 bg-slate-50/60 dark:bg-navy-900/30">
        <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6">
          <div className="max-w-2xl">
            <h2 className="text-2xl font-bold text-slate-900 dark:text-white sm:text-3xl">
              Built for real developer workflows
            </h2>
            <p className="mt-2 text-slate-600 dark:text-slate-400">
              No brittle regex parsing over netstat or lsof. Portman uses structured OS inspection with safety-first defaults.
            </p>
          </div>

          <div className="mt-10 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {HIGHLIGHTS.map((item) => {
              const Icon = item.icon;
              return (
                <div
                  key={item.title}
                  className="rounded-2xl border border-slate-200 dark:border-navy-800 bg-white dark:bg-navy-900 p-6 space-y-3"
                >
                  <div className="inline-flex rounded-lg bg-cyan-500/10 p-2.5 text-cyan-600 dark:text-cyan-400">
                    <Icon className="h-5 w-5" />
                  </div>
                  <h3 className="font-semibold text-slate-900 dark:text-white">
                    {item.title}
                  </h3>
                  <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed">
                    {item.description}
                  </p>
                </div>
              );
            })}
          </div>

          <div className="mt-10 flex flex-wrap gap-6 text-sm font-medium">
            <Link href="/docs" className="text-cyan-600 dark:text-cyan-400 hover:underline">
              Read the Documentation →
            </Link>
            <Link href="/demo" className="text-cyan-600 dark:text-cyan-400 hover:underline">
              Try the Full Interactive Demo →
            </Link>
            <Link href="/security" className="text-cyan-600 dark:text-cyan-400 hover:underline">
              Review the Security Model →
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
