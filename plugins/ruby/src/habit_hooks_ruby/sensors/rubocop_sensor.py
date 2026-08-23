"""Run rubocop and print canonical findings, mapped from cop name to smell.

rubocop's JSON format groups offenses by file. This wrapper reads the report,
groups violations by the mapped smell, and shapes each group into a canonical finding.

Cops that are not in `COP_SMELLS` are dropped. We run rubocop with `--only`
to limit the output to the cops we care about, but we also filter during
mapping to be safe.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SELECTED_COPS = (
    "Metrics/ParameterLists,"
    "Metrics/CyclomaticComplexity,"
    "Metrics/MethodLength,"
    "Lint/UselessAssignment,"
    "Lint/SuppressedException,"
    "Syntax"
)

COP_SMELLS = {
    "Metrics/ParameterLists": "too-many-parameters",
    "Metrics/CyclomaticComplexity": "high-complexity",
    "Metrics/MethodLength": "oversized-function",
    "Lint/UselessAssignment": "unused-variable",
    "Lint/SuppressedException": "swallowed-exception",
    "Syntax": "parse-error",
}

# 0 is clean, 1 means offenses found.
TOOL_EXIT_CODES = (0, 1)

def rubocop_config(project: Path) -> Path:
    """Discovers project .rubocop.yml or falls back to bundled config."""
    for name in (".rubocop.yml", ".rubocop.yaml"):
        if (project / name).is_file():
            return project / name
    return Path(__file__).parents[1] / ".rubocop.yml"


def run_rubocop(rubocop: str, files: list[str]) -> subprocess.CompletedProcess[str]:
    """Run rubocop against the scoped files."""
    config = rubocop_config(Path.cwd())
    return subprocess.run(
        [
            rubocop,
            "--format", "json",
            f"--only={SELECTED_COPS}",
            "--config", str(config),
            "--force-exclusion",
            *files
        ],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )


def rubocop_crashed(result: subprocess.CompletedProcess[str]) -> bool:
    return result.returncode not in TOOL_EXIT_CODES


def violations(result: subprocess.CompletedProcess[str]) -> list[dict]:
    text = result.stdout.strip()
    if not text:
        return []
    try:
        report = json.loads(text)
    except json.JSONDecodeError:
        return []
    
    entries = []
    for file in report.get("files", []):
        for offense in file.get("offenses", []):
            entries.append({"file": file["path"], "offense": offense})
    return entries


def issue(entry: dict) -> dict:
    offense = entry["offense"]
    return {
        "key": entry["file"],
        "details": {
            "file": entry["file"],
            "line": offense["location"]["start_line"],
            "column": offense["location"]["start_column"],
            "message": offense["message"],
            "source": "rubocop:" + offense["cop_name"],
        },
    }


def findings(entries: list[dict]) -> list[dict]:
    by_smell: dict[str, list[dict]] = {}
    for entry in entries:
        smell = COP_SMELLS.get(entry["offense"]["cop_name"])
        if smell is None:
            continue
        by_smell.setdefault(smell, []).append(issue(entry))
    
    return [
        {
            "smell": smell,
            "details": {},
            "issues": by_smell[smell],
        }
        for smell in sorted(by_smell)
    ]


def main() -> int:
    rubocop = sys.argv[1]
    files = sys.argv[2:]
    if not files:
        print("[]")
        return 0
    
    result = run_rubocop(rubocop, files)
    
    if rubocop_crashed(result):
        sys.stderr.write(result.stderr or result.stdout)
        return 2
        
    print(json.dumps(findings(violations(result))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
