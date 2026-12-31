import type { Metadata } from "next";
import { DocsExplorer } from "@/components/DocsExplorer";

export const metadata: Metadata = {
  title: "Documentation",
  description: "Complete CLI reference, Python API, exit codes, JSON schemas, and security model.",
};

export default function DocsPage() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-14 sm:px-6 space-y-8">
      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white sm:text-4xl">
          Documentation
        </h1>
        <p className="text-slate-600 dark:text-slate-300">
          Search commands, exit codes, JSON schemas, Python API contracts, and platform notes.
        </p>
      </div>
      <DocsExplorer />
    </div>
  );
}
