"""Additional unit tests for availability, safety, termination, and CLI rendering."""

from __future__ import annotations

import errno

import psutil
import pytest
from rich.console import Console
from tests.conftest import FakeProcess
from typer.testing import CliRunner

from portman.cli import app
from portman.core.availability import (
    check_ipv4_support,
    check_ipv6_support,
    find_next_port,
    is_port_free,
)
from portman.core.safety import verify_process_identity
from portman.core.termination import kill_port
from portman.exceptions import (
    PermissionDeniedError,
    PortUnavailableError,
    ProcessIdentityChangedError,
    ProtectedProcessError,
)
from portman.models import (
    DoctorReport,
    KillResult,
    PortInspection,
    ProcessIdentity,
    ProcessSummary,
    Protocol,
    SafetyAssessment,
    SafetyDecision,
    TerminationTargetResult,
)
from portman.output.table import render_doctor, render_inspection, render_kill_result

runner = CliRunner()


@pytest.mark.unit
def test_availability_with_mocked_sockets(mocker) -> None:
    mocker.patch("portman.core.availability.list_listeners", return_value=[])
    mocker.patch("portman.core.availability.check_ipv4_support", return_value=True)
    mocker.patch("portman.core.availability.check_ipv6_support", return_value=True)
    mocker.patch("portman.core.availability._can_bind_socket", return_value=True)

    assert is_port_free(8000) is True
    assert find_next_port(8000, end_port=8005) == 8000


@pytest.mark.unit
def test_availability_permission_denied_and_unavailable(mocker) -> None:
    mocker.patch("portman.core.availability.list_listeners", return_value=[])
    mocker.patch("portman.core.availability.check_ipv4_support", return_value=True)
    mocker.patch("portman.core.availability.check_ipv6_support", return_value=False)

    fake_sock = mocker.MagicMock()
    fake_sock.__enter__.return_value = fake_sock
    fake_sock.bind.side_effect = OSError(errno.EACCES, "denied")
    mocker.patch("socket.socket", return_value=fake_sock)

    with pytest.raises(PermissionDeniedError):
        is_port_free(80)

    with pytest.raises(PortUnavailableError):
        find_next_port(80, end_port=81)


@pytest.mark.unit
def test_availability_socket_support_checks(mocker) -> None:
    assert isinstance(check_ipv4_support(), bool)
    assert isinstance(check_ipv6_support(), bool)
    mocker.patch("socket.socket", side_effect=OSError("no family"))
    assert check_ipv4_support() is False
    assert check_ipv6_support() is False


@pytest.mark.unit
def test_verify_process_identity_name_and_exe_mismatch(mocker) -> None:
    expected = ProcessIdentity(pid=123, create_time=100.0, name="node", exe="/usr/bin/node")
    mocker.patch(
        "psutil.Process",
        return_value=FakeProcess(123, create_time=100.0, name="python", exe="/usr/bin/node"),
    )
    with pytest.raises(ProcessIdentityChangedError):
        verify_process_identity(expected)

    mocker.patch(
        "psutil.Process",
        return_value=FakeProcess(123, create_time=100.0, name="node", exe="/usr/bin/other"),
    )
    with pytest.raises(ProcessIdentityChangedError):
        verify_process_identity(expected)

    mocker.patch("psutil.Process", side_effect=psutil.NoSuchProcess(123))
    with pytest.raises(ProcessIdentityChangedError):
        verify_process_identity(expected)


@pytest.mark.unit
def test_kill_port_unknown_pid_and_dry_run(mocker, make_sconn) -> None:
    mocker.patch("psutil.net_connections", return_value=[make_sconn(5000, pid=None)])
    with pytest.raises(ProtectedProcessError):
        kill_port(5000)

    proc = FakeProcess(4040, name="uvicorn", cmdline=["uvicorn", "main:app", "--reload"])
    mocker.patch("psutil.net_connections", return_value=[make_sconn(5000, pid=4040)])
    mocker.patch("psutil.Process", return_value=proc)
    dry = kill_port(5000, dry_run=True)
    assert dry.success is True
    assert dry.targets[0].action == "dry_run"
    assert dry.warnings  # reloader warning
    assert proc.terminated_called is False


@pytest.mark.unit
def test_render_helpers_coverage() -> None:
    console = Console(record=True, width=120)
    inspection = PortInspection(
        port=5000,
        protocol=Protocol.TCP,
        bind_addresses=["127.0.0.1"],
        pid=100,
        ppid=1,
        process_name="python",
        parent=ProcessSummary(pid=1, name="init"),
        children=[ProcessSummary(pid=101, name="worker")],
        process_tree=[ProcessSummary(pid=100, name="python")],
        docker_wsl_indicators=["Docker Desktop"],
        reloader_supervisor_indicators=["Werkzeug"],
        permission_limitations=["Limited"],
        safety=SafetyAssessment(decision=SafetyDecision.ALLOW),
    )
    render_inspection(inspection, console)
    render_kill_result(
        KillResult(
            port=5000,
            success=True,
            message="Freed",
            targets=[TerminationTargetResult(pid=100, process_name="python", terminated=True)],
            warnings=["Reloader warning"],
        ),
        console,
    )
    render_doctor(
        DoctorReport(
            os_name="Windows",
            os_release="11",
            os_version="10.0",
            machine="AMD64",
            python_version="3.12.10",
            psutil_version="6.1.1",
            portman_version="0.1.0",
            is_elevated=False,
            permission_level="Standard user",
            can_inspect_sockets=True,
            ipv4_supported=True,
            ipv6_supported=True,
            limitations=["Sample limitation"],
        ),
        console,
    )
    out = console.export_text()
    assert "Port 5000" in out
    assert "Freed" in out
    assert "Portman Doctor" in out


@pytest.mark.unit
def test_cli_watch_single_iteration(mocker) -> None:
    mocker.patch("portman.cli.list_listeners", return_value=[])
    res = runner.invoke(app, ["watch", "--iterations", "1", "--interval", "0.2"])
    assert res.exit_code == 0
