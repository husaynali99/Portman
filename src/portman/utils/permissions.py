"""Permission and privilege detection helpers."""

from __future__ import annotations

import ctypes
import os
import sys


def is_process_elevated() -> bool:
    """Return True if the current process runs with administrative/root privileges."""
    if sys.platform == "win32":
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False
    geteuid = getattr(os, "geteuid", None)
    if callable(geteuid):
        try:
            return bool(geteuid() == 0)
        except Exception:
            return False
    return False


def get_permission_level() -> str:
    """Return a human-readable privilege level label."""
    if is_process_elevated():
        return "Administrator" if sys.platform == "win32" else "root"
    return "Standard user"
