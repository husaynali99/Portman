"""Linux-specific platform adapter."""

from __future__ import annotations

from portman.platforms.base import PlatformAdapter

_HARD_BLOCKED_NAMES = frozenset(
    {
        "systemd",
        "init",
        "kthreadd",
        "ksoftirqd",
        "kworker",
        "migration",
    }
)

_PROTECTED_NAMES = frozenset(
    {
        "systemd-journald",
        "systemd-udevd",
        "systemd-logind",
        "systemd-resolved",
        "systemd-networkd",
        "dbus-daemon",
        "dbus-broker",
        "networkmanager",
        "sshd",
        "dockerd",
        "containerd",
        "polkitd",
        "rsyslogd",
        "cron",
        "crond",
    }
)


class LinuxAdapter(PlatformAdapter):
    """Linux platform adapter supporting systemd, containers, and /proc."""

    name = "linux"

    def is_critical_pid(self, pid: int) -> tuple[bool, bool, str | None]:
        if pid == 0:
            return True, True, "PID 0 is the Linux kernel scheduler and cannot be terminated."
        if pid == 1:
            return (
                True,
                True,
                "PID 1 (init/systemd) is the root OS process and cannot be terminated.",
            )
        return False, False, None

    def is_critical_process(
        self,
        pid: int,
        name: str | None,
        exe: str | None,
        cmdline: list[str],
        username: str | None,
    ) -> tuple[bool, bool, str | None]:
        pid_protected, pid_hard, pid_reason = self.is_critical_pid(pid)
        if pid_protected:
            return pid_protected, pid_hard, pid_reason

        norm_name = (name or "").strip().lower()
        if norm_name in _HARD_BLOCKED_NAMES:
            return (
                True,
                True,
                f"'{name}' is a core Linux init/kernel process and is permanently blocked.",
            )

        if norm_name in _PROTECTED_NAMES:
            return (
                True,
                False,
                f"'{name}' is a protected Linux system daemon.",
            )

        if (username or "").strip() == "root":
            return (
                True,
                False,
                "Process is owned by 'root'.",
            )

        return False, False, None

    def detect_docker_wsl_indicators(
        self,
        pid: int | None,
        name: str | None,
        exe: str | None,
        cmdline: list[str],
    ) -> list[str]:
        indicators: list[str] = []
        joined = " ".join([name or "", exe or "", *cmdline]).lower()
        if any(
            tok in joined for tok in ("docker-proxy", "containerd", "dockerd", "podman", "conmon")
        ):
            indicators.append("Container runtime / port proxy")
        if "wsl" in joined or "microsoft" in joined:
            indicators.append("WSL integration process")
        return indicators

    def get_platform_limitations(self, is_elevated: bool) -> list[str]:
        limitations: list[str] = []
        if not is_elevated:
            limitations.append(
                "Running as non-root user: sockets owned by root or other users may appear "
                "with unknown PID/process metadata due to /proc/<pid>/fd permissions."
            )
        return limitations
