"""Example usage of Portman as a reusable Python library."""

from __future__ import annotations

from portman import find_next_port, inspect_port, is_port_free, list_listeners


def main() -> None:
    listeners = list_listeners(protocol="tcp")
    print(f"Active TCP listeners: {len(listeners)}")
    for item in listeners[:5]:
        print(f"  - {item.port} ({item.bind_address}) -> PID {item.pid} ({item.process_name})")

    next_port = find_next_port(8000)
    print(f"Next available TCP port starting from 8000: {next_port}")
    print(f"Is {next_port} currently free? {is_port_free(next_port)}")

    if listeners:
        first_port = listeners[0].port
        details = inspect_port(first_port)
        print(f"Inspected port {first_port}: {details.process_name} (PID {details.pid})")


if __name__ == "__main__":
    main()
