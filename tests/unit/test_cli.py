"""CLI command tests and Hypothesis property tests."""

from __future__ import annotations

import json

import pytest
from hypothesis import given
from hypothesis import strategies as st
from typer.testing import CliRunner

from portman import __version__
from portman.cli import app
from portman.core.normalization import validate_port
from portman.exceptions import InvalidPortError, PermissionDeniedError
from portman.models import (
    ExitCode,
    IPFamily,
    PortInspection,
    Protocol,
    SafetyAssessment,
    SafetyDecision,
    SocketRecord,
)

runner = CliRunner()


@pytest.mark.unit
def test_cli_version() -> None:
    res = runner.invoke(app, ["version"])
    assert res.exit_code == 0
    assert __version__ in res.stdout

    res_json = runner.invoke(app, ["version", "--json"])
    assert res_json.exit_code == 0
    assert json.loads(res_json.stdout)["version"] == __version__


@pytest.mark.unit
def test_cli_ls_json_and_tsv(mocker) -> None:
    sample = [
        SocketRecord(
            port=5000,
            protocol=Protocol.TCP,
            family=IPFamily.IPV4,
            bind_address="127.0.0.1",
            pid=1111,
            process_name="flask",
            context="reloader",
            state="LISTEN",
        )
    ]
    mocker.patch("portman.cli.list_listeners", return_value=sample)

    res_json = runner.invoke(app, ["ls", "--json"])
    assert res_json.exit_code == 0
    assert json.loads(res_json.stdout)[0]["port"] == 5000

    res_tsv = runner.invoke(app, ["ls", "--tsv"])
    assert res_tsv.exit_code == 0
    assert "PORT\tPROTO\tBIND\tPID\tPROCESS\tCONTEXT\tSTATE" in res_tsv.stdout


@pytest.mark.unit
def test_cli_free_exit_codes(mocker) -> None:
    mocker.patch("portman.cli.is_port_free", return_value=True)
    res_free = runner.invoke(app, ["free", "5000"])
    assert res_free.exit_code == int(ExitCode.OK)
    assert res_free.stdout == ""

    mocker.patch("portman.cli.is_port_free", return_value=False)
    mocker.patch(
        "portman.cli.inspect_port",
        return_value=PortInspection(
            port=5000,
            safety=SafetyAssessment(decision=SafetyDecision.ALLOW, is_protected=False),
        ),
    )
    res_occ = runner.invoke(app, ["free", "5000"])
    assert res_occ.exit_code == int(ExitCode.OCCUPIED)

    mocker.patch("portman.cli.is_port_free", side_effect=PermissionDeniedError("denied"))
    res_perm = runner.invoke(app, ["free", "80"])
    assert res_perm.exit_code == int(ExitCode.PERMISSION_DENIED)

    mocker.patch("portman.cli.is_port_free", return_value=False)
    mocker.patch(
        "portman.cli.inspect_port",
        return_value=PortInspection(
            port=135,
            safety=SafetyAssessment(
                decision=SafetyDecision.REQUIRE_DANGER_SYSTEM, is_protected=True
            ),
        ),
    )
    res_safe = runner.invoke(app, ["free", "135"])
    assert res_safe.exit_code == int(ExitCode.SAFETY_RESTRICTED)


@pytest.mark.unit
def test_cli_next_and_doctor(mocker) -> None:
    mocker.patch("portman.cli.find_next_port", return_value=8005)
    res_next = runner.invoke(app, ["next", "8000"])
    assert res_next.exit_code == 0
    assert "8005" in res_next.stdout

    mocker.patch("portman.cli.list_listeners", return_value=[])
    res_doc = runner.invoke(app, ["doctor", "--json"])
    assert res_doc.exit_code == 0
    data = json.loads(res_doc.stdout)
    assert data["portman_version"] == __version__


@pytest.mark.unit
def test_cli_completion_and_config(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("PORTMAN_CONFIG_PATH", str(tmp_path / "config.json"))

    for shell in ("powershell", "bash", "zsh"):
        res = runner.invoke(app, ["completion", shell])
        assert res.exit_code == 0
        assert "portman" in res.stdout

    res_set = runner.invoke(app, ["config", "set", "graceful_timeout_seconds", "5.0"])
    assert res_set.exit_code == 0
    res_show = runner.invoke(app, ["config", "show"])
    assert res_show.exit_code == 0
    assert json.loads(res_show.stdout)["graceful_timeout_seconds"] == 5.0


@pytest.mark.unit
@given(st.integers(min_value=1, max_value=65535))
def test_validate_port_valid_hypothesis(port: int) -> None:
    assert validate_port(port) == port


@pytest.mark.unit
@given(st.one_of(st.integers(max_value=0), st.integers(min_value=65536)))
def test_validate_port_invalid_hypothesis(port: int) -> None:
    with pytest.raises(InvalidPortError):
        validate_port(port)
