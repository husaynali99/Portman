"""Performance smoke benchmarks for Portman core operations."""

from __future__ import annotations

import time

import pytest

from portman.core.availability import is_port_free
from portman.core.discovery import list_listeners
from portman.output.json import format_sockets_json


@pytest.mark.performance
def test_discovery_and_json_performance() -> None:
    t0 = time.perf_counter()
    listeners = list_listeners(protocol="tcp")
    t1 = time.perf_counter()
    payload = format_sockets_json(listeners)
    t2 = time.perf_counter()

    assert isinstance(payload, str)
    # Sanity upper bounds so pathological O(N^2) regressions are caught
    assert (t1 - t0) < 5.0
    assert (t2 - t1) < 1.0


@pytest.mark.performance
def test_availability_check_latency() -> None:
    t0 = time.perf_counter()
    _ = is_port_free(59999)
    elapsed = time.perf_counter() - t0
    assert elapsed < 2.0
