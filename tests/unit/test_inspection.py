"""Unit tests for port/process inspection."""

from __future__ import annotations

import pytest
from tests.conftest import FakeProcess

from portman.core.inspection import inspect_port
from portman.exceptions import PortNotFoundError


@pytest.mark.unit
def test_inspect_port_extracts_metadata_and_reloader(mocker, make_sconn) -> None:
    parent = FakeProcess(500, ppid=1, name="python.exe", cmdline=["python", "-m", "flask", "run"])
    child = FakeProcess(502, ppid=501, name="worker.exe")
    target = FakeProcess(
        501,
        ppid=500,
        name="python.exe",
        exe="C:\\Python312\\python.exe",
        cmdline=["python", "-m", "werkzeug.serving"],
        cwd="C:\\app",
        username="dev",
        children=[child],
        parent=parent,
    )

    mocker.patch("psutil.net_connections", return_value=[make_sconn(5000, pid=501)])
    proc_map = {500: parent, 501: target, 502: child}
    mocker.patch("psutil.Process", side_effect=lambda pid: proc_map[pid])

    report = inspect_port(5000)
    assert report.port == 5000
    assert report.pid == 501
    assert report.ppid == 500
    assert report.process_name == "python.exe"
    assert report.parent is not None and report.parent.pid == 500
    assert len(report.children) == 1
    assert report.children[0].pid == 502
    assert any("Werkzeug" in ind for ind in report.reloader_supervisor_indicators)


@pytest.mark.unit
def test_inspect_port_never_fabricates_denied_fields(mocker, make_sconn) -> None:
    target = FakeProcess(
        900,
        deny_fields={"exe", "cmdline", "cwd", "username"},
    )
    mocker.patch("psutil.net_connections", return_value=[make_sconn(9000, pid=900)])
    mocker.patch("psutil.Process", return_value=target)

    report = inspect_port(9000)
    assert report.exe is None
    assert report.cmdline == []
    assert report.cwd is None
    assert report.username is None
    assert len(report.permission_limitations) >= 4


@pytest.mark.unit
def test_inspect_port_not_found(mocker) -> None:
    mocker.patch("psutil.net_connections", return_value=[])
    with pytest.raises(PortNotFoundError):
        inspect_port(55555)
