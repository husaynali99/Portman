export interface SimPortState {
  port5000Occupied: boolean;
}

export interface SimOutput {
  lines: string[];
  explanation: string;
  nextState: SimPortState;
  clear?: boolean;
}

export const INITIAL_SIM_STATE: SimPortState = {
  port5000Occupied: true,
};

export function runSimulatedCommand(
  rawInput: string,
  state: SimPortState
): SimOutput {
  const cmd = rawInput.trim().replace(/\s+/g, " ");
  const lower = cmd.toLowerCase();

  if (!cmd) {
    return { lines: [], explanation: "Type a command or click a preset.", nextState: state };
  }

  if (lower === "clear") {
    return {
      lines: [],
      explanation: "Cleared simulated terminal output.",
      nextState: state,
      clear: true,
    };
  }

  if (lower === "help") {
    return {
      lines: [
        "Simulated Portman CLI commands:",
        "  portman ls           List simulated local listening sockets",
        "  portman who 5000     Inspect simulated Flask/Werkzeug process on port 5000",
        "  portman kill 5000    Safely terminate simulated process on port 5000",
        "  portman free 5000    Check whether port 5000 is free (exit code 0 or 1)",
        "  portman next 8000    Find next available port starting at 8000",
        "  portman doctor       Show simulated environment diagnostics",
        "  portman version      Display Portman version",
        "  reset                Restore simulated port 5000 process",
        "  clear                Clear terminal output",
      ],
      explanation:
        "This browser terminal uses deterministic simulated data and never inspects or modifies your real machine.",
      nextState: state,
    };
  }

  if (lower === "reset") {
    return {
      lines: ["[sim] Restored simulated Flask server on port 5000 (PID 24812)."],
      explanation: "Reset the simulated port table back to its initial state.",
      nextState: { port5000Occupied: true },
    };
  }

  if (lower === "portman version") {
    return {
      lines: ["portman 0.1.0"],
      explanation: "Displays the installed Portman CLI version.",
      nextState: state,
    };
  }

  if (lower === "portman ls") {
    const rows = [
      "PORT   PROTO  BIND          PID     PROCESS      CONTEXT   STATE",
      "3000   TCP    0.0.0.0 / ::  18420   node         local     LISTEN",
    ];
    if (state.port5000Occupied) {
      rows.push(
        "5000   TCP    127.0.0.1     24812   python       reloader  LISTEN"
      );
    }
    rows.push(
      "5432   TCP    127.0.0.1     1104    postgres     local     LISTEN",
      "8080   TCP    0.0.0.0       9310    docker-proxy docker    LISTEN"
    );
    return {
      lines: rows,
      explanation:
        "portman ls enumerates IPv4/IPv6 listeners, merges dual-stack wildcards (3000), and tags reloader/Docker context.",
      nextState: state,
    };
  }

  if (lower === "portman who 5000") {
    if (!state.port5000Occupied) {
      return {
        lines: ["Error: No active TCP listener found on port 5000. (exit code 1)"],
        explanation:
          "When no process occupies the requested port, portman who exits with code 1. Run 'reset' to restore it.",
        nextState: state,
      };
    }
    return {
      lines: [
        "╭───────── Portman Inspection — Port 5000 ─────────╮",
        "│ Port: 5000 (TCP)                                 │",
        "│ Bind Addresses: 127.0.0.1                        │",
        "│ PID: 24812   PPID: 24801                         │",
        "│ Process: python                                  │",
        "│ Executable: /usr/local/bin/python3.12            │",
        "│ Command Line: python -m flask run --debug        │",
        "│ Working Dir: /workspace/api-service              │",
        "│ Reloader/Supervisor: Werkzeug / Flask reloader   │",
        "│ Safety Policy: allow                             │",
        "╰──────────────────────────────────────────────────╯",
      ],
      explanation:
        "portman who <port> inspects metadata, parent/child tree, reloader indicators, and safety status without fabricating unavailable fields.",
      nextState: state,
    };
  }

  if (lower === "portman kill 5000" || lower === "portman kill 5000 --yes") {
    if (!state.port5000Occupied) {
      return {
        lines: ["Error: No active TCP listener found on port 5000. (exit code 1)"],
        explanation:
          "Port 5000 is already free in the simulation. Run 'reset' to test killing it again.",
        nextState: state,
      };
    }
    return {
      lines: [
        "Target: port 5000 (TCP) -> PID 24812 (python)",
        "Verifying process identity (PID 24812, create_time=1735654120.4)...",
        "Sending graceful termination signal...",
        "Port 5000 (TCP) is now free.",
        "  - PID 24812 (python): terminate -> terminated",
      ],
      explanation:
        "portman kill captures process creation time to prevent PID reuse, applies safety policies, terminates gracefully, and polls for up to 3s.",
      nextState: { port5000Occupied: false },
    };
  }

  if (lower === "portman free 5000") {
    if (state.port5000Occupied) {
      return {
        lines: ["(no stdout; exit code = 1 — Occupied)"],
        explanation:
          "portman free is silent by default for shell scripting: exit code 0 = Free, 1 = Occupied, 2 = Permission denied, 3 = Safety restricted.",
        nextState: state,
      };
    }
    return {
      lines: ["(no stdout; exit code = 0 — Free)"],
      explanation:
        "Port 5000 is free in the simulation, so portman free exits with 0.",
      nextState: state,
    };
  }

  if (lower === "portman next 8000") {
    return {
      lines: [
        "8000",
        "Note: availability check is point-in-time and does not reserve this port.",
      ],
      explanation:
        "portman next validates the port range and binds test sockets to find the next available port without claiming reservation.",
      nextState: state,
    };
  }

  if (lower === "portman doctor") {
    return {
      lines: [
        "Portman Version: 0.1.0",
        "OS: Simulated Linux 6.8 (x86_64)",
        "Python: 3.12.10 | psutil: 6.1.0",
        "Permission Level: Standard user",
        "Socket Inspection: available | IPv4: yes | IPv6: yes",
      ],
      explanation:
        "portman doctor reports OS, Python/psutil versions, privilege level, IPv4/IPv6 support, and platform limitations.",
      nextState: state,
    };
  }

  return {
    lines: [
      `Unknown simulated command: '${cmd}'`,
      "Type 'help' to see supported simulated commands.",
    ],
    explanation:
      "Only simulated Portman demo commands are available in the browser sandbox.",
    nextState: state,
  };
}
