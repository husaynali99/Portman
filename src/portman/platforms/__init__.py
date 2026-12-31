"""Platform adapter factory."""

from __future__ import annotations

import sys

from portman.platforms.base import PlatformAdapter
from portman.platforms.linux import LinuxAdapter
from portman.platforms.macos import MacOSAdapter
from portman.platforms.windows import WindowsAdapter


def get_platform_adapter(platform_name: str | None = None) -> PlatformAdapter:
    """Return the PlatformAdapter matching the current or requested OS."""
    target = (platform_name or sys.platform).lower()
    if target.startswith("win"):
        return WindowsAdapter()
    if target == "darwin" or target.startswith("mac"):
        return MacOSAdapter()
    return LinuxAdapter()
