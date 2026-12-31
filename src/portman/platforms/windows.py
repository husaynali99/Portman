"""Windows-specific platform adapter."""

from __future__ import annotations

from portman.platforms.base import PlatformAdapter

_HARD_BLOCKED_NAMES = frozenset(
    {
        "system",
        "system idle process",
        "registry",
        "smss.exe",
        "csrss.exe",
        "wininit.exe",
        "services.exe",
        "lsass.exe",
        "lsaiso.exe",
        "winlogon.exe",
        "fontdrvhost.exe",
        "memory compression",
    }
)

_PROTECTED_NAMES = frozenset(
    {
        "svchost.exe",
        "dwm.exe",
        "spoolsv.exe",
        "explorer.exe",
        "sihost.exe",
        "taskhostw.exe",
        "ctfmon.exe",
        "searchindexer.exe",
        "securityhealthservice.exe",
        "msmpeng.exe",
        "nissrv.exe",
        "wudfhost.exe",
        "audiodg.exe",
        "conhost.exe",
    }
)

_SYSTEM_ACCOUNTS = frozenset(
    {
        "nt authority\\system",
        "nt authority\\local service",
        "nt authority\\network service",
        "local service",
        "network service",
        "system",
    }
)


class WindowsAdapter(PlatformAdapter):
    """Windows 10/11/Server platform adapter."""

    name = "windows"

    def is_critical_pid(self, pid: int) -> tuple[bool, bool, str | None]:
        if pid == 0:
            return True, True, "PID 0 is the Windows System Idle Process and cannot be terminated."
        if pid == 4:
            return True, True, "PID 4 is the Windows NT Kernel (System) and cannot be terminated."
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
        norm_exe = (exe or "").strip().lower()

        if norm_name in _HARD_BLOCKED_NAMES:
            return (
                True,
                True,
                f"'{name}' is a core Windows kernel/session process and is permanently blocked.",
            )

        if norm_name in _PROTECTED_NAMES:
            return (
                True,
                False,
                f"'{name}' is a protected Windows system service/shell process.",
            )

        if (
            norm_exe.startswith("c:\\windows\\system32\\")
            and norm_name.endswith(".exe")
            and (username or "").strip().lower() in _SYSTEM_ACCOUNTS
        ):
            return (
                True,
                False,
                f"'{name}' runs from System32 under a privileged Windows service account.",
            )

        if (username or "").strip().lower() in _SYSTEM_ACCOUNTS:
            return (
                True,
                False,
                f"Process runs under privileged Windows account '{username}'.",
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
        if any(tok in joined for tok in ("com.docker", "docker-proxy", "vpnkit", "docker desktop")):
            indicators.append("Docker Desktop / container port forwarder")
        if any(tok in joined for tok in ("wslhost", "wslrelay", "vmmem", "wsl.exe")):
            indicators.append("WSL2 / Hyper-V network relay")
        return indicators

    def get_platform_limitations(self, is_elevated: bool) -> list[str]:
        limitations: list[str] = []
        if not is_elevated:
            limitations.append(
                "Running without Administrator privileges: system services and elevated "
                "processes may report limited executable/command-line metadata or AccessDenied."
            )
        limitations.append(
            "Windows does not support POSIX SIGTERM; graceful termination sends a process "
            "termination request (TerminateProcess via psutil.terminate())."
        )
        return limitations
