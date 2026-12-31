"""Typer CLI application for Portman."""

from __future__ import annotations

import json
import platform
import sys
import time
from typing import Literal

import psutil
import typer
from rich.console import Console
from rich.live import Live

from portman import __version__
from portman.config import PortmanConfig, get_config_path, load_config, save_config
from portman.core.availability import (
    check_ipv4_support,
    check_ipv6_support,
    find_next_port,
    is_port_free,
)
from portman.core.discovery import list_listeners
from portman.core.inspection import inspect_port
from portman.core.normalization import validate_port
from portman.core.safety import evaluate_safety
from portman.core.termination import kill_port
from portman.exceptions import (
    ConfigurationError,
    InvalidPortError,
    PermissionDeniedError,
    PortmanError,
    PortNotFoundError,
    PortUnavailableError,
    ProtectedProcessError,
)
from portman.models import DoctorReport, ExitCode, KillResult, SafetyDecision
from portman.output.json import format_model_json, format_sockets_json
from portman.output.table import (
    build_listeners_table,
    render_doctor,
    render_inspection,
    render_kill_result,
    render_listeners_table,
)
from portman.output.tsv import format_sockets_tsv
from portman.platforms import get_platform_adapter
from portman.utils.permissions import get_permission_level, is_process_elevated

app = typer.Typer(
    name="portman",
    help="Portman — Local Port Manager. Find it. Inspect it. Free it.",
    no_args_is_help=True,
    add_completion=False,
)
config_app = typer.Typer(help="Display and manage Portman configuration.")
app.add_typer(config_app, name="config")

stdout_console = Console()
stderr_console = Console(stderr=True)


def _exit_with_error(message: str, code: ExitCode) -> None:
    stderr_console.print(f"[red]Error:[/red] {message}")
    raise typer.Exit(code=int(code))


@app.command("ls")
def cmd_ls(
    port: int | None = typer.Option(None, "--port", "-p", help="Filter by port number."),
    proto: str = typer.Option("tcp", "--proto", help="Protocol filter: tcp, udp, or all."),
    udp: bool = typer.Option(False, "--udp", help="Include UDP sockets alongside TCP."),
    raw: bool = typer.Option(False, "--raw", help="Show raw sockets without dual-stack merging."),
    json_out: bool = typer.Option(False, "--json", help="Emit machine-readable JSON output."),
    tsv_out: bool = typer.Option(False, "--tsv", help="Emit tab-separated values output."),
) -> None:
    """List local listening TCP sockets (and optionally UDP sockets)."""
    if json_out and tsv_out:
        _exit_with_error("Cannot combine --json and --tsv.", ExitCode.INVALID_INPUT)

    try:
        records = list_listeners(port=port, protocol=proto, raw=raw, include_udp=udp)
    except InvalidPortError as exc:
        _exit_with_error(str(exc), ExitCode.INVALID_INPUT)
    except PermissionDeniedError as exc:
        _exit_with_error(str(exc), ExitCode.PERMISSION_DENIED)
    except ValueError as exc:
        _exit_with_error(str(exc), ExitCode.INVALID_INPUT)

    if json_out:
        typer.echo(format_sockets_json(records))
        return
    if tsv_out:
        typer.echo(format_sockets_tsv(records))
        return
    render_listeners_table(records, stdout_console)


@app.command("who")
def cmd_who(
    port: int = typer.Argument(..., help="Port number to inspect (1-65535)."),
    proto: str = typer.Option("tcp", "--proto", help="Protocol: tcp or udp."),
    json_out: bool = typer.Option(False, "--json", help="Emit machine-readable JSON output."),
) -> None:
    """Display detailed process information for a port."""
    try:
        inspection = inspect_port(port, protocol=proto)
    except InvalidPortError as exc:
        _exit_with_error(str(exc), ExitCode.INVALID_INPUT)
    except PortNotFoundError as exc:
        _exit_with_error(str(exc), ExitCode.OCCUPIED)
    except PermissionDeniedError as exc:
        _exit_with_error(str(exc), ExitCode.PERMISSION_DENIED)

    if json_out:
        typer.echo(format_model_json(inspection))
        return
    render_inspection(inspection, stdout_console)


@app.command("kill")
def cmd_kill(
    port: int = typer.Argument(..., help="Port number whose occupying process should be stopped."),
    proto: str = typer.Option("tcp", "--proto", help="Protocol: tcp or udp."),
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip interactive confirmation prompt."),
    force: bool = typer.Option(False, "--force", "-f", help="Escalate to hard kill if needed."),
    tree: bool = typer.Option(False, "--tree", "-t", help="Also terminate descendant processes."),
    danger_system: bool = typer.Option(
        False,
        "--danger-system",
        help="Allow terminating eligible protected system processes.",
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="Preview targets without terminating."),
    timeout: float = typer.Option(3.0, "--timeout", help="Seconds to wait for port release."),
    json_out: bool = typer.Option(False, "--json", help="Emit machine-readable JSON output."),
) -> None:
    """Safely terminate the process occupying a local port."""
    try:
        inspection = inspect_port(port, protocol=proto)
    except InvalidPortError as exc:
        _exit_with_error(str(exc), ExitCode.INVALID_INPUT)
    except PortNotFoundError as exc:
        _exit_with_error(str(exc), ExitCode.OCCUPIED)
    except PermissionDeniedError as exc:
        _exit_with_error(str(exc), ExitCode.PERMISSION_DENIED)

    safety = evaluate_safety(
        inspection.pid,
        name=inspection.process_name,
        exe=inspection.exe,
        cmdline=inspection.cmdline,
        username=inspection.username,
        danger_system=danger_system,
    )
    if safety.decision != SafetyDecision.ALLOW:
        _exit_with_error(" ".join(safety.reasons), ExitCode.SAFETY_RESTRICTED)

    if not yes and not dry_run:
        if not json_out:
            stdout_console.print(
                f"Target: port [bold]{port}[/bold] ({proto.upper()}) -> "
                f"PID [magenta]{inspection.pid}[/magenta] "
                f"([green]{inspection.process_name or 'unknown'}[/green])"
            )
            if tree and inspection.children:
                stdout_console.print(
                    f"Process tree mode enabled ({len(inspection.children)} direct child(ren))."
                )
        confirmed = typer.confirm(
            f"Terminate PID {inspection.pid} ({inspection.process_name or 'unknown'})?",
            default=False,
        )
        if not confirmed:
            cancelled = KillResult(
                port=port,
                protocol=inspection.protocol,
                success=False,
                cancelled=True,
                message="Operation cancelled by user.",
            )
            if json_out:
                typer.echo(format_model_json(cancelled))
            else:
                render_kill_result(cancelled, stdout_console)
            raise typer.Exit(code=int(ExitCode.CANCELLED))

    try:
        result = kill_port(
            port,
            protocol=proto,
            force=force,
            tree=tree,
            danger_system=danger_system,
            timeout=timeout,
            dry_run=dry_run,
        )
    except ProtectedProcessError as exc:
        _exit_with_error(str(exc), ExitCode.SAFETY_RESTRICTED)
    except PermissionDeniedError as exc:
        _exit_with_error(str(exc), ExitCode.PERMISSION_DENIED)
    except PortmanError as exc:
        _exit_with_error(str(exc), ExitCode.OCCUPIED)

    if json_out:
        typer.echo(format_model_json(result))
    else:
        render_kill_result(result, stdout_console)

    if not result.success:
        raise typer.Exit(code=int(ExitCode.OCCUPIED))


@app.command("free")
def cmd_free(
    port: int = typer.Argument(..., help="Port number to check (1-65535)."),
    proto: str = typer.Option("tcp", "--proto", help="Protocol: tcp or udp."),
) -> None:
    """Check whether a port is free (silent; uses exit codes for scripting)."""
    try:
        validate_port(port)
        free = is_port_free(port, protocol=proto)
    except InvalidPortError as exc:
        _exit_with_error(str(exc), ExitCode.INVALID_INPUT)
    except PermissionDeniedError:
        raise typer.Exit(code=int(ExitCode.PERMISSION_DENIED)) from None
    except ValueError as exc:
        _exit_with_error(str(exc), ExitCode.INVALID_INPUT)

    if free:
        raise typer.Exit(code=int(ExitCode.OK))

    # Check if occupied by a protected process -> ExitCode.SAFETY_RESTRICTED.
    try:
        inspection = inspect_port(port, protocol=proto)
        if inspection.safety and inspection.safety.is_protected:
            raise typer.Exit(code=int(ExitCode.SAFETY_RESTRICTED))
    except PortmanError:
        pass
    raise typer.Exit(code=int(ExitCode.OCCUPIED))


@app.command("next")
def cmd_next(
    start_port: int = typer.Argument(8000, help="Starting port to search from."),
    end_port: int = typer.Option(65535, "--end-port", help="Upper port bound."),
    proto: str = typer.Option("tcp", "--proto", help="Protocol: tcp or udp."),
    json_out: bool = typer.Option(False, "--json", help="Emit JSON output."),
) -> None:
    """Find the next available local port (point-in-time check; does not reserve)."""
    try:
        candidate = find_next_port(start_port, end_port=end_port, protocol=proto)
    except (InvalidPortError, ValueError) as exc:
        _exit_with_error(str(exc), ExitCode.INVALID_INPUT)
    except PortUnavailableError as exc:
        _exit_with_error(str(exc), ExitCode.OCCUPIED)

    if json_out:
        typer.echo(
            json.dumps(
                {
                    "port": candidate,
                    "protocol": proto.lower(),
                    "reserved": False,
                    "note": "Point-in-time availability check only; port is not reserved.",
                },
                indent=2,
            )
        )
        return

    typer.echo(str(candidate))
    stderr_console.print(
        "[dim]Note: availability check is point-in-time and does not reserve this port.[/dim]"
    )


@app.command("doctor")
def cmd_doctor(
    json_out: bool = typer.Option(False, "--json", help="Emit JSON diagnostic report."),
) -> None:
    """Diagnose OS, Python, psutil, permissions, and socket capabilities."""
    adapter = get_platform_adapter()
    elevated = is_process_elevated()
    can_inspect = True
    limitations = adapter.get_platform_limitations(elevated)
    try:
        list_listeners(protocol="tcp")
    except PermissionDeniedError as exc:
        can_inspect = False
        limitations.append(str(exc))

    report = DoctorReport(
        os_name=platform.system(),
        os_release=platform.release(),
        os_version=platform.version(),
        machine=platform.machine(),
        python_version=platform.python_version(),
        psutil_version=psutil.__version__,
        portman_version=__version__,
        is_elevated=elevated,
        permission_level=get_permission_level(),
        can_inspect_sockets=can_inspect,
        ipv4_supported=check_ipv4_support(),
        ipv6_supported=check_ipv6_support(),
        limitations=limitations,
    )
    if json_out:
        typer.echo(format_model_json(report))
        return
    render_doctor(report, stdout_console)


@app.command("version")
def cmd_version(
    json_out: bool = typer.Option(False, "--json", help="Emit JSON version info."),
) -> None:
    """Display the installed Portman version."""
    if json_out:
        typer.echo(json.dumps({"name": "portman", "version": __version__}, indent=2))
        return
    typer.echo(f"portman {__version__}")


@config_app.command("path")
def cmd_config_path() -> None:
    """Show the configuration file path."""
    typer.echo(str(get_config_path()))


@config_app.command("show")
def cmd_config_show() -> None:
    """Show current configuration."""
    try:
        cfg = load_config()
    except ConfigurationError as exc:
        _exit_with_error(str(exc), ExitCode.OCCUPIED)
    typer.echo(cfg.model_dump_json(indent=2))


@config_app.command("set")
def cmd_config_set(
    key: str = typer.Argument(..., help="Configuration key."),
    value: str = typer.Argument(..., help="New value."),
) -> None:
    """Update a configuration key and persist it."""
    try:
        cfg = load_config()
        data = cfg.model_dump()
        if key not in data:
            _exit_with_error(f"Unknown configuration key '{key}'.", ExitCode.INVALID_INPUT)
        current_val = data[key]
        if isinstance(current_val, float):
            data[key] = float(value)
        else:
            data[key] = value
        updated = PortmanConfig.model_validate(data)
        saved_path = save_config(updated)
        typer.echo(f"Updated {key}={data[key]} in {saved_path}")
    except (ValueError, ConfigurationError) as exc:
        _exit_with_error(str(exc), ExitCode.INVALID_INPUT)


@config_app.command("reset")
def cmd_config_reset() -> None:
    """Reset configuration to defaults."""
    saved_path = save_config(PortmanConfig())
    typer.echo(f"Reset configuration to defaults at {saved_path}")


@app.command("completion")
def cmd_completion(
    shell: Literal["powershell", "bash", "zsh"] = typer.Argument(
        ..., help="Target shell: powershell, bash, or zsh."
    ),
) -> None:
    """Print shell completion setup instructions."""
    if shell == "powershell":
        typer.echo(
            "# PowerShell completion for portman\n"
            "# Add to your $PROFILE:\n"
            "Register-ArgumentCompleter -Native -CommandName portman -ScriptBlock {\n"
            "    param($wordToComplete, $commandAst, $cursorPosition)\n"
            "    @('ls', 'who', 'kill', 'free', 'next', 'doctor', "
            "'version', 'config', 'completion', 'watch') |\n"
            '        Where-Object { $_ -like "$wordToComplete*" } |\n'
            "        ForEach-Object {\n"
            "            [System.Management.Automation.CompletionResult]::new("
            "$_, $_, 'ParameterValue', $_)\n"
            "        }\n"
            "}"
        )
    elif shell == "bash":
        typer.echo(
            "# Bash completion for portman\n"
            "# Add to ~/.bashrc:\n"
            "_portman_completions() {\n"
            "    local cur=${COMP_WORDS[COMP_CWORD]}\n"
            '    local cmds="ls who kill free next doctor version config completion watch"\n'
            '    COMPREPLY=( $(compgen -W "$cmds" -- "$cur") )\n'
            "}\n"
            "complete -F _portman_completions portman"
        )
    else:
        typer.echo(
            "# Zsh completion for portman\n"
            "# Add to ~/.zshrc:\n"
            "_portman() {\n"
            "    local -a commands\n"
            "    commands=('ls:List sockets' 'who:Inspect port' "
            "'kill:Stop process' 'free:Check port' "
            "'next:Find next free port' 'doctor:Diagnostics' 'version:Show version' "
            "'config:Manage config' 'completion:Shell completion' 'watch:Monitor ports')\n"
            "    _describe 'command' commands\n"
            "}\n"
            "compdef _portman portman"
        )


@app.command("watch")
def cmd_watch(
    port: int | None = typer.Option(None, "--port", "-p", help="Filter by port."),
    proto: str = typer.Option("tcp", "--proto", help="Protocol: tcp, udp, or all."),
    interval: float = typer.Option(1.0, "--interval", "-n", help="Refresh interval in seconds."),
    iterations: int | None = typer.Option(
        None, "--iterations", help="Optional max refresh cycles before exiting."
    ),
) -> None:
    """Continuously monitor local port occupancy (Ctrl+C to exit)."""
    if interval < 0.2:
        _exit_with_error("Interval must be at least 0.2 seconds.", ExitCode.INVALID_INPUT)

    count = 0
    try:
        with Live(console=stdout_console, refresh_per_second=4, screen=False) as live:
            while True:
                records = list_listeners(port=port, protocol=proto)
                table = build_listeners_table(records)
                table.title = f"Portman Watch ({proto.upper()}) — Ctrl+C to stop"
                live.update(table)
                count += 1
                if iterations is not None and count >= iterations:
                    break
                time.sleep(interval)
    except KeyboardInterrupt:
        stdout_console.print("\n[dim]Stopped watching.[/dim]")
    except (InvalidPortError, ValueError) as exc:
        _exit_with_error(str(exc), ExitCode.INVALID_INPUT)
    except PermissionDeniedError as exc:
        _exit_with_error(str(exc), ExitCode.PERMISSION_DENIED)


def app_entry() -> None:
    """Console script entry point."""
    try:
        app()
    except KeyboardInterrupt:
        sys.exit(int(ExitCode.CANCELLED))
