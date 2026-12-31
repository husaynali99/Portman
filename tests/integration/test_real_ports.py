"""Integration tests using a real temporary local TCP server subprocess."""

from __future__ import annotations

import subprocess
import sys
import time

import pytest

from portman import inspect_port, is_port_free, kill_port, list_listeners


@pytest.mark.integration
def test_real_tcp_server_lifecycle() -> None:
    server_code = (
        "import os, socket, time; "
        "s = socket.socket(socket.AF_INET, socket.SOCK_STREAM); "
        "s.bind(('127.0.0.1', 0)); "
        "s.listen(1); "
        "print(f'{os.getpid()}:{s.getsockname()[1]}', flush=True); "
        "time.sleep(30)"
    )
    python_bin = getattr(sys, "_base_executable", sys.executable)
    proc = subprocess.Popen(
        [python_bin, "-c", server_code],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        assert proc.stdout is not None
        info_line = proc.stdout.readline().strip()
        assert ":" in info_line, (
            f"Child server failed to print pid:port (rc={proc.poll()}, "
            f"stderr={proc.stderr.read() if proc.stderr else ''})"
        )
        pid_str, port_str = info_line.split(":", 1)
        server_pid = int(pid_str)
        port = int(port_str)

        bound = False
        for _ in range(30):
            if any(r.port == port and r.pid == server_pid for r in list_listeners(port=port)):
                bound = True
                break
            time.sleep(0.05)
        assert bound, f"Test server (PID {server_pid}) did not appear on port {port}"

        assert is_port_free(port) is False

        inspection = inspect_port(port)
        assert inspection.pid == server_pid
        assert inspection.port == port
        assert "127.0.0.1" in inspection.bind_addresses

        result = kill_port(port, force=True, timeout=3.0)
        assert result.success is True
        assert result.port_released is True
        assert is_port_free(port) is True
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait(timeout=5)
