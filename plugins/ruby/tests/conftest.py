"""What every test here needs of the run it stands in for."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

SENSORS = (
    Path(__file__).resolve().parents[1] / "src" / "habit_hooks_ruby" / "sensors"
)

sys.path.insert(0, str(SENSORS))


@pytest.fixture(scope="session")
def rubocop() -> str:
    """The file this machine runs rubocop by, as the sensor's first argument."""
    return _installed("rubocop")


def _installed(tool: str) -> str:
    """The file this machine runs ``tool`` by."""
    found = shutil.which(tool)
    if found is None:
        pytest.fail(f"{tool} is not on PATH — run 'gem install rubocop'")
    return found
