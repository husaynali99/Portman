"""Measure real Portman CLI and library performance on the current host."""

from __future__ import annotations

import json
import statistics
import subprocess
import sys
import time

from portman import find_next_port, inspect_port, is_port_free, list_listeners
from portman.output.json import format_sockets_json


def _bench(fn, runs: int = 5) -> dict[str, float]:
    samples: list[float] = []
    for _ in range(runs):
        t0 = time.perf_counter()
        fn()
        samples.append((time.perf_counter() - t0) * 1000.0)
    return {
        "min_ms": round(min(samples), 2),
        "median_ms": round(statistics.median(samples), 2),
        "max_ms": round(max(samples), 2),
    }


def main() -> None:
    listeners = list_listeners(protocol="tcp")
    sample_port = listeners[0].port if listeners else None

    results: dict[str, object] = {
        "cli_version_startup": _bench(
            lambda: subprocess.run(
                [sys.executable, "-m", "portman", "version"],
                capture_output=True,
                check=True,
            ),
            runs=3,
        ),
        "list_listeners_tcp": _bench(lambda: list_listeners(protocol="tcp"), runs=5),
        "json_serialization": _bench(lambda: format_sockets_json(listeners), runs=5),
        "is_port_free_59999": _bench(lambda: is_port_free(59999), runs=5),
        "find_next_port_59990": _bench(lambda: find_next_port(59990), runs=5),
    }
    if sample_port is not None:
        results[f"inspect_port_{sample_port}"] = _bench(lambda: inspect_port(sample_port), runs=5)

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
