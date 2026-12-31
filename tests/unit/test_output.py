"""Unit tests for JSON, TSV, and Rich table output formatters."""

from __future__ import annotations

import json
import re

import pytest
from rich.console import Console

from portman.models import IPFamily, Protocol, SocketRecord
from portman.output.json import format_sockets_json
from portman.output.table import render_listeners_table
from portman.output.tsv import format_sockets_tsv

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


@pytest.mark.unit
def test_json_output_is_valid_and_clean() -> None:
    records = [
        SocketRecord(
            port=5000,
            protocol=Protocol.TCP,
            family=IPFamily.IPV4,
            bind_address="127.0.0.1",
            pid=1234,
            process_name="python",
            context="reloader",
            state="LISTEN",
        )
    ]
    raw = format_sockets_json(records)
    assert not _ANSI_RE.search(raw)
    parsed = json.loads(raw)
    assert isinstance(parsed, list)
    assert parsed[0]["port"] == 5000
    assert parsed[0]["protocol"] == "tcp"
    assert parsed[0]["pid"] == 1234


@pytest.mark.unit
def test_tsv_output_header_and_unknown_pid() -> None:
    records = [
        SocketRecord(
            port=80,
            protocol=Protocol.TCP,
            family=IPFamily.IPV4,
            bind_address="0.0.0.0",
            pid=None,
            process_name=None,
            context="unknown",
            state="LISTEN",
        )
    ]
    tsv = format_sockets_tsv(records)
    assert not _ANSI_RE.search(tsv)
    lines = tsv.splitlines()
    assert lines[0] == "PORT\tPROTO\tBIND\tPID\tPROCESS\tCONTEXT\tSTATE"
    assert lines[1] == "80\tTCP\t0.0.0.0\t-\tunknown\tunknown\tLISTEN"


@pytest.mark.unit
def test_rich_table_renders_without_error() -> None:
    console = Console(record=True, width=120)
    render_listeners_table(
        [
            SocketRecord(
                port=8000,
                protocol=Protocol.TCP,
                family=IPFamily.DUAL,
                bind_address="0.0.0.0 / ::",
                pid=42,
                process_name="uvicorn",
                context="local",
                state="LISTEN",
                is_dual_stack=True,
            )
        ],
        console,
    )
    text = console.export_text()
    assert "8000" in text
    assert "uvicorn" in text
