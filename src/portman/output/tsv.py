"""Machine-readable TSV output formatters."""

from __future__ import annotations

from portman.models import SocketRecord

TSV_HEADER = ("PORT", "PROTO", "BIND", "PID", "PROCESS", "CONTEXT", "STATE")


def _sanitize_tsv_cell(value: str) -> str:
    return value.replace("\t", " ").replace("\n", " ").replace("\r", " ")


def format_sockets_tsv(records: list[SocketRecord]) -> str:
    """Serialize socket records to tab-separated values without ANSI escapes."""
    lines = ["\t".join(TSV_HEADER)]
    for rec in records:
        pid_str = str(rec.pid) if rec.pid is not None else "-"
        proc_str = rec.process_name or ("unknown" if rec.pid is None else "-")
        row = (
            str(rec.port),
            rec.protocol.value.upper(),
            _sanitize_tsv_cell(rec.bind_address),
            pid_str,
            _sanitize_tsv_cell(proc_str),
            _sanitize_tsv_cell(rec.context),
            _sanitize_tsv_cell(rec.state),
        )
        lines.append("\t".join(row))
    return "\n".join(lines)
