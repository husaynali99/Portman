"use client";

import { CopyButton } from "./CopyButton";

interface CodeBlockProps {
  code: string;
  language?: string;
  title?: string;
}

export function CodeBlock({ code, language = "bash", title }: CodeBlockProps) {
  return (
    <div className="overflow-hidden rounded-xl border border-slate-200 dark:border-navy-700 bg-slate-950 text-slate-100">
      <div className="flex items-center justify-between border-b border-navy-800 bg-navy-900 px-4 py-2">
        <div className="flex items-center gap-2 text-xs text-slate-400">
          <span className="font-mono uppercase tracking-wider text-cyan-400">
            {language}
          </span>
          {title && <span>• {title}</span>}
        </div>
        <CopyButton text={code} label={`Copy ${title || language} snippet`} />
      </div>
      <pre className="overflow-x-auto p-4 text-sm font-mono leading-relaxed">
        <code>{code}</code>
      </pre>
    </div>
  );
}
