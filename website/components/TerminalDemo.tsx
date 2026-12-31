"use client";

import { RotateCcw, Terminal } from "lucide-react";
import React, { useState } from "react";
import {
  INITIAL_SIM_STATE,
  runSimulatedCommand,
  SimPortState,
} from "@/lib/terminal-sim";

interface HistoryEntry {
  command: string;
  lines: string[];
  explanation: string;
}

const PRESETS = [
  "portman ls",
  "portman who 5000",
  "portman kill 5000",
  "portman free 5000",
  "portman next 8000",
];

export function TerminalDemo({ compact = false }: { compact?: boolean }) {
  const [simState, setSimState] = useState<SimPortState>(INITIAL_SIM_STATE);
  const [input, setInput] = useState("");
  const [history, setHistory] = useState<HistoryEntry[]>(() => {
    const initial = runSimulatedCommand("portman ls", INITIAL_SIM_STATE);
    return [
      {
        command: "portman ls",
        lines: initial.lines,
        explanation: initial.explanation,
      },
    ];
  });

  const execute = (cmd: string) => {
    const res = runSimulatedCommand(cmd, simState);
    setSimState(res.nextState);
    if (res.clear) {
      setHistory([]);
      return;
    }
    setHistory((prev) => [
      ...prev,
      { command: cmd, lines: res.lines, explanation: res.explanation },
    ]);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;
    execute(input);
    setInput("");
  };

  const handleReset = () => {
    const res = runSimulatedCommand("reset", simState);
    setSimState(res.nextState);
    setHistory([
      {
        command: "reset",
        lines: res.lines,
        explanation: res.explanation,
      },
    ]);
  };

  const latestExplanation =
    history.length > 0
      ? history[history.length - 1].explanation
      : "Run a simulated command above to see how Portman behaves.";

  return (
    <div className="rounded-2xl border border-slate-200 dark:border-navy-700 bg-navy-950 text-slate-100 shadow-xl overflow-hidden">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-navy-800 bg-navy-900 px-4 py-2.5">
        <div className="flex items-center gap-2 text-xs font-medium text-slate-300">
          <Terminal className="h-4 w-4 text-cyan-400" />
          <span>Interactive Terminal Demo</span>
          <span className="rounded-full bg-amber-500/15 px-2 py-0.5 text-[11px] font-semibold text-amber-300 border border-amber-500/30">
            Simulated Data
          </span>
        </div>
        <button
          type="button"
          onClick={handleReset}
          className="inline-flex items-center gap-1 rounded-md border border-navy-700 px-2 py-1 text-xs text-slate-300 hover:border-cyan-500 hover:text-cyan-400 transition-colors"
        >
          <RotateCcw className="h-3 w-3" />
          Reset
        </button>
      </div>

      <div className="flex flex-wrap gap-2 border-b border-navy-800 bg-navy-900/50 px-4 py-2">
        {PRESETS.map((preset) => (
          <button
            key={preset}
            type="button"
            onClick={() => execute(preset)}
            className="rounded-md bg-navy-800 px-2.5 py-1 font-mono text-xs text-cyan-300 hover:bg-navy-700 transition-colors"
          >
            {preset}
          </button>
        ))}
      </div>

      <div
        className={`overflow-y-auto p-4 font-mono text-xs sm:text-sm space-y-3 ${
          compact ? "max-h-72" : "max-h-96"
        }`}
      >
        {history.map((entry, idx) => (
          <div key={idx} className="space-y-1">
            <div className="text-cyan-400">
              <span className="text-slate-500">$ </span>
              {entry.command}
            </div>
            {entry.lines.map((line, lIdx) => (
              <div
                key={lIdx}
                className="whitespace-pre text-slate-200 leading-relaxed"
              >
                {line}
              </div>
            ))}
          </div>
        ))}
      </div>

      <form
        onSubmit={handleSubmit}
        className="flex items-center gap-2 border-t border-navy-800 bg-navy-900/70 px-4 py-2.5"
      >
        <span className="font-mono text-sm text-cyan-400">$</span>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type a command (e.g. portman who 5000) or 'help'"
          aria-label="Simulated terminal command input"
          className="w-full bg-transparent font-mono text-sm text-white placeholder-slate-500 focus:outline-none"
        />
        <button
          type="submit"
          className="rounded-md bg-cyan-500 px-3 py-1 text-xs font-semibold text-navy-950 hover:bg-cyan-400 transition-colors"
        >
          Run
        </button>
      </form>

      <div className="border-t border-navy-800 bg-navy-900 px-4 py-2 text-xs text-slate-300">
        <span className="font-semibold text-cyan-400">Behavior note: </span>
        {latestExplanation}
      </div>
    </div>
  );
}
