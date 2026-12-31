"""Cross-platform local socket discovery."""

from __future__ import annotations

import socket
from typing import Literal

import psutil

from portman.core.normalization import (
    classify_ip_family,
    deduplicate_sockets,
    normalize_bind_address,
    sort_sockets,
    validate_port,
)
from portman.exceptions import PermissionDeniedError
from portman.models import Protocol, SocketRecord
from portman.platforms import get_platform_adapter
from portman.platforms.base import PlatformAdapter

_RELOADER_TOKENS = (
    "werkzeug",
    "flask",
    "uvicorn",
    "gunicorn",
    "nodemon",
    "watchfiles",
    "watchdog",
    "reload",
)


def _infer_context(
    pid: int | None,
    name: str | None,
    exe: str | None,
    cmdline: list[str],
    adapter: PlatformAdapter,
) -> str:
    if pid is None:
        return "unknown"
    is_prot, hard, _ = adapter.is_critical_process(pid, name, exe, cmdline, None)
    if is_prot or hard:
        return "system"
    indicators = adapter.detect_docker_wsl_indicators(pid, name, exe, cmdline)
    if indicators:
        joined = " ".join(indicators).lower()
        return "wsl" if "wsl" in joined else "docker"
    joined_cmd = " ".join([name or "", *cmdline]).lower()
    if any(tok in joined_cmd for tok in _RELOADER_TOKENS):
        return "reloader"
    return "local"


def _get_process_meta_cached(
    pid: int | None,
    cache: dict[int, tuple[str | None, str, bool]],
    adapter: PlatformAdapter,
) -> tuple[str | None, str, bool]:
    if pid is None:
        return None, "unknown", True
    if pid in cache:
        return cache[pid]

    name: str | None = None
    exe: str | None = None
    cmdline: list[str] = []
    permission_limited = False

    try:
        proc = psutil.Process(pid)
        with proc.oneshot():
            try:
                name = proc.name()
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                permission_limited = True
            try:
                exe = proc.exe() or None
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                permission_limited = True
            try:
                cmdline = proc.cmdline()
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                permission_limited = True
    except psutil.NoSuchProcess:
        cache[pid] = (None, "unknown", False)
        return cache[pid]
    except psutil.AccessDenied:
        permission_limited = True

    context = _infer_context(pid, name, exe, cmdline, adapter)
    cache[pid] = (name, context, permission_limited)
    return cache[pid]


def _collect_connections_fallback(kind: str) -> list[psutil._common.sconn]:
    """Fallback per-process socket enumeration when system-wide net_connections is denied."""
    results: list[psutil._common.sconn] = []
    for proc in psutil.process_iter(["pid"]):
        try:
            conns = proc.net_connections(kind=kind)
        except (psutil.AccessDenied, psutil.NoSuchProcess, psutil.ZombieProcess):
            continue
        for conn in conns:
            # Attach pid if missing on per-process sconn
            if getattr(conn, "pid", None) is None:
                results.append(
                    psutil._common.sconn(
                        fd=conn.fd,
                        family=conn.family,
                        type=conn.type,
                        laddr=conn.laddr,
                        raddr=conn.raddr,
                        status=conn.status,
                        pid=proc.pid,
                    )
                )
            else:
                results.append(conn)
    return results


def list_listeners(
    port: int | None = None,
    protocol: Literal["tcp", "udp", "all"] | str = "tcp",
    *,
    raw: bool = False,
    include_udp: bool = False,
    adapter: PlatformAdapter | None = None,
) -> list[SocketRecord]:
    """Discover local listening TCP sockets and/or bound UDP sockets.

    Args:
        port: Optional port filter (1..65535).
        protocol: 'tcp', 'udp', or 'all'.
        raw: If True, skip dual-stack wildcard merging and return raw socket rows.
        include_udp: Convenience flag to include UDP alongside TCP.
        adapter: Optional PlatformAdapter override (useful for testing).
    """
    if port is not None:
        validate_port(port)

    proto_norm = protocol.lower()
    if include_udp and proto_norm == "tcp":
        proto_norm = "all"

    if proto_norm not in ("tcp", "udp", "all"):
        raise ValueError(f"Unsupported protocol '{protocol}'. Expected 'tcp', 'udp', or 'all'.")

    kind = "inet" if proto_norm == "all" else proto_norm
    platform_adapter = adapter or get_platform_adapter()

    try:
        connections = psutil.net_connections(kind=kind)
    except (psutil.AccessDenied, RuntimeError) as exc:
        connections = _collect_connections_fallback(kind)
        if not connections:
            raise PermissionDeniedError(
                "Permission denied while enumerating network sockets. "
                "Try running with elevated privileges."
            ) from exc

    pid_cache: dict[int, tuple[str | None, str, bool]] = {}
    records: list[SocketRecord] = []

    for conn in connections:
        if conn.family not in (socket.AF_INET, socket.AF_INET6):
            continue
        if not conn.laddr:
            continue

        sock_proto = Protocol.UDP if conn.type == socket.SOCK_DGRAM else Protocol.TCP
        if proto_norm == "tcp" and sock_proto != Protocol.TCP:
            continue
        if proto_norm == "udp" and sock_proto != Protocol.UDP:
            continue

        state = conn.status or ("NONE" if sock_proto == Protocol.UDP else "UNKNOWN")
        if sock_proto == Protocol.TCP and state != psutil.CONN_LISTEN:
            continue

        local_port = conn.laddr.port
        if port is not None and local_port != port:
            continue

        ip_family = classify_ip_family(conn.family)
        bind_addr = normalize_bind_address(conn.laddr.ip, ip_family)
        proc_name, context, perm_limited = _get_process_meta_cached(
            conn.pid, pid_cache, platform_adapter
        )

        records.append(
            SocketRecord(
                port=local_port,
                protocol=sock_proto,
                family=ip_family,
                bind_address=bind_addr,
                pid=conn.pid,
                process_name=proc_name,
                context=context,
                state=state,
                permission_limited=perm_limited,
            )
        )

    deduped = deduplicate_sockets(records, raw=raw)
    return sort_sockets(deduped)
