"""A sensor spawns the tool it was handed, never a name it looks up again."""

from __future__ import annotations
import json
import subprocess
import sys
from pathlib import Path

from tool_lookup import where_the_bare_name_reaches_nothing

SENSORS = (
    Path(__file__).resolve().parents[1] / "src" / "habit_hooks_ruby" / "sensors"
)


def _run(
    helper: str, tool: str, project: Path, *arguments: str
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SENSORS / helper), *arguments],
        cwd=project,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        env=where_the_bare_name_reaches_nothing(tool),
    )


def test_the_rubocop_sensor_spawns_the_rubocop_it_was_handed(
    tmp_path: Path, rubocop: str
) -> None:
    (tmp_path / "billing.rb").write_text("def charge\n  unused = 1\n  0\nend\n", encoding="utf-8")

    result = _run("rubocop_sensor.py", "rubocop", tmp_path, rubocop, "billing.rb")

    assert result.returncode == 0
    assert result.stderr == ""
    assert [finding["smell"] for finding in json.loads(result.stdout)] == [
        "unused-variable"
    ]
