"""Portman — Local Port Manager.

Find it. Inspect it. Free it.
"""

from __future__ import annotations

from portman.core.availability import find_next_port, is_port_free
from portman.core.discovery import list_listeners
from portman.core.inspection import inspect_port
from portman.core.termination import kill_port
from portman.exceptions import (
    ConfigurationError,
    InvalidPortError,
    PermissionDeniedError,
    PortmanError,
    PortNotFoundError,
    PortUnavailableError,
    ProcessIdentityChangedError,
    ProtectedProcessError,
    TerminationFailedError,
)
from portman.models import (
    DoctorReport,
    ExitCode,
    IPFamily,
    KillResult,
    PortInspection,
    ProcessIdentity,
    ProcessSummary,
    Protocol,
    SafetyAssessment,
    SafetyDecision,
    SocketRecord,
    TerminationTargetResult,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "list_listeners",
    "inspect_port",
    "is_port_free",
    "find_next_port",
    "kill_port",
    "PortmanError",
    "InvalidPortError",
    "PortNotFoundError",
    "PermissionDeniedError",
    "ProtectedProcessError",
    "ProcessIdentityChangedError",
    "TerminationFailedError",
    "PortUnavailableError",
    "ConfigurationError",
    "DoctorReport",
    "ExitCode",
    "IPFamily",
    "KillResult",
    "PortInspection",
    "ProcessIdentity",
    "ProcessSummary",
    "Protocol",
    "SafetyAssessment",
    "SafetyDecision",
    "SocketRecord",
    "TerminationTargetResult",
]
