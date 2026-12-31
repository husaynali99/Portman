"""Custom exceptions for Portman."""

from __future__ import annotations


class PortmanError(Exception):
    """Base exception for all Portman errors."""


class InvalidPortError(PortmanError, ValueError):
    """Raised when a port number is outside the valid 1..65535 range."""

    def __init__(self, port: int, message: str | None = None) -> None:
        self.port = port
        super().__init__(message or f"Invalid port {port}: must be between 1 and 65535.")


class PortNotFoundError(PortmanError):
    """Raised when no listening socket or process is found on the requested port."""

    def __init__(self, port: int, protocol: str = "tcp") -> None:
        self.port = port
        self.protocol = protocol
        super().__init__(f"No active {protocol.upper()} listener found on port {port}.")


class PermissionDeniedError(PortmanError, PermissionError):
    """Raised when the current user lacks OS permissions to inspect or signal a target."""

    def __init__(self, message: str = "Insufficient permissions for this operation.") -> None:
        super().__init__(message)


class ProtectedProcessError(PortmanError):
    """Raised when a safety policy blocks termination of a critical or protected process."""

    def __init__(
        self,
        message: str,
        *,
        pid: int | None = None,
        process_name: str | None = None,
        hard_blocked: bool = False,
    ) -> None:
        self.pid = pid
        self.process_name = process_name
        self.hard_blocked = hard_blocked
        super().__init__(message)


class ProcessIdentityChangedError(PortmanError):
    """Raised when a target PID's identity changed between discovery and termination."""

    def __init__(
        self, pid: int, reason: str = "Process identity mismatch (possible PID reuse)."
    ) -> None:
        self.pid = pid
        self.reason = reason
        super().__init__(f"Aborted operation on PID {pid}: {reason}")


class TerminationFailedError(PortmanError):
    """Raised when process termination fails or the port remains occupied."""


class PortUnavailableError(PortmanError):
    """Raised when no available port can be found in the requested range."""


class ConfigurationError(PortmanError):
    """Raised when configuration loading or saving fails."""
