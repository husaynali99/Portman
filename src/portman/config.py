"""Configuration management for Portman."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from portman.exceptions import ConfigurationError


class PortmanConfig(BaseModel):
    """User-configurable settings for Portman."""

    default_protocol: Literal["tcp", "udp", "all"] = "tcp"
    graceful_timeout_seconds: float = Field(default=3.0, ge=0.2, le=60.0)
    poll_interval_seconds: float = Field(default=0.15, ge=0.05, le=2.0)
    watch_interval_seconds: float = Field(default=1.0, ge=0.25, le=60.0)
    default_output: Literal["table", "json", "tsv", "raw"] = "table"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "WARNING"


def get_config_path() -> Path:
    """Return the path to the Portman configuration file."""
    override = os.environ.get("PORTMAN_CONFIG_PATH")
    if override:
        return Path(override).expanduser()
    if os.name == "nt":
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / "portman" / "config.json"
    xdg_config = os.environ.get("XDG_CONFIG_HOME")
    if xdg_config:
        return Path(xdg_config).expanduser() / "portman" / "config.json"
    return Path.home() / ".config" / "portman" / "config.json"


def load_config(path: Path | None = None) -> PortmanConfig:
    """Load configuration from disk, returning defaults if the file does not exist."""
    target = path or get_config_path()
    if not target.exists():
        return PortmanConfig()
    try:
        raw = target.read_text(encoding="utf-8")
        data = json.loads(raw)
        return PortmanConfig.model_validate(data)
    except (OSError, json.JSONDecodeError, ValidationError) as exc:
        raise ConfigurationError(f"Failed to load configuration from {target}: {exc}") from exc


def save_config(config: PortmanConfig, path: Path | None = None) -> Path:
    """Persist configuration to disk as formatted JSON."""
    target = path or get_config_path()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(config.model_dump_json(indent=2) + "\n", encoding="utf-8")
        return target
    except OSError as exc:
        raise ConfigurationError(f"Failed to save configuration to {target}: {exc}") from exc
