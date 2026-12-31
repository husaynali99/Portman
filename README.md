# Portman

**Local Port Manager — Find it. Inspect it. Free it.**

Portman is a fast, cross-platform developer utility and Python library for discovering, inspecting, and safely terminating processes occupying local network ports on **Windows**, **Linux**, and **macOS**.

---

## Features

- **Cross-platform socket discovery**: IPv4, IPv6, TCP, UDP, and accurate dual-stack wildcard merging (`--raw` for unmerged sockets).
- **Deep process inspection**: PID, PPID, executable path, command line, working directory, uptime, parent/child tree, Docker/WSL proxy indicators, and reloader/supervisor detection (Flask, Werkzeug, Uvicorn, Gunicorn, Nodemon).
- **Safety-first termination**:
  - Interactive confirmation by default (`--yes` to skip).
  - PID-reuse protection (captures and revalidates `create_time`, process name, and executable path).
  - Hard-blocks PID 0, Windows PID 4, Linux/macOS PID 1, `systemd`, `launchd`, critical Windows services, and the Portman process itself.
  - `--force` never bypasses safety policies; `--tree` never blindly kills unrelated parent shells.
  - Polls for up to 3 seconds and detects immediate respawns.
- **Automation ready**: Clean ANSI-free `--json` and `--tsv` outputs, scriptable `portman free <port>` exit codes, and `portman next <start_port>`.
- **Reusable Python library**: Typed public API (`list_listeners`, `inspect_port`, `is_port_free`, `find_next_port`, `kill_port`) with zero CLI side effects.

---

## Installation

### From PyPI (when published)

```bash
pip install portman
# or isolated CLI install:
pipx install portman
uv tool install portman
```

### From Source (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .[dev]
```

### From Source (Windows CMD)

```cmd
python -m venv .venv
.\.venv\Scripts\activate.bat
pip install -e .[dev]
```

### From Source (Linux / macOS)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
```

---

## Quick Start

```bash
# List local listening TCP sockets
portman ls

# Filter by port or include UDP
portman ls --port 5000
portman ls --proto all
portman ls --json
portman ls --tsv

# Inspect a process occupying a port
portman who 5000
portman who 5000 --json

# Safely free a port
portman kill 5000
portman kill 5000 --tree --force --yes

# Check if a port is free (silent; uses exit codes)
portman free 5000

# Find the next available TCP port (point-in-time check; does not reserve)
portman next 8000

# Environment diagnostics & live watch
portman doctor
portman watch --interval 1.0
```

### Sample `portman ls` Output

```text
PORT   PROTO  BIND          PID     PROCESS      CONTEXT   STATE
3000   TCP    0.0.0.0 / ::  18420   node         local     LISTEN
5000   TCP    127.0.0.1     24812   python       reloader  LISTEN
8080   TCP    0.0.0.0       9310    docker-proxy docker    LISTEN
```

---

## Python API

```python
from portman import (
    find_next_port,
    inspect_port,
    is_port_free,
    kill_port,
    list_listeners,
)

listeners = list_listeners()
details = inspect_port(5000)
available = is_port_free(5000)
next_port = find_next_port(8000)
result = kill_port(port=5000, force=False, tree=False)
```

---

## Exit Codes

| Code | Meaning |
| --- | --- |
| `0` | Success / Port is free (`portman free`) |
| `1` | Port is occupied, not found, or termination failed |
| `2` | Permission denied |
| `3` | Blocked by safety policy (protected OS process) |
| `4` | Invalid input (e.g. port outside `1..65535`) |
| `5` | Cancelled by user |

---

## Supported Operating Systems & Known Limitations

- **Windows 10 / 11 / Server**: Standard users may encounter `AccessDenied` when inspecting elevated services. Graceful termination uses `TerminateProcess` via `psutil`.
- **Linux**: Non-root users may see `unknown` PIDs for sockets owned by root or other users due to `/proc/<pid>/fd` permissions.
- **macOS**: System Integrity Protection (SIP) restricts inspecting or signaling Apple-signed binaries even under `sudo`.

Run `portman doctor` to inspect capabilities and limitations on your host.

---

## Testing & Verification

```bash
ruff check src tests
mypy src
pytest --cov=portman
```

### Website (Next.js)

```bash
cd website
npm ci
npm run build
npm run dev
```

---

## Documentation & Policies

- [Contributing Guide](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [License (MIT)](LICENSE)
