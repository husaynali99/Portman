"""Shared test fixtures and mock builders for Portman tests."""

from __future__ import annotations

import socket
from dataclasses import dataclass
from typing import Any

import psutil
import pytest


@dataclass
class FakeAddr:
    ip: str
    port: int


@dataclass
class FakeSConn:
    fd: int
    family: int
    type: int
    laddr: FakeAddr | tuple[()]
    raddr: FakeAddr | tuple[()]
    status: str
    pid: int | None


class FakeProcess:
    """Deterministic fake psutil.Process for unit & security tests."""

    def __init__(
        self,
        pid: int,
        *,
        ppid: int = 100,
        name: str = "python.exe",
        exe: str | None = "/usr/bin/python3",
        cmdline: list[str] | None = None,
        cwd: str | None = "/tmp/app",
        username: str | None = "devuser",
        create_time: float = 1700000000.0,
        status: str = "running",
        children: list[FakeProcess] | None = None,
        parent: FakeProcess | None = None,
        deny_fields: set[str] | None = None,
        terminate_raises: Exception | None = None,
        kill_raises: Exception | None = None,
    ) -> None:
        self.pid = pid
        self._ppid = ppid
        self._name = name
        self._exe = exe
        self._cmdline = cmdline if cmdline is not None else [name, "app.py"]
        self._cwd = cwd
        self._username = username
        self._create_time = create_time
        self._status = status
        self._children = children or []
        self._parent = parent
        self._deny_fields = deny_fields or set()
        self._terminate_raises = terminate_raises
        self._kill_raises = kill_raises
        self.terminated_called = False
        self.killed_called = False

    def oneshot(self) -> FakeProcess:
        return self

    def __enter__(self) -> FakeProcess:
        return self

    def __exit__(self, *args: Any) -> None:
        return None

    def _check(self, field: str) -> None:
        if field in self._deny_fields:
            raise psutil.AccessDenied(self.pid)

    def ppid(self) -> int:
        self._check("ppid")
        return self._ppid

    def name(self) -> str:
        self._check("name")
        return self._name

    def exe(self) -> str:
        self._check("exe")
        return self._exe or ""

    def cmdline(self) -> list[str]:
        self._check("cmdline")
        return list(self._cmdline)

    def cwd(self) -> str:
        self._check("cwd")
        return self._cwd or ""

    def username(self) -> str:
        self._check("username")
        return self._username or ""

    def create_time(self) -> float:
        self._check("create_time")
        return self._create_time

    def status(self) -> str:
        self._check("status")
        return self._status

    def children(self, recursive: bool = False) -> list[FakeProcess]:
        self._check("children")
        if not recursive:
            return list(self._children)
        out: list[FakeProcess] = []
        for c in self._children:
            out.append(c)
            out.extend(c.children(recursive=True))
        return out

    def parent(self) -> FakeProcess | None:
        self._check("parent")
        return self._parent

    def terminate(self) -> None:
        if self._terminate_raises:
            raise self._terminate_raises
        self.terminated_called = True

    def kill(self) -> None:
        if self._kill_raises:
            raise self._kill_raises
        self.killed_called = True


@pytest.fixture
def make_sconn():
    """Factory fixture to build FakeSConn objects."""

    def _factory(
        port: int,
        *,
        ip: str = "127.0.0.1",
        family: int = socket.AF_INET,
        sock_type: int = socket.SOCK_STREAM,
        status: str = psutil.CONN_LISTEN,
        pid: int | None = 1234,
    ) -> FakeSConn:
        return FakeSConn(
            fd=10,
            family=family,
            type=sock_type,
            laddr=FakeAddr(ip=ip, port=port),
            raddr=(),
            status=status,
            pid=pid,
        )

    return _factory
