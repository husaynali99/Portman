"""Port validation, socket normalization, and dual-stack deduplication."""

from __future__ import annotations

import socket

from portman.exceptions import InvalidPortError
from portman.models import IPFamily, Protocol, SocketRecord


def validate_port(port: int) -> int:
    """Validate that port is an integer within 1..65535."""
    if isinstance(port, bool) or not isinstance(port, int) or not (1 <= port <= 65535):
        raise InvalidPortError(port if isinstance(port, int) else -1)
    return port


def classify_ip_family(family: int) -> IPFamily:
    """Map a socket address family constant to IPFamily."""
    if family == socket.AF_INET6:
        return IPFamily.IPV6
    return IPFamily.IPV4


def normalize_bind_address(address: str | None, family: IPFamily) -> str:
    """Normalize a socket bind address string."""
    if not address:
        return "::" if family == IPFamily.IPV6 else "0.0.0.0"
    # Strip IPv6 scope IDs like fe80::1%12 only for display? Keep scope if present, strip brackets.
    cleaned = address.strip()
    if cleaned.startswith("[") and cleaned.endswith("]"):
        cleaned = cleaned[1:-1]
    return cleaned


def deduplicate_sockets(records: list[SocketRecord], *, raw: bool = False) -> list[SocketRecord]:
    """Deduplicate exact socket duplicates and optionally merge dual-stack wildcards.

    Never merges sockets with different PIDs or different specific bind addresses.
    """
    seen_exact: set[tuple[int, Protocol, IPFamily, str, int | None, str]] = set()
    unique: list[SocketRecord] = []

    for rec in records:
        key = (rec.port, rec.protocol, rec.family, rec.bind_address, rec.pid, rec.state)
        if key in seen_exact:
            continue
        seen_exact.add(key)
        unique.append(rec)

    if raw:
        return unique

    # Group wildcard listeners (0.0.0.0 and ::) that share the same (port, protocol, pid, state)
    # when pid is known, so dual-stack servers appear cleanly without losing single-stack sockets.
    by_key: dict[tuple[int, Protocol, int | None, str], list[SocketRecord]] = {}
    passthrough: list[SocketRecord] = []

    for rec in unique:
        if rec.pid is not None and rec.bind_address in ("0.0.0.0", "::"):
            group_key = (rec.port, rec.protocol, rec.pid, rec.state)
            by_key.setdefault(group_key, []).append(rec)
        else:
            passthrough.append(rec)

    merged: list[SocketRecord] = list(passthrough)
    for group in by_key.values():
        families = {item.family for item in group}
        if IPFamily.IPV4 in families and IPFamily.IPV6 in families:
            base = group[0]
            merged.append(
                base.model_copy(
                    update={
                        "family": IPFamily.DUAL,
                        "bind_address": "0.0.0.0 / ::",
                        "is_dual_stack": True,
                    }
                )
            )
        else:
            merged.extend(group)

    return merged


def sort_sockets(records: list[SocketRecord]) -> list[SocketRecord]:
    """Return sockets in deterministic order."""
    return sorted(
        records,
        key=lambda r: (
            r.port,
            r.protocol.value,
            r.bind_address,
            r.pid if r.pid is not None else -1,
            r.state,
        ),
    )
