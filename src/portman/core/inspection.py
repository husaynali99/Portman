"""Detailed process and socket inspection for a local port."""

from __future__ import annotations

import time
from datetime import datetime, timezone

import psutil

from portman.core.discovery import list_listeners
from portman.core.normalization import validate_port
from portman.core.safety import evaluate_safety
from portman.exceptions import PortNotFoundError
from portman.models import PortInspection, ProcessSummary, Protocol
from portman.platforms import get_platform_adapter
from portman.platforms.base import PlatformAdapter
from portman.utils.process_tree import (
    get_ancestor_chain,
    get_descendants_safe,
    summarize_process,
)

_RELOADER_PATTERNS: tuple[tuple[str, str], ...] = (
    ("werkzeug", "Werkzeug / Flask debug reloader"),
    ("flask", "Flask development server"),
    ("uvicorn", "Uvicorn ASGI server / reloader"),
    ("gunicorn", "Gunicorn worker/arbiter"),
    ("nodemon", "Nodemon file-watching supervisor"),
    ("watchfiles", "Watchfiles reloader"),
    ("watchdog", "Watchdog reloader"),
    ("pm2", "PM2 process manager"),
    ("supervisord", "Supervisor process manager"),
)


def detect_reloader_supervisor(
    name: str | None,
    cmdline: list[str],
    parent: ProcessSummary | None,
) -> list[str]:
    """Identify reloader or supervisor processes from command-line and parent metadata."""
    indicators: list[str] = []
    joined = " ".join([name or "", *cmdline]).lower()
    for token, label in _RELOADER_PATTERNS:
        if token in joined and label not in indicators:
            indicators.append(label)

    if parent is not None:
        parent_joined = " ".join([parent.name or "", *parent.cmdline]).lower()
        for token, label in _RELOADER_PATTERNS:
            if token in parent_joined:
                parent_label = f"Parent process: {label} (PID {parent.pid})"
                if parent_label not in indicators:
                    indicators.append(parent_label)
    return indicators


def inspect_port(
    port: int,
    protocol: str = "tcp",
    *,
    adapter: PlatformAdapter | None = None,
) -> PortInspection:
    """Inspect the process and socket bindings occupying a local port."""
    validate_port(port)
    platform_adapter = adapter or get_platform_adapter()
    proto_enum = Protocol.UDP if protocol.lower() == "udp" else Protocol.TCP

    listeners = list_listeners(
        port=port, protocol=proto_enum.value, raw=True, adapter=platform_adapter
    )
    if not listeners:
        raise PortNotFoundError(port, proto_enum.value)

    bind_addresses = sorted({rec.bind_address for rec in listeners})
    primary = next((rec for rec in listeners if rec.pid is not None), listeners[0])
    pid = primary.pid

    if pid is None:
        safety = evaluate_safety(None, adapter=platform_adapter)
        return PortInspection(
            port=port,
            protocol=proto_enum,
            bind_addresses=bind_addresses,
            pid=None,
            process_name=None,
            permission_limitations=[
                "Owning PID is unavailable (insufficient OS privileges or kernel-owned socket)."
            ],
            safety=safety,
        )

    limitations: list[str] = []
    ppid: int | None = None
    process_name: str | None = primary.process_name
    exe: str | None = None
    cmdline: list[str] = []
    cwd: str | None = None
    username: str | None = None
    create_time: float | None = None
    create_time_iso: str | None = None
    uptime_seconds: float | None = None
    parent: ProcessSummary | None = None
    children: list[ProcessSummary] = []
    process_tree: list[ProcessSummary] = []

    try:
        proc = psutil.Process(pid)
        with proc.oneshot():
            try:
                ppid = proc.ppid()
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                limitations.append("Unable to read parent PID (AccessDenied).")
            try:
                process_name = proc.name()
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                limitations.append("Unable to read process name (AccessDenied).")
            try:
                exe = proc.exe() or None
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                limitations.append("Unable to read executable path (AccessDenied).")
            try:
                cmdline = proc.cmdline()
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                limitations.append("Unable to read command line (AccessDenied).")
            try:
                cwd = proc.cwd() or None
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                limitations.append("Unable to read working directory (AccessDenied).")
            try:
                username = proc.username()
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                limitations.append("Unable to read process owner username (AccessDenied).")
            try:
                create_time = proc.create_time()
                create_time_iso = datetime.fromtimestamp(create_time, tz=timezone.utc).isoformat()
                uptime_seconds = max(0.0, round(time.time() - create_time, 2))
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                limitations.append("Unable to read process creation time (AccessDenied).")

        ancestors = get_ancestor_chain(proc)
        if ancestors:
            parent = ancestors[0]

        descendants = get_descendants_safe(proc)
        for child in descendants:
            summary = summarize_process(child)
            if summary.ppid == pid:
                children.append(summary)

        target_summary = summarize_process(proc)
        process_tree = (
            list(reversed(ancestors))
            + [target_summary]
            + [summarize_process(d) for d in descendants]
        )
    except psutil.NoSuchProcess:
        limitations.append(f"Process PID {pid} exited during inspection.")
    except psutil.AccessDenied:
        limitations.append(f"Access denied inspecting PID {pid}; run with elevated privileges.")

    docker_wsl = platform_adapter.detect_docker_wsl_indicators(pid, process_name, exe, cmdline)
    reloaders = detect_reloader_supervisor(process_name, cmdline, parent)
    safety = evaluate_safety(
        pid,
        name=process_name,
        exe=exe,
        cmdline=cmdline,
        username=username,
        adapter=platform_adapter,
    )

    return PortInspection(
        port=port,
        protocol=proto_enum,
        bind_addresses=bind_addresses,
        pid=pid,
        ppid=ppid,
        process_name=process_name,
        exe=exe,
        cmdline=cmdline,
        cwd=cwd,
        username=username,
        create_time=create_time,
        create_time_iso=create_time_iso,
        uptime_seconds=uptime_seconds,
        parent=parent,
        children=children,
        process_tree=process_tree,
        docker_wsl_indicators=docker_wsl,
        reloader_supervisor_indicators=reloaders,
        permission_limitations=limitations,
        safety=safety,
    )
