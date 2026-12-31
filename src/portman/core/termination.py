"""Safe, identity-verified process termination for local ports."""

from __future__ import annotations

import time

import psutil

from portman.core.discovery import list_listeners
from portman.core.inspection import inspect_port
from portman.core.normalization import validate_port
from portman.core.safety import (
    capture_process_identity,
    evaluate_safety,
    verify_process_identity,
)
from portman.exceptions import (
    PermissionDeniedError,
    PortNotFoundError,
    ProcessIdentityChangedError,
    ProtectedProcessError,
)
from portman.models import (
    KillResult,
    ProcessIdentity,
    Protocol,
    SafetyDecision,
    TerminationTargetResult,
)
from portman.platforms import get_platform_adapter
from portman.platforms.base import PlatformAdapter
from portman.utils.logging import get_logger
from portman.utils.process_tree import get_descendants_safe

logger = get_logger("portman.termination")


def _poll_port_release(
    port: int,
    protocol: str,
    timeout: float,
    poll_interval: float,
    expected_identities: dict[int, ProcessIdentity],
    adapter: PlatformAdapter,
) -> tuple[bool, bool, int | None, str | None]:
    """Poll until the port is released or timeout expires.

    Returns:
        (port_released, respawn_detected, new_owner_pid, new_owner_name)
    """
    deadline = time.monotonic() + max(0.0, timeout)
    while True:
        listeners = list_listeners(port=port, protocol=protocol, raw=True, adapter=adapter)
        if not listeners:
            return True, False, None, None

        for rec in listeners:
            if rec.pid is not None and rec.pid not in expected_identities:
                return False, True, rec.pid, rec.process_name
            if rec.pid is not None and rec.pid in expected_identities:
                try:
                    verify_process_identity(expected_identities[rec.pid])
                except ProcessIdentityChangedError as exc:
                    # If the process already exited while the kernel is still tearing down
                    # its socket, keep polling rather than mistaking teardown for a respawn.
                    if "no longer exists" not in exc.reason.lower():
                        return False, True, rec.pid, rec.process_name

        if time.monotonic() >= deadline:
            primary = listeners[0]
            return False, False, primary.pid, primary.process_name
        time.sleep(poll_interval)


def _terminate_single_target(
    identity: ProcessIdentity,
    *,
    force: bool,
    adapter: PlatformAdapter,
) -> TerminationTargetResult:
    """Revalidate identity and send terminate/kill signal to one process."""
    try:
        verify_process_identity(identity)
    except ProcessIdentityChangedError as exc:
        if "no longer exists" in exc.reason.lower():
            return TerminationTargetResult(
                pid=identity.pid,
                process_name=identity.name,
                action="already_exited",
                terminated=True,
                forced=force,
            )
        return TerminationTargetResult(
            pid=identity.pid,
            process_name=identity.name,
            action="aborted_identity_mismatch",
            terminated=False,
            forced=force,
            error=str(exc),
        )

    try:
        proc = psutil.Process(identity.pid)
        adapter.terminate_process(proc, force=force)
        return TerminationTargetResult(
            pid=identity.pid,
            process_name=identity.name,
            action="kill" if force else "terminate",
            terminated=True,
            forced=force,
        )
    except psutil.NoSuchProcess:
        return TerminationTargetResult(
            pid=identity.pid,
            process_name=identity.name,
            action="already_exited",
            terminated=True,
            forced=force,
        )
    except psutil.AccessDenied as exc:
        return TerminationTargetResult(
            pid=identity.pid,
            process_name=identity.name,
            action="kill" if force else "terminate",
            terminated=False,
            forced=force,
            error=f"Access denied: {exc}",
        )


def kill_port(
    port: int,
    *,
    protocol: str = "tcp",
    force: bool = False,
    tree: bool = False,
    danger_system: bool = False,
    timeout: float = 3.0,
    poll_interval: float = 0.15,
    dry_run: bool = False,
    adapter: PlatformAdapter | None = None,
) -> KillResult:
    """Safely terminate the process(es) occupying a local port.

    Steps:
        1. Discover and inspect the process occupying the port.
        2. Capture immutable process identity (PID + creation time + name + exe).
        3. Evaluate safety policies (never bypasses hard-blocked OS processes).
        4. Optionally collect descendant processes when tree=True (never kills parents).
        5. Revalidate process identity right before signaling.
        6. Gracefully terminate and poll the port for up to `timeout` seconds.
        7. Escalate to forced kill only if `force=True` and the port remains occupied.
        8. Detect respawn / new port ownership and report final state.
    """
    validate_port(port)
    platform_adapter = adapter or get_platform_adapter()
    proto_enum = Protocol.UDP if protocol.lower() == "udp" else Protocol.TCP

    inspection = inspect_port(port, protocol=proto_enum.value, adapter=platform_adapter)
    if inspection.pid is None:
        raise ProtectedProcessError(
            f"Port {port} is occupied by an unknown PID "
            "(insufficient permissions or kernel socket).",
            pid=None,
            hard_blocked=True,
        )

    safety = evaluate_safety(
        inspection.pid,
        name=inspection.process_name,
        exe=inspection.exe,
        cmdline=inspection.cmdline,
        username=inspection.username,
        danger_system=danger_system,
        adapter=platform_adapter,
    )
    if safety.decision == SafetyDecision.BLOCKED:
        raise ProtectedProcessError(
            " ".join(safety.reasons) or f"PID {inspection.pid} is blocked by safety policy.",
            pid=inspection.pid,
            process_name=inspection.process_name,
            hard_blocked=True,
        )
    if safety.decision == SafetyDecision.REQUIRE_DANGER_SYSTEM:
        raise ProtectedProcessError(
            " ".join(safety.reasons)
            or (
                f"PID {inspection.pid} is a protected system process. "
                "Pass --danger-system to override."
            ),
            pid=inspection.pid,
            process_name=inspection.process_name,
            hard_blocked=False,
        )

    warnings: list[str] = []
    if inspection.reloader_supervisor_indicators and not tree:
        warnings.append(
            "Reloader/supervisor detected ("
            + ", ".join(inspection.reloader_supervisor_indicators)
            + "). Process may respawn; consider --tree or stopping the supervisor."
        )

    # Capture target identities (descendants first, then primary process).
    target_identities: list[ProcessIdentity] = []
    try:
        root_proc = psutil.Process(inspection.pid)
        if tree:
            for desc in reversed(get_descendants_safe(root_proc)):
                try:
                    desc_id = capture_process_identity(desc.pid)
                    desc_safety = evaluate_safety(
                        desc_id.pid,
                        name=desc_id.name,
                        exe=desc_id.exe,
                        danger_system=danger_system,
                        adapter=platform_adapter,
                    )
                    if desc_safety.decision == SafetyDecision.ALLOW:
                        target_identities.append(desc_id)
                    else:
                        warnings.append(
                            f"Skipped protected descendant PID {desc_id.pid} ({desc_id.name})."
                        )
                except psutil.NoSuchProcess:
                    continue
        target_identities.append(capture_process_identity(inspection.pid))
    except psutil.NoSuchProcess as exc:
        raise PortNotFoundError(port, proto_enum.value) from exc
    except psutil.AccessDenied as exc:
        raise PermissionDeniedError(
            f"Access denied capturing identity for PID {inspection.pid}."
        ) from exc

    if dry_run:
        return KillResult(
            port=port,
            protocol=proto_enum,
            success=True,
            port_released=False,
            targets=[
                TerminationTargetResult(
                    pid=ident.pid,
                    process_name=ident.name,
                    action="dry_run",
                    terminated=False,
                )
                for ident in target_identities
            ],
            message=(
                f"Dry run: would terminate {len(target_identities)} process(es) on port {port}."
            ),
            warnings=warnings,
        )

    identity_map = {ident.pid: ident for ident in target_identities}
    results: list[TerminationTargetResult] = []
    for ident in target_identities:
        res = _terminate_single_target(ident, force=False, adapter=platform_adapter)
        results.append(res)
        logger.info(
            "Sent graceful termination",
            extra={
                "portman_fields": {
                    "port": port,
                    "pid": ident.pid,
                    "action": res.action,
                    "terminated": res.terminated,
                }
            },
        )

    if any(r.error and "Access denied" in r.error for r in results) and not any(
        r.terminated for r in results
    ):
        raise PermissionDeniedError(
            f"Access denied terminating PID {inspection.pid} on port {port}."
        )

    released, respawned, new_pid, new_name = _poll_port_release(
        port, proto_enum.value, timeout, poll_interval, identity_map, platform_adapter
    )

    # Escalate to forced kill only if --force is enabled and port is still held by same process.
    if not released and not respawned and force:
        forced_results: list[TerminationTargetResult] = []
        for ident in target_identities:
            forced_res = _terminate_single_target(ident, force=True, adapter=platform_adapter)
            forced_results.append(forced_res)
        results = forced_results
        released, respawned, new_pid, new_name = _poll_port_release(
            port,
            proto_enum.value,
            min(timeout, 1.5),
            poll_interval,
            identity_map,
            platform_adapter,
        )

    partial = any(r.terminated for r in results) and any(not r.terminated for r in results)
    if respawned:
        msg = (
            f"Original process on port {port} exited, but a new process "
            f"(PID {new_pid}, {new_name or 'unknown'}) immediately occupied the port."
        )
        return KillResult(
            port=port,
            protocol=proto_enum,
            success=False,
            port_released=False,
            respawn_detected=True,
            new_owner_pid=new_pid,
            new_owner_name=new_name,
            partial=partial,
            targets=results,
            message=msg,
            warnings=warnings,
        )

    if released:
        msg = f"Port {port} ({proto_enum.value.upper()}) is now free."
        return KillResult(
            port=port,
            protocol=proto_enum,
            success=True,
            port_released=True,
            partial=partial,
            targets=results,
            message=msg,
            warnings=warnings,
        )

    msg = f"Port {port} ({proto_enum.value.upper()}) is still occupied after {timeout:.1f}s."
    if not force:
        msg += " Retry with --force to escalate termination."
    return KillResult(
        port=port,
        protocol=proto_enum,
        success=False,
        port_released=False,
        new_owner_pid=new_pid,
        new_owner_name=new_name,
        partial=partial,
        targets=results,
        message=msg,
        warnings=warnings,
    )
