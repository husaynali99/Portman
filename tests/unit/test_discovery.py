"""Unit tests for socket discovery and dual-stack normalization."""

from __future__ import annotations

import socket

import psutil
import pytest
from tests.conftest import FakeProcess

from portman.core.discovery import list_listeners
from portman.exceptions import InvalidPortError, PermissionDeniedError
from portman.models import IPFamily, Protocol


@pytest.mark.unit
def test_tcp_ipv4_and_ipv6_discovery(mocker, make_sconn) -> None:
    conns = [
        make_sconn(8000, ip="127.0.0.1", family=socket.AF_INET, pid=1001),
        make_sconn(8001, ip="::1", family=socket.AF_INET6, pid=1002),
        # Non-listening TCP socket should be ignored
        make_sconn(8002, ip="127.0.0.1", status=psutil.CONN_ESTABLISHED, pid=1003),
    ]
    mocker.patch("psutil.net_connections", return_value=conns)
    procs = {
        1001: FakeProcess(1001, name="uvicorn"),
        1002: FakeProcess(1002, name="node"),
    }
    mocker.patch("psutil.Process", side_effect=lambda pid: procs[pid])

    records = list_listeners(protocol="tcp")
    assert [r.port for r in records] == [8000, 8001]
    assert records[0].family == IPFamily.IPV4
    assert records[0].process_name == "uvicorn"
    assert records[1].family == IPFamily.IPV6
    assert records[1].process_name == "node"


@pytest.mark.unit
def test_udp_discovery_and_all_protocol(mocker, make_sconn) -> None:
    conns = [
        make_sconn(
            5000, ip="127.0.0.1", sock_type=socket.SOCK_STREAM, status=psutil.CONN_LISTEN, pid=2001
        ),
        make_sconn(5353, ip="0.0.0.0", sock_type=socket.SOCK_DGRAM, status="", pid=2002),
    ]
    mocker.patch("psutil.net_connections", return_value=conns)
    procs = {
        2001: FakeProcess(2001, name="flask"),
        2002: FakeProcess(2002, name="mdns"),
    }
    mocker.patch("psutil.Process", side_effect=lambda pid: procs[pid])

    udp_only = list_listeners(protocol="udp")
    assert len(udp_only) == 1
    assert udp_only[0].protocol == Protocol.UDP
    assert udp_only[0].port == 5353

    both = list_listeners(protocol="all")
    assert [r.port for r in both] == [5000, 5353]


@pytest.mark.unit
def test_dual_stack_deduplication_and_raw_mode(mocker, make_sconn) -> None:
    conns = [
        make_sconn(3000, ip="0.0.0.0", family=socket.AF_INET, pid=3001),
        make_sconn(3000, ip="::", family=socket.AF_INET6, pid=3001),
        # Different PID on specific IP must NOT be merged
        make_sconn(3000, ip="127.0.0.1", family=socket.AF_INET, pid=3002),
    ]
    mocker.patch("psutil.net_connections", return_value=conns)
    procs = {
        3001: FakeProcess(3001, name="node"),
        3002: FakeProcess(3002, name="python"),
    }
    mocker.patch("psutil.Process", side_effect=lambda pid: procs[pid])

    merged = list_listeners(port=3000, raw=False)
    assert len(merged) == 2
    dual = [r for r in merged if r.is_dual_stack]
    assert len(dual) == 1
    assert dual[0].family == IPFamily.DUAL
    assert dual[0].bind_address == "0.0.0.0 / ::"

    raw = list_listeners(port=3000, raw=True)
    assert len(raw) == 3


@pytest.mark.unit
def test_unknown_pid_and_access_denied_handling(mocker, make_sconn) -> None:
    conns = [
        make_sconn(4000, ip="127.0.0.1", pid=None),
    ]
    mocker.patch("psutil.net_connections", return_value=conns)

    records = list_listeners(port=4000)
    assert len(records) == 1
    assert records[0].pid is None
    assert records[0].process_name is None
    assert records[0].context == "unknown"
    assert records[0].permission_limited is True


@pytest.mark.unit
def test_global_net_connections_access_denied_raises_when_fallback_empty(mocker) -> None:
    mocker.patch("psutil.net_connections", side_effect=psutil.AccessDenied(0))
    mocker.patch("psutil.process_iter", return_value=[])
    with pytest.raises(PermissionDeniedError):
        list_listeners()


@pytest.mark.unit
def test_invalid_port_raises() -> None:
    with pytest.raises(InvalidPortError):
        list_listeners(port=0)
    with pytest.raises(InvalidPortError):
        list_listeners(port=70000)
