"""Security, safety policy, PID-reuse, and termination edge-case tests."""

from __future__ import annotations

import os

import psutil
import pytest
from tests.conftest import FakeProcess
from typer.testing import CliRunner

from portman.cli import app
from portman.core.safety import evaluate_safety, verify_process_identity
from portman.core.termination import kill_port
from portman.exceptions import (
    PermissionDeniedError,
    ProcessIdentityChangedError,
    ProtectedProcessError,
)
from portman.models import ExitCode, ProcessIdentity, SafetyDecision
from portman.platforms.linux import LinuxAdapter
from portman.platforms.macos import MacOSAdapter
from portman.platforms.windows import WindowsAdapter
from portman.utils.logging import redact_mapping, redact_text

runner = CliRunner()


@pytest.mark.security
@pytest.mark.parametrize(
    ("adapter", "pid", "name", "hard_blocked"),
    [
        (WindowsAdapter(), 0, "System Idle Process", True),
        (WindowsAdapter(), 4, "System", True),
        (WindowsAdapter(), 612, "lsass.exe", True),
        (WindowsAdapter(), 980, "svchost.exe", False),
        (LinuxAdapter(), 1, "systemd", True),
        (LinuxAdapter(), 400, "sshd", False),
        (MacOSAdapter(), 1, "launchd", True),
        (MacOSAdapter(), 222, "WindowServer", False),
    ],
)
def test_platform_critical_process_protections(
    adapter, pid: int, name: str, hard_blocked: bool
) -> None:
    res_default = evaluate_safety(pid, name=name, danger_system=False, adapter=adapter)
    assert res_default.is_protected is True
    if hard_blocked:
        assert res_default.decision == SafetyDecision.BLOCKED
        res_danger = evaluate_safety(pid, name=name, danger_system=True, adapter=adapter)
        assert res_danger.decision == SafetyDecision.BLOCKED
    else:
        assert res_default.decision == SafetyDecision.REQUIRE_DANGER_SYSTEM
        res_danger = evaluate_safety(pid, name=name, danger_system=True, adapter=adapter)
        assert res_danger.decision == SafetyDecision.ALLOW


@pytest.mark.security
def test_refuses_to_kill_own_portman_pid() -> None:
    res = evaluate_safety(os.getpid(), name="python", danger_system=True)
    assert res.decision == SafetyDecision.BLOCKED
    assert res.hard_blocked is True


@pytest.mark.security
def test_pid_reuse_protection_detects_changed_create_time(mocker) -> None:
    expected = ProcessIdentity(pid=4321, create_time=1700000000.0, name="node", exe="/usr/bin/node")
    reused = FakeProcess(4321, create_time=1700000999.0, name="postgres", exe="/usr/bin/postgres")
    mocker.patch("psutil.Process", return_value=reused)

    with pytest.raises(ProcessIdentityChangedError):
        verify_process_identity(expected)


@pytest.mark.security
def test_graceful_termination_and_timeout_escalation(mocker, make_sconn) -> None:
    proc = FakeProcess(7001, name="node")
    # Sequence: inspect_port(1), poll(1), force poll(1) -> released
    mocker.patch(
        "psutil.net_connections",
        side_effect=[
            [make_sconn(3000, pid=7001)],  # inspect_port
            [make_sconn(3000, pid=7001)],  # poll 1 (still running)
            [],  # poll after force kill -> free
        ],
    )
    mocker.patch("psutil.Process", return_value=proc)

    res = kill_port(3000, force=True, timeout=0.0, poll_interval=0.01)
    assert res.success is True
    assert res.port_released is True
    assert proc.terminated_called is True
    assert proc.killed_called is True


@pytest.mark.security
def test_respawn_detection(mocker, make_sconn) -> None:
    old_proc = FakeProcess(8001, name="uvicorn", create_time=100.0)
    new_proc = FakeProcess(8002, name="uvicorn", create_time=200.0)
    mocker.patch(
        "psutil.net_connections",
        side_effect=[
            [make_sconn(8000, pid=8001)],  # inspect_port
            [make_sconn(8000, pid=8002)],  # poll sees new PID!
        ],
    )
    mocker.patch("psutil.Process", side_effect=lambda pid: {8001: old_proc, 8002: new_proc}[pid])

    res = kill_port(8000, timeout=0.1, poll_interval=0.01)
    assert res.success is False
    assert res.respawn_detected is True
    assert res.new_owner_pid == 8002


@pytest.mark.security
def test_tree_termination_and_partial_failure(mocker, make_sconn) -> None:
    child_ok = FakeProcess(9002, ppid=9001, name="worker.py")
    child_denied = FakeProcess(
        9003, ppid=9001, name="helper.py", terminate_raises=psutil.AccessDenied(9003)
    )
    parent = FakeProcess(9001, ppid=100, name="gunicorn", children=[child_ok, child_denied])
    procs = {9001: parent, 9002: child_ok, 9003: child_denied}

    mocker.patch(
        "psutil.net_connections",
        side_effect=[
            [make_sconn(8080, pid=9001)],
            [make_sconn(8080, pid=9001)],  # still held on timeout
        ],
    )
    mocker.patch("psutil.Process", side_effect=lambda pid: procs[pid])

    res = kill_port(8080, tree=True, timeout=0.0, poll_interval=0.01)
    assert res.partial is True
    assert child_ok.terminated_called is True
    assert parent.terminated_called is True


@pytest.mark.security
def test_permission_failure_raises_permission_denied(mocker, make_sconn) -> None:
    proc = FakeProcess(6001, name="app", terminate_raises=psutil.AccessDenied(6001))
    mocker.patch("psutil.net_connections", return_value=[make_sconn(6000, pid=6001)])
    mocker.patch("psutil.Process", return_value=proc)

    with pytest.raises(PermissionDeniedError):
        kill_port(6000, timeout=0.0)


@pytest.mark.security
def test_protected_process_refusal_even_with_force(mocker, make_sconn) -> None:
    adapter = WindowsAdapter()
    proc = FakeProcess(4, name="System")
    mocker.patch("psutil.net_connections", return_value=[make_sconn(445, pid=4)])
    mocker.patch("psutil.Process", return_value=proc)

    with pytest.raises(ProtectedProcessError) as exc_info:
        kill_port(445, force=True, danger_system=True, adapter=adapter)
    assert exc_info.value.hard_blocked is True
    assert proc.terminated_called is False
    assert proc.killed_called is False


@pytest.mark.security
def test_cli_user_cancellation_returns_cancelled_exit_code(mocker, make_sconn) -> None:
    proc = FakeProcess(5555, name="devserver")
    mocker.patch("psutil.net_connections", return_value=[make_sconn(5555, pid=5555)])
    mocker.patch("psutil.Process", return_value=proc)

    res = runner.invoke(app, ["kill", "5555"], input="n\n")
    assert res.exit_code == int(ExitCode.CANCELLED)
    assert proc.terminated_called is False


@pytest.mark.security
def test_logging_redacts_secrets() -> None:
    msg = redact_text("Starting app --token=supersecret123 --password mypass")
    assert "supersecret123" not in msg
    assert "mypass" not in msg
    mapped = redact_mapping({"api_key": "abc123", "port": 5000})
    assert mapped["api_key"] == "[REDACTED]"
    assert mapped["port"] == 5000
