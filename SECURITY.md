# Security Policy

## Process Termination Safeguards

Portman enforces strict safety policies:

- **Hard-blocked targets**: PID 0, Windows PID 4, Linux/macOS PID 1, `systemd`, `launchd`, core Windows session/kernel processes, and the running Portman process itself cannot be terminated even with `--danger-system` or `--force`.
- **PID-reuse protection**: Process creation time, name, and executable path are captured at inspection time and revalidated immediately before signaling.
- **No automatic privilege escalation**: Portman never invokes `sudo` or UAC automatically.
- **No shell injection**: Portman never invokes `shell=True` or shell command strings for process inspection or termination.
- **Secret redaction**: Diagnostic logs redact common token, password, and API key patterns and never dump environment variables.

## Reporting a Vulnerability

Please do not open public GitHub issues for security vulnerabilities. Report them privately through GitHub Security Advisories on the repository.
