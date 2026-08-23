# Authoring Ruby plugin

This spec documents the Ruby plugin for habit-hooks, following the standard plugin structure.

## A Ruby plugin with TODO sensor

The Ruby plugin detects common code smell patterns in Ruby files, starting with warning comments like TODO, FIXME, and HACK.

### Building and installing the plugin

The plugin follows the standard Python package structure with an entry point.

📄habit-hooks-ruby/pyproject.toml
```toml
[project]
name = "habit-hooks-ruby"
version = "0.0.0"
requires-python = ">=3.11"

[project.entry-points."habit_hooks.plugins"]
ruby = "habit_hooks_ruby"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/habit_hooks_ruby"]
```

📄habit-hooks-ruby/src/habit_hooks_ruby/__init__.py
```python
```

📄habit-hooks-ruby/src/habit_hooks_ruby/config.toml
```toml
language = "ruby"
files = ["**/*.rb"]
sensors = ["todo"]
detectors = [
  { name = "jq", kind = "command", install = "brew install jq" },
]
```

### TODO sensor

The TODO sensor detects common warning comment patterns in Ruby code using `grep` piped through `jq`.

📄habit-hooks-ruby/src/habit_hooks_ruby/sensors/todo.toml
```toml
command = "grep -Hrn 'TODO\\|FIXME\\|HACK' ${files} | jq -Rn '[inputs | capture(\"(?<file>[^:]+):(?<line>[0-9]+):(?<text>.*)\") | select(.text != null) | { key: .file, details: { file: .file, line: (.line | tonumber), message: (.text | gsub(\"^\\s*#+\\s*\"; \"\")) } }] | { smell: \"warning-comment\", details: {}, issues: . }'
```

### Testing with a sample Ruby file

📄src/util.rb
```ruby
module Math
  def self.add(a, b)
    # TODO: validate inputs
    a + b
  end

  def self.multiply(a, b)
    # FIXME: handle edge cases
    a * b
  end
end
```

Build and install the plugin:

```bash
uv pip install --quiet --target vendor ./habit-hooks-ruby
```

✏️PYTHONPATH
```text
vendor
```

Configure the project:

📄.habit-hooks/config.toml
```toml
plugins = ["ruby"]
```

Run the sensor and mapper:

```bash
habit-sensors --all | habit-mapper
```

🖥️ ✅
```text
── warning-comment (2 issues) ──

- `src/util.rb:3` — TODO: validate inputs
- `src/util.rb:8` — FIXME: handle edge cases

Resolve or remove these markers before merging.
```
