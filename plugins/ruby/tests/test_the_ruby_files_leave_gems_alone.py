"""What this plugin means when it says which files are its language's."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pathspec

PACKAGE = Path(__file__).resolve().parents[1] / "src" / "habit_hooks_ruby"

PROJECT_SOURCE = ("lib/billing.rb", "spec/billing_spec.rb", "Rakefile")
DEPENDENCIES = (
    "vendor/bundle/ruby/3.2.0/gems/rake-13.0.6/lib/rake.rb",
    "vendor/bundle/ruby/3.2.0/gems/rspec-3.12.0/lib/rspec.rb",
    "vendor/ruby/3.2.0/gems/rubocop-1.50.0/lib/rubocop.rb"
)


def _declared_files() -> pathspec.PathSpec:
    config = tomllib.loads((PACKAGE / "config.toml").read_text(encoding="utf-8"))
    return pathspec.PathSpec.from_lines("gitignore", config["files"])


def test_the_project_s_own_ruby_is_source() -> None:
    spec = _declared_files()

    assert [path for path in PROJECT_SOURCE if spec.match_file(path)] == list(
        PROJECT_SOURCE
    )


def test_an_installed_gem_is_not_this_project_s_source() -> None:
    spec = _declared_files()

    assert [path for path in DEPENDENCIES if spec.match_file(path)] == []
