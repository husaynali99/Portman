"""Safety policy evaluation and PID-reuse protection."""

from __future__ import annotations

import contextlib
import os

import psutil

from portman.exceptions import ProcessIdentityChangedError
from portman.models import ProcessIdentity, SafetyAssessment, SafetyDecision
from portman.platforms import get_platform_adapter
from portman.platforms.base import PlatformAdapter


def capture_process_identity(pid: int) -> ProcessIdentity:
    """Capture an immutable identity snapshot for a running process."""
    proc = psutil.Process(pid)
    with proc.oneshot():
        create_time: float | None = None
        name: str | None = None
        exe: str | None = None
        with contextlib.suppress(psutil.AccessDenied, psutil.NoSuchProcess):
            create_time = proc.create_time()
        with contextlib.suppress(psutil.AccessDenied, psutil.NoSuchProcess):
            name = proc.name()
        with contextlib.suppress(psutil.AccessDenied, psutil.NoSuchProcess):
            exe = proc.exe() or None
    return ProcessIdentity(pid=pid, create_time=create_time, name=name, exe=exe)


def verify_process_identity(expected: ProcessIdentity) -> ProcessIdentity:
    """Verify that the live process at expected.pid still matches expected identity."""
    try:
        current = capture_process_identity(expected.pid)
    except psutil.NoSuchProcess as exc:
        raise ProcessIdentityChangedError(expected.pid, "Process no longer exists.") from exc

    if (
        expected.create_time is not None
        and current.create_time is not None
        and abs(expected.create_time - current.create_time) > 0.05
    ):
        raise ProcessIdentityChangedError(
            expected.pid,
            f"Creation time changed ({expected.create_time} -> {current.create_time}); "
            "possible PID reuse.",
        )

    if (
        expected.name is not None
        and current.name is not None
        and expected.name.lower() != current.name.lower()
    ):
        raise ProcessIdentityChangedError(
            expected.pid,
            f"Process name changed ({expected.name!r} -> {current.name!r}); possible PID reuse.",
        )

    if (
        expected.exe is not None
        and current.exe is not None
        and expected.exe.lower() != current.exe.lower()
    ):
        raise ProcessIdentityChangedError(
            expected.pid,
            f"Executable path changed ({expected.exe!r} -> {current.exe!r}); possible PID reuse.",
        )

    return current


def evaluate_safety(
    pid: int | None,
    *,
    name: str | None = None,
    exe: str | None = None,
    cmdline: list[str] | None = None,
    username: str | None = None,
    danger_system: bool = False,
    adapter: PlatformAdapter | None = None,
) -> SafetyAssessment:
    """Evaluate whether a target process may be terminated under safety policies."""
    platform_adapter = adapter or get_platform_adapter()
    reasons: list[str] = []

    if pid is None:
        return SafetyAssessment(
            decision=SafetyDecision.BLOCKED,
            reasons=["Target PID is unknown (insufficient permissions or kernel socket)."],
            is_protected=True,
            hard_blocked=True,
            requires_danger_system=False,
        )

    if pid == os.getpid():
        return SafetyAssessment(
            decision=SafetyDecision.BLOCKED,
            reasons=["Refusing to terminate the running Portman process itself."],
            is_protected=True,
            hard_blocked=True,
            requires_danger_system=False,
        )

    is_protected, hard_blocked, reason = platform_adapter.is_critical_process(
        pid=pid,
        name=name,
        exe=exe,
        cmdline=cmdline or [],
        username=username,
    )
    if reason:
        reasons.append(reason)

    if hard_blocked:
        return SafetyAssessment(
            decision=SafetyDecision.BLOCKED,
            reasons=reasons,
            is_protected=True,
            hard_blocked=True,
            requires_danger_system=False,
        )

    if is_protected:
        if danger_system:
            return SafetyAssessment(
                decision=SafetyDecision.ALLOW,
                reasons=reasons + ["Allowed explicitly via --danger-system."],
                is_protected=True,
                hard_blocked=False,
                requires_danger_system=False,
            )
        return SafetyAssessment(
            decision=SafetyDecision.REQUIRE_DANGER_SYSTEM,
            reasons=reasons + ["Pass --danger-system to override protection for this target."],
            is_protected=True,
            hard_blocked=False,
            requires_danger_system=True,
        )

    return SafetyAssessment(
        decision=SafetyDecision.ALLOW,
        reasons=[],
        is_protected=False,
        hard_blocked=False,
        requires_danger_system=False,
    )
