"""Safe process-tree traversal utilities."""

from __future__ import annotations

import psutil

from portman.models import ProcessSummary


def summarize_process(proc: psutil.Process) -> ProcessSummary:
    """Extract a ProcessSummary safely, tolerating AccessDenied and NoSuchProcess."""
    permission_limited = False
    pid = proc.pid
    ppid: int | None = None
    name: str | None = None
    exe: str | None = None
    cmdline: list[str] = []
    create_time: float | None = None
    status: str | None = None
    username: str | None = None

    with proc.oneshot():
        try:
            ppid = proc.ppid()
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            permission_limited = True
        try:
            name = proc.name()
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            permission_limited = True
        try:
            exe = proc.exe() or None
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            permission_limited = True
        try:
            cmdline = proc.cmdline()
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            permission_limited = True
        try:
            create_time = proc.create_time()
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            permission_limited = True
        try:
            status = proc.status()
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            permission_limited = True
        try:
            username = proc.username()
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            permission_limited = True

    return ProcessSummary(
        pid=pid,
        ppid=ppid,
        name=name,
        exe=exe,
        cmdline=cmdline,
        create_time=create_time,
        status=status,
        username=username,
        permission_limited=permission_limited,
    )


def get_descendants_safe(proc: psutil.Process, max_depth: int = 16) -> list[psutil.Process]:
    """Collect descendant processes in breadth-first order with cycle protection."""
    visited: set[int] = {proc.pid}
    descendants: list[psutil.Process] = []
    frontier: list[tuple[psutil.Process, int]] = [(proc, 0)]

    while frontier:
        current, depth = frontier.pop(0)
        if depth >= max_depth:
            continue
        try:
            children = current.children(recursive=False)
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            continue
        for child in children:
            if child.pid in visited:
                continue
            visited.add(child.pid)
            descendants.append(child)
            frontier.append((child, depth + 1))

    return descendants


def get_ancestor_chain(proc: psutil.Process, max_depth: int = 8) -> list[ProcessSummary]:
    """Collect parent/ancestor summaries safely up to max_depth."""
    ancestors: list[ProcessSummary] = []
    visited: set[int] = {proc.pid}
    current: psutil.Process | None = proc

    for _ in range(max_depth):
        if current is None:
            break
        try:
            parent = current.parent()
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            break
        if parent is None or parent.pid in visited or parent.pid <= 0:
            break
        visited.add(parent.pid)
        try:
            ancestors.append(summarize_process(parent))
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            break
        current = parent

    return ancestors
