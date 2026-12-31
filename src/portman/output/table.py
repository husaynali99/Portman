"""Rich terminal UI formatters for Portman."""

from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from portman.models import DoctorReport, KillResult, PortInspection, SocketRecord


def build_listeners_table(records: list[SocketRecord]) -> Table:
    """Build a Rich Table for local socket listeners."""
    table = Table(show_header=True, header_style="bold cyan", box=None, pad_edge=False)
    table.add_column("PORT", style="bold white", no_wrap=True)
    table.add_column("PROTO", style="blue", no_wrap=True)
    table.add_column("BIND", style="white")
    table.add_column("PID", style="magenta", no_wrap=True)
    table.add_column("PROCESS", style="green")
    table.add_column("CONTEXT", style="yellow", no_wrap=True)
    table.add_column("STATE", style="dim", no_wrap=True)

    for rec in records:
        pid_str = str(rec.pid) if rec.pid is not None else "-"
        proc_str = rec.process_name or ("unknown" if rec.pid is None else "-")
        if rec.permission_limited and rec.pid is None:
            proc_str = "unknown (restricted)"
        table.add_row(
            str(rec.port),
            rec.protocol.value.upper(),
            rec.bind_address,
            pid_str,
            proc_str,
            rec.context,
            rec.state,
        )
    return table


def render_listeners_table(records: list[SocketRecord], console: Console) -> None:
    """Render listening sockets to the Rich console."""
    if not records:
        console.print("[dim]No matching listening sockets found.[/dim]")
        return
    console.print(build_listeners_table(records))


def render_inspection(inspection: PortInspection, console: Console) -> None:
    """Render detailed port/process inspection."""
    pid_str = str(inspection.pid) if inspection.pid is not None else "unknown"
    ppid_str = str(inspection.ppid) if inspection.ppid is not None else "unavailable"
    uptime_str = (
        f"{inspection.uptime_seconds:.1f}s"
        if inspection.uptime_seconds is not None
        else "unavailable"
    )
    cmdline_str = " ".join(inspection.cmdline) if inspection.cmdline else "unavailable"

    lines = [
        f"[bold]Port:[/bold] {inspection.port} ({inspection.protocol.value.upper()})",
        f"[bold]Bind Addresses:[/bold] {', '.join(inspection.bind_addresses) or 'none'}",
        f"[bold]PID:[/bold] {pid_str}   [bold]PPID:[/bold] {ppid_str}",
        f"[bold]Process:[/bold] {inspection.process_name or 'unavailable'}",
        f"[bold]Executable:[/bold] {inspection.exe or 'unavailable'}",
        f"[bold]Command Line:[/bold] {cmdline_str}",
        f"[bold]Working Dir:[/bold] {inspection.cwd or 'unavailable'}",
        f"[bold]User:[/bold] {inspection.username or 'unavailable'}",
        f"[bold]Started (UTC):[/bold] {inspection.create_time_iso or 'unavailable'}",
        f"[bold]Uptime:[/bold] {uptime_str}",
    ]

    if inspection.parent:
        parent_name = inspection.parent.name or "unknown"
        lines.append(f"[bold]Parent:[/bold] PID {inspection.parent.pid} ({parent_name})")
    if inspection.children:
        child_list = ", ".join(f"{c.pid} ({c.name or 'unknown'})" for c in inspection.children)
        lines.append(f"[bold]Direct Children:[/bold] {child_list}")

    if inspection.process_tree:
        lines.append("[bold]Process Tree:[/bold]")
        for idx, node in enumerate(inspection.process_tree):
            indent = "  " * min(idx, 4)
            marker = "-> " if node.pid == inspection.pid else "   "
            lines.append(f"  {indent}{marker}PID {node.pid}: {node.name or 'unknown'}")

    if inspection.docker_wsl_indicators:
        lines.append(
            f"[bold yellow]Docker/WSL:[/bold yellow] {', '.join(inspection.docker_wsl_indicators)}"
        )
    if inspection.reloader_supervisor_indicators:
        rel_str = ", ".join(inspection.reloader_supervisor_indicators)
        lines.append(f"[bold cyan]Reloader/Supervisor:[/bold cyan] {rel_str}")
    if inspection.permission_limitations:
        lines.append(
            "[bold red]Permission Limitations:[/bold red] "
            + " | ".join(inspection.permission_limitations)
        )
    if inspection.safety:
        safety_color = (
            "red"
            if inspection.safety.hard_blocked
            else ("yellow" if inspection.safety.is_protected else "green")
        )
        safety_label = inspection.safety.decision.value
        reason_text = (
            f" ({'; '.join(inspection.safety.reasons)})" if inspection.safety.reasons else ""
        )
        lines.append(
            f"[bold]Safety Policy:[/bold] "
            f"[{safety_color}]{safety_label}[/{safety_color}]{reason_text}"
        )

    panel = Panel(
        "\n".join(lines),
        title=f"Portman Inspection — Port {inspection.port}",
        border_style="cyan",
    )
    console.print(panel)


def render_kill_result(result: KillResult, console: Console) -> None:
    """Render the outcome of a port termination workflow."""
    style = "green" if result.success else ("yellow" if result.cancelled else "red")
    status_text = Text(result.message, style=f"bold {style}")
    console.print(status_text)
    for target in result.targets:
        state = "terminated" if target.terminated else f"failed ({target.error or 'unknown'})"
        console.print(
            f"  - PID {target.pid} ({target.process_name or 'unknown'}): {target.action} -> {state}"
        )
    for warning in result.warnings:
        console.print(f"[yellow]Warning:[/yellow] {warning}")


def render_doctor(report: DoctorReport, console: Console) -> None:
    """Render environment diagnostic information."""
    lines = [
        f"[bold]Portman Version:[/bold] {report.portman_version}",
        f"[bold]OS:[/bold] {report.os_name} {report.os_release} ({report.machine})",
        f"[bold]Python:[/bold] {report.python_version}",
        f"[bold]psutil:[/bold] {report.psutil_version}",
        f"[bold]Permission Level:[/bold] {report.permission_level}",
        f"[bold]Socket Inspection:[/bold] "
        f"{'available' if report.can_inspect_sockets else 'restricted'}",
        f"[bold]IPv4 Support:[/bold] {'yes' if report.ipv4_supported else 'no'}",
        f"[bold]IPv6 Support:[/bold] {'yes' if report.ipv6_supported else 'no'}",
    ]
    if report.limitations:
        lines.append("[bold yellow]Limitations:[/bold yellow]")
        for item in report.limitations:
            lines.append(f"  - {item}")
    console.print(Panel("\n".join(lines), title="Portman Doctor", border_style="blue"))
