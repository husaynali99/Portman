"""Structured diagnostic logging with secret redaction."""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from typing import Any

_SENSITIVE_KEY_PATTERN = re.compile(
    r"(password|passwd|secret|token|api_key|apikey|auth|credential|private_key)",
    re.IGNORECASE,
)
_INLINE_SECRET_PATTERN = re.compile(
    r"(--?(?:password|passwd|secret|token|api-key|apikey|auth)[=\s]+)(\S+)",
    re.IGNORECASE,
)


def redact_text(value: str) -> str:
    """Redact potential inline secrets from CLI arguments or log messages."""
    return _INLINE_SECRET_PATTERN.sub(r"\1[REDACTED]", value)


def redact_mapping(data: dict[str, Any]) -> dict[str, Any]:
    """Return a shallow copy of a mapping with sensitive keys redacted."""
    sanitized: dict[str, Any] = {}
    for key, val in data.items():
        if _SENSITIVE_KEY_PATTERN.search(key):
            sanitized[key] = "[REDACTED]"
        elif isinstance(val, str):
            sanitized[key] = redact_text(val)
        elif isinstance(val, list):
            sanitized[key] = [redact_text(v) if isinstance(v, str) else v for v in val]
        else:
            sanitized[key] = val
    return sanitized


class StructuredJsonFormatter(logging.Formatter):
    """Formats log records as single-line JSON without leaking secrets."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": redact_text(record.getMessage()),
        }
        extra_fields = getattr(record, "portman_fields", None)
        if isinstance(extra_fields, dict):
            payload["fields"] = redact_mapping(extra_fields)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def get_logger(name: str = "portman", level: str = "WARNING") -> logging.Logger:
    """Return a configured Portman diagnostic logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(StructuredJsonFormatter())
        logger.addHandler(handler)
        logger.propagate = False
    logger.setLevel(getattr(logging, level.upper(), logging.WARNING))
    return logger
