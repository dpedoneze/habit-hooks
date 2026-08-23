"""A broken ``rubocop`` must not read as clean — it must fail the sensor."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
from rubocop_sensor import rubocop_crashed

SENSOR = (
    Path(__file__).resolve().parents[1]
    / "src/habit_hooks_ruby/sensors/rubocop_sensor.py"
)


def _result(returncode: int) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(args=[], returncode=returncode, stdout="", stderr="")


@pytest.mark.parametrize("returncode", [0, 1])
def test_rubocop_s_own_exit_codes_are_trusted(returncode: int) -> None:
    assert rubocop_crashed(_result(returncode)) is False


@pytest.mark.parametrize("returncode", [2, 127, -9])
def test_any_other_exit_code_is_a_crash(returncode: int) -> None:
    assert rubocop_crashed(_result(returncode)) is True


def test_a_broken_rubocop_yml_fails_the_run(tmp_path: Path, rubocop: str) -> None:
    (tmp_path / ".rubocop.yml").write_text(
        "this is not = valid rubocop config\n", encoding="utf-8"
    )
    (tmp_path / "app.rb").write_text("require 'json'\n", encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(SENSOR), rubocop, "app.rb"],
        cwd=tmp_path,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )

    assert result.returncode == 2
    assert result.stdout.strip() == ""
    assert "error" in result.stderr.lower()
