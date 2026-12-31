"""Machine-readable JSON output formatters."""

from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel

from portman.models import SocketRecord


def format_sockets_json(records: list[SocketRecord]) -> str:
    """Serialize socket records to stable, formatted JSON without ANSI escapes."""
    payload: list[dict[str, Any]] = [rec.model_dump(mode="json") for rec in records]
    return json.dumps(payload, indent=2, ensure_ascii=False)


def format_model_json(model: BaseModel) -> str:
    """Serialize any Portman Pydantic model to formatted JSON without ANSI escapes."""
    return model.model_dump_json(indent=2)
