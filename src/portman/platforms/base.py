"""Abstract base class for OS-specific platform adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod

import psutil


class PlatformAdapter(ABC):
    """Defines OS-specific behavior for process safety, context, and termination."""

    name: str = "generic"

    @abstractmethod
    def is_critical_pid(self, pid: int) -> tuple[bool, bool, str | None]:
        """Return (is_protected, hard_blocked, reason) for a PID."""

    @abstractmethod
    def is_critical_process(
        self,
        pid: int,
        name: str | None,
        exe: str | None,
        cmdline: list[str],
        username: str | None,
    ) -> tuple[bool, bool, str | None]:
        """Return (is_protected, hard_blocked, reason) for process metadata."""

    @abstractmethod
    def detect_docker_wsl_indicators(
        self,
        pid: int | None,
        name: str | None,
        exe: str | None,
        cmdline: list[str],
    ) -> list[str]:
        """Return indicators of Docker, WSL, or container proxy processes."""

    @abstractmethod
    def get_platform_limitations(self, is_elevated: bool) -> list[str]:
        """Return human-readable OS permission/inspection limitations."""

    def terminate_process(self, proc: psutil.Process, *, force: bool = False) -> None:
        """Send a graceful or forced termination signal to a process."""
        if force:
            proc.kill()
        else:
            proc.terminate()
