"""``findings()`` reproduces the mapping logic exactly: map each
violation's ``cop_name`` to a smell, group by smell, and shape each group into
the canonical finding.
"""

from __future__ import annotations

import subprocess

import pytest
from rubocop_sensor import COP_SMELLS, findings, violations


def _entry(cop_name: str, filename: str = "a.rb", row: int = 1) -> dict:
    return {
        "file": filename,
        "offense": {
            "cop_name": cop_name,
            "message": "m",
            "severity": "convention",
            "location": {"start_line": row, "start_column": 1}
        }
    }


def test_zero_entries_is_no_findings() -> None:
    assert findings([]) == []


def test_one_entry_becomes_one_finding_with_one_issue() -> None:
    entry = _entry("Lint/UselessAssignment", filename="a.rb", row=3)

    assert findings([entry]) == [
        {
            "smell": "unused-variable",
            "details": {},
            "issues": [
                {
                    "key": "a.rb",
                    "details": {
                        "file": "a.rb",
                        "line": 3,
                        "column": 1,
                        "message": "m",
                        "source": "rubocop:Lint/UselessAssignment",
                    },
                }
            ],
        }
    ]


def test_many_entries_group_by_smell_sorted_alphabetically() -> None:
    unused_variable = _entry("Lint/UselessAssignment", filename="b.rb")
    high_complexity = _entry("Metrics/CyclomaticComplexity", filename="a.rb")

    result = findings([unused_variable, high_complexity])

    assert [finding["smell"] for finding in result] == [
        "high-complexity",
        "unused-variable",
    ]


def test_two_issues_for_the_same_smell_share_one_finding() -> None:
    first = _entry("Lint/UselessAssignment", filename="a.rb", row=1)
    second = _entry("Lint/UselessAssignment", filename="a.rb", row=2)

    result = findings([first, second])

    assert len(result) == 1
    assert [issue["details"]["line"] for issue in result[0]["issues"]] == [1, 2]


@pytest.mark.parametrize("cop", sorted(COP_SMELLS))
def test_every_mapped_code_reaches_its_own_smell(cop: str) -> None:
    result = findings([_entry(cop)])

    assert [finding["smell"] for finding in result] == [COP_SMELLS[cop]]
    assert result[0]["issues"][0]["details"]["source"] == f"rubocop:{cop}"


def test_a_code_with_no_smell_mapped_is_dropped_not_crashed() -> None:
    mapped = _entry("Lint/UselessAssignment", filename="a.rb")
    unmapped = _entry("Style/StringLiterals", filename="b.rb")

    assert findings([unmapped]) == []
    assert [f["smell"] for f in findings([mapped, unmapped])] == ["unused-variable"]


def test_empty_stdout_is_no_findings() -> None:
    result = subprocess.CompletedProcess(args=[], returncode=0, stdout="", stderr="")
    assert violations(result) == []
