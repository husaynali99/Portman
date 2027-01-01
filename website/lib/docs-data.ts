export interface DocSection {
  id: string;
  title: string;
  category: string;
  summary: string;
  body: string;
  code?: {
    label: string;
    language: string;
    snippet: string;
  };
}

export const DOC_SECTIONS: DocSection[] = [
  {
    id: "getting-started",
    title: "Getting Started",
    category: "Core",
    summary: "Install Portman from PyPI or source and run your first socket inspection.",
    body: "Portman requires Python 3.10+ and runs locally on Windows, Linux, and macOS with zero network calls. Start by listing active TCP listeners, inspecting a specific port, or finding the next free port for a dev server.",
    code: {
      label: "Quick Start",
      language: "bash",
      snippet: "pip install portman\nportman ls\nportman who 5000\nportman free 5000",
    },
  },
  {
    id: "command-reference",
    title: "Command Reference & CLI Options",
    category: "CLI",
    summary: "Complete reference for ls, who, kill, free, next, doctor, config, completion, and watch.",
    body: "Every command supports deterministic behavior and clear error handling. Use --json or --tsv on listing/inspection commands for automation pipelines without ANSI escape codes.",
    code: {
      label: "CLI Commands",
      language: "bash",
      snippet:
        "portman ls [--port PORT] [--proto tcp|udp|all] [--udp] [--raw] [--json] [--tsv]\n" +
        "portman who <port> [--proto tcp|udp] [--json]\n" +
        "portman kill <port> [--yes] [--force] [--tree] [--danger-system] [--dry-run] [--json]\n" +
        "portman free <port> [--proto tcp|udp]\n" +
        "portman next <start_port> [--end-port 65535] [--proto tcp|udp] [--json]\n" +
        "portman doctor [--json]\n" +
        "portman watch [--port PORT] [--interval 1.0]",
    },
  },
  {
    id: "exit-codes",
    title: "Exit Codes",
    category: "CLI",
    summary: "Script-friendly exit codes for portman free and destructive commands.",
    body: "0 = Success / Free. 1 = Occupied or Port not found / Termination failed. 2 = Permission denied. 3 = Safety restriction (protected OS process). 4 = Invalid input (port outside 1..65535). 5 = Cancelled by user.",
    code: {
      label: "Bash Scripting Example",
      language: "bash",
      snippet:
        "if portman free 5000; then\n" +
        '  echo "Port 5000 is free"\n' +
        "else\n" +
        '  echo "Port 5000 is unavailable (exit $?)"\n' +
        "fi",
    },
  },
  {
    id: "json-schemas",
    title: "JSON & TSV Schemas",
    category: "Automation",
    summary: "Stable machine-readable output contracts for CI and tooling.",
    body: "JSON output emits Pydantic-validated objects with no terminal styling. TSV output always begins with the header PORT\\tPROTO\\tBIND\\tPID\\tPROCESS\\tCONTEXT\\tSTATE and uses '-' for unknown PIDs.",
    code: {
      label: "Sample JSON Output (portman ls --json)",
      language: "json",
      snippet:
        '[\n' +
        '  {\n' +
        '    "port": 5000,\n' +
        '    "protocol": "tcp",\n' +
        '    "family": "ipv4",\n' +
        '    "bind_address": "127.0.0.1",\n' +
        '    "pid": 24812,\n' +
        '    "process_name": "python",\n' +
        '    "context": "reloader",\n' +
        '    "state": "LISTEN",\n' +
        '    "permission_limited": false,\n' +
        '    "is_dual_stack": false\n' +
        '  }\n' +
        ']',
    },
  },
  {
    id: "python-api",
    title: "Python Library API",
    category: "Library",
    summary: "Embed Portman directly in Python scripts, test harnesses, and dev tools.",
    body: "All core functions live in portman.core and are re-exported from the top-level portman package. Library functions never print to stdout or prompt interactively.",
    code: {
      label: "Python API Usage",
      language: "python",
      snippet:
        "from portman import list_listeners, inspect_port, is_port_free, find_next_port, kill_port\n\n" +
        "listeners = list_listeners()\n" +
        "details = inspect_port(5000)\n" +
        "available = is_port_free(5000)\n" +
        "port = find_next_port(8000)\n" +
        "result = kill_port(port=5000, force=False, tree=False)",
    },
  },
  {
    id: "security-model",
    title: "Security & Safety Model",
    category: "Security",
    summary: "PID-reuse protection, hard-blocked OS kernels, and confirmation defaults.",
    body: "Portman captures PID + creation time + executable path before termination and revalidates them immediately before signaling. PID 0, Windows PID 4, Linux/macOS PID 1, systemd, launchd, and core kernel processes are permanently blocked even with --danger-system. --force never bypasses safety policies, and --tree never kills parent processes.",
    code: {
      label: "Safe Preview Mode",
      language: "bash",
      snippet: "portman kill 5000 --dry-run",
    },
  },
  {
    id: "platform-limitations",
    title: "Platform Differences & Limitations",
    category: "Platforms",
    summary: "Windows, Linux, and macOS socket visibility and termination semantics.",
    body: "On Windows, standard users may see AccessDenied for system service metadata and graceful termination uses TerminateProcess. On Linux, non-root users may see unknown PIDs for sockets owned by other users. On macOS, System Integrity Protection (SIP) restricts inspection of Apple-signed binaries even under sudo.",
  },
  {
    id: "troubleshooting",
    title: "Troubleshooting",
    category: "Support",
    summary: "Diagnosing permission errors, reloader respawns, and Docker/WSL proxies.",
    body: "Run 'portman doctor' to inspect privilege level, IPv4/IPv6 support, and OS limitations. If a Flask, Uvicorn, or Nodemon server respawns after kill, pass --tree or stop the parent supervisor.",
    code: {
      label: "Run Diagnostics",
      language: "bash",
      snippet: "portman doctor",
    },
  },
];
