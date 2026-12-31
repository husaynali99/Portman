"""Port availability checking and next-free-port discovery."""

from __future__ import annotations

import contextlib
import errno
import socket

from portman.core.discovery import list_listeners
from portman.core.normalization import validate_port
from portman.exceptions import PermissionDeniedError, PortUnavailableError


def check_ipv4_support() -> bool:
    """Return True if IPv4 sockets can be created on this host."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM):
            return True
    except OSError:
        return False


def check_ipv6_support() -> bool:
    """Return True if IPv6 sockets can be created on this host."""
    if not socket.has_ipv6:
        return False
    try:
        with socket.socket(socket.AF_INET6, socket.SOCK_STREAM):
            return True
    except OSError:
        return False


def _can_bind_socket(family: int, sock_type: int, host: str, port: int) -> bool:
    """Attempt to bind a socket to (host, port) to test OS availability."""
    with socket.socket(family, sock_type) as sock:
        if family == socket.AF_INET6:
            with contextlib.suppress(OSError):
                sock.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
        try:
            sock.bind((host, port))
            return True
        except PermissionError as exc:
            raise PermissionDeniedError(f"Permission denied binding to {host}:{port}.") from exc
        except OSError as exc:
            if exc.errno in (errno.EACCES, errno.EPERM):
                raise PermissionDeniedError(f"Permission denied binding to {host}:{port}.") from exc
            return False


def is_port_free(port: int, protocol: str = "tcp") -> bool:
    """Check whether a local port appears free.

    Note: Availability checks are point-in-time and do not reserve the port.
    """
    validate_port(port)
    proto_norm = protocol.lower()
    if proto_norm not in ("tcp", "udp"):
        raise ValueError(f"Unsupported protocol '{protocol}'. Expected 'tcp' or 'udp'.")

    # Check active listeners first (fast and catches sockets we might not bind against).
    try:
        listeners = list_listeners(port=port, protocol=proto_norm, raw=True)
        if listeners:
            return False
    except PermissionDeniedError:
        pass

    sock_type = socket.SOCK_DGRAM if proto_norm == "udp" else socket.SOCK_STREAM

    if check_ipv4_support():
        if not _can_bind_socket(socket.AF_INET, sock_type, "127.0.0.1", port):
            return False
        if not _can_bind_socket(socket.AF_INET, sock_type, "0.0.0.0", port):
            return False

    return not (
        check_ipv6_support() and not _can_bind_socket(socket.AF_INET6, sock_type, "::1", port)
    )


def find_next_port(
    start_port: int = 8000,
    *,
    end_port: int = 65535,
    protocol: str = "tcp",
) -> int:
    """Find the next available local port starting at start_port.

    Note: This performs a point-in-time check and does not reserve the returned port.
    """
    validate_port(start_port)
    validate_port(end_port)
    if start_port > end_port:
        raise ValueError(f"start_port ({start_port}) must be <= end_port ({end_port}).")

    for candidate in range(start_port, end_port + 1):
        try:
            if is_port_free(candidate, protocol=protocol):
                return candidate
        except PermissionDeniedError:
            continue

    raise PortUnavailableError(
        f"No available {protocol.upper()} port found between {start_port} and {end_port}."
    )
