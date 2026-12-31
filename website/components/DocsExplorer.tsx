"use client";

import { Search } from "lucide-react";
import { useMemo, useState } from "react";
import { DOC_SECTIONS } from "@/lib/docs-data";
import { CodeBlock } from "./CodeBlock";

export function DocsExplorer() {
  const [query, setQuery] = useState("");
  const [activeId, setActiveId] = useState<string>(DOC_SECTIONS[0].id);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return DOC_SECTIONS;
    return DOC_SECTIONS.filter(
      (sec) =>
        sec.title.toLowerCase().includes(q) ||
        sec.summary.toLowerCase().includes(q) ||
        sec.body.toLowerCase().includes(q) ||
        sec.category.toLowerCase().includes(q)
    );
  }, [query]);

  return (
    <div className="grid grid-cols-1 gap-8 lg:grid-cols-4">
      <aside className="lg:col-span-1 space-y-4">
        <div className="relative">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search docs..."
            aria-label="Search documentation"
            className="w-full rounded-lg border border-slate-300 dark:border-navy-700 bg-white dark:bg-navy-900 py-2 pl-9 pr-3 text-sm text-slate-900 dark:text-slate-100 placeholder-slate-400 focus:border-cyan-500 focus:outline-none"
          />
        </div>

        <nav aria-label="Documentation sections" className="space-y-1">
          {filtered.map((sec) => (
            <a
              key={sec.id}
              href={`#${sec.id}`}
              onClick={() => setActiveId(sec.id)}
              className={`block rounded-lg px-3 py-2 text-sm transition-colors ${
                activeId === sec.id
                  ? "bg-cyan-500/10 font-semibold text-cyan-600 dark:text-cyan-400"
                  : "text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-navy-800"
              }`}
            >
              <span className="block text-[11px] uppercase tracking-wider text-slate-400">
                {sec.category}
              </span>
              {sec.title}
            </a>
          ))}
          {filtered.length === 0 && (
            <p className="px-3 py-2 text-sm text-slate-500">
              No matching documentation sections.
            </p>
          )}
        </nav>
      </aside>

      <div className="lg:col-span-3 space-y-10">
        {filtered.map((sec) => (
          <section
            key={sec.id}
            id={sec.id}
            className="scroll-mt-24 rounded-2xl border border-slate-200 dark:border-navy-800 bg-white dark:bg-navy-900/60 p-6 space-y-4"
          >
            <div>
              <span className="text-xs font-semibold uppercase tracking-wider text-cyan-600 dark:text-cyan-400">
                {sec.category}
              </span>
              <h2 className="mt-1 text-2xl font-bold text-slate-900 dark:text-white">
                {sec.title}
              </h2>
              <p className="mt-1 text-sm font-medium text-slate-500 dark:text-slate-400">
                {sec.summary}
              </p>
            </div>
            <p className="text-slate-700 dark:text-slate-300 leading-relaxed">
              {sec.body}
            </p>
            {sec.code && (
              <CodeBlock
                code={sec.code.snippet}
                language={sec.code.language}
                title={sec.code.label}
              />
            )}
          </section>
        ))}
      </div>
    </div>
  );
}
