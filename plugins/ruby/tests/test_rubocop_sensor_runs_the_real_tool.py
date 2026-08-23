"""The helper wired to the real ``rubocop``."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SENSOR = (
    Path(__file__).resolve().parents[1]
    / "src/habit_hooks_ruby/sensors/rubocop_sensor.py"
)


def _run(project: Path, rubocop: str, *files: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SENSOR), rubocop, *files],
        cwd=project,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )


def test_a_clean_file_is_a_clean_run(tmp_path: Path, rubocop: str) -> None:
    (tmp_path / "clean.rb").write_text("def add(a, b)\n  a + b\nend\n", encoding="utf-8")

    result = _run(tmp_path, rubocop, "clean.rb")

    assert result.returncode == 0
    assert result.stderr == ""
    assert json.loads(result.stdout) == []


def test_a_real_violation_comes_out_as_the_mapped_smell(
    tmp_path: Path, rubocop: str
) -> None:
    (tmp_path / "billing.rb").write_text(
        "def charge\n  unused = 1\n  0\nend\n",
        encoding="utf-8",
    )

    result = _run(tmp_path, rubocop, "billing.rb")

    assert result.returncode == 0
    findings = json.loads(result.stdout)
    assert {finding["smell"] for finding in findings} == {
        "unused-variable",
    }


def test_rubocop_maps_a_syntax_error_to_parse_error(tmp_path: Path, rubocop: str) -> None:
    (tmp_path / "broken.rb").write_text("def broken(:\n  1\nend\n", encoding="utf-8")

    result = _run(tmp_path, rubocop, "broken.rb")

    assert result.returncode == 0
    findings = json.loads(result.stdout)
    assert [finding["smell"] for finding in findings] == ["parse-error"]
    assert findings[0]["issues"][0]["details"]["source"] == "rubocop:Syntax"
