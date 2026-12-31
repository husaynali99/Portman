"""Typed Pydantic data models and enums for Portman."""

from __future__ import annotations

from enum import Enum, IntEnum

from pydantic import BaseModel, Field


class Protocol(str, Enum):
    """Supported transport protocols."""

    TCP = "tcp"
    UDP = "udp"


class IPFamily(str, Enum):
    """IP address family for a socket binding."""

    IPV4 = "ipv4"
    IPV6 = "ipv6"
    DUAL = "dual"


class SafetyDecision(str, Enum):
    """Outcome of a safety policy evaluation for a target process."""

    ALLOW = "allow"
    REQUIRE_DANGER_SYSTEM = "require_danger_system"
    BLOCKED = "blocked"


class ExitCode(IntEnum):
    """Standardized CLI exit codes."""

    OK = 0
    OCCUPIED = 1
    PERMISSION_DENIED = 2
    SAFETY_RESTRICTED = 3
    INVALID_INPUT = 4
    CANCELLED = 5


class ProcessIdentity(BaseModel):
    """Immutable snapshot of process identity used to prevent PID-reuse races."""

    pid: int
    create_time: float | None = None
    name: str | None = None
    exe: str | None = None


class SocketRecord(BaseModel):
    """Normalized representation of a local listening/bound socket."""

    port: int
    protocol: Protocol
    family: IPFamily
    bind_address: str
    pid: int | None = None
    process_name: str | None = None
    context: str = "local"
    state: str = "LISTEN"
    permission_limited: bool = False
    is_dual_stack: bool = False


class ProcessSummary(BaseModel):
    """Lightweight summary of a process in a hierarchy."""

    pid: int
    ppid: int | None = None
    name: str | None = None
    exe: str | None = None
    cmdline: list[str] = Field(default_factory=list)
    create_time: float | None = None
    status: str | None = None
    username: str | None = None
    permission_limited: bool = False


class SafetyAssessment(BaseModel):
    """Safety evaluation result for terminating a process."""

    decision: SafetyDecision
    reasons: list[str] = Field(default_factory=list)
    is_protected: bool = False
    hard_blocked: bool = False
    requires_danger_system: bool = False


class PortInspection(BaseModel):
    """Detailed inspection report for a process occupying a local port."""

    port: int
    protocol: Protocol = Protocol.TCP
    bind_addresses: list[str] = Field(default_factory=list)
    pid: int | None = None
    ppid: int | None = None
    process_name: str | None = None
    exe: str | None = None
    cmdline: list[str] = Field(default_factory=list)
    cwd: str | None = None
    username: str | None = None
    create_time: float | None = None
    create_time_iso: str | None = None
    uptime_seconds: float | None = None
    parent: ProcessSummary | None = None
    children: list[ProcessSummary] = Field(default_factory=list)
    process_tree: list[ProcessSummary] = Field(default_factory=list)
    docker_wsl_indicators: list[str] = Field(default_factory=list)
    reloader_supervisor_indicators: list[str] = Field(default_factory=list)
    permission_limitations: list[str] = Field(default_factory=list)
    safety: SafetyAssessment | None = None


class TerminationTargetResult(BaseModel):
    """Outcome for an individual PID targeted during termination."""

    pid: int
    process_name: str | None = None
    action: str = "terminate"
    terminated: bool = False
    forced: bool = False
    error: str | None = None


class KillResult(BaseModel):
    """Full result of a port termination workflow."""

    port: int
    protocol: Protocol = Protocol.TCP
    success: bool = False
    port_released: bool = False
    respawn_detected: bool = False
    new_owner_pid: int | None = None
    new_owner_name: str | None = None
    cancelled: bool = False
    partial: bool = False
    targets: list[TerminationTargetResult] = Field(default_factory=list)
    message: str = ""
    warnings: list[str] = Field(default_factory=list)


class DoctorReport(BaseModel):
    """Environment and capability diagnostic report."""

    os_name: str
    os_release: str
    os_version: str
    machine: str
    python_version: str
    psutil_version: str
    portman_version: str
    is_elevated: bool
    permission_level: str
    can_inspect_sockets: bool
    ipv4_supported: bool
    ipv6_supported: bool
    limitations: list[str] = Field(default_factory=list)
