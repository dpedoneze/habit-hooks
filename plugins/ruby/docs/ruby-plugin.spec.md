# The ruby plugin — acceptance

The ruby plugin runs its sensors through the real `habit-sensors` pipeline.
These cases run the **actual** tools (`rubocop`) against a fixture with a
known smell and assert the canonical finding comes out, mapped to the smell keys
in [smell-vocabulary.md](smell-vocabulary.md).

📄.habit-hooks/config.toml
```toml
plugins = ["ruby"]
```

## rubocop adapter maps cop names to canonical smells

The `rubocop` adapter maps a set of standard cops to habit-hooks canonical smells.

📄pyproject.toml
```toml
[project]
name = "demo"
version = "0.0.0"
```

📄billing.rb
```ruby
def charge(a, b, c, d)
  unused = 1
  a + b + c + d
end
```

```bash
habit-sensors --all | jq 'sort_by(.smell)[] | {smell, language, key: (.issues[0].key | sub(".*/"; "")), line: .issues[0].details.line, source: .issues[0].details.source}'
```

🖥️ ✅
```json
{
  "smell": "too-many-parameters",
  "language": "ruby",
  "key": "billing.rb",
  "line": 1,
  "source": "rubocop:Metrics/ParameterLists"
}
{
  "smell": "unused-variable",
  "language": "ruby",
  "key": "billing.rb",
  "line": 2,
  "source": "rubocop:Lint/UselessAssignment"
}
```

## An empty scope runs no sensor, so rubocop never scans the whole tree

A scoped run that resolves to **zero** files measured nothing, and no sensor may
run over it. `[files]` counts only `**/*.rb` as source (the plugin default) and
`--file README.md` names a doc, so the scope is empty even though `legacy.rb`
carries real smells. The run emits `[]` and exits 0.

📄.habit-hooks/config.toml
```toml
plugins = ["ruby"]

[sensors.todo]
disabled = true
```

📄pyproject.toml
```toml
[project]
name = "demo"
version = "0.0.0"
```

📄legacy.rb
```ruby
def charge(a, b, c, d)
  unused = 1
  a + b + c + d
end
```

📄README.md
```text
# docs
```

```bash
habit-sensors --file README.md
```

🖥️ ✅
```json
[]
```

🚨
```text
habit-sensors: --file 'README.md' is outside [files]; nothing scanned
```

## rubocop maps a syntax error to parse-error

A file rubocop cannot parse surfaces as `parse-error` (rubocop reports it as
`Syntax`), not a null smell, so a broken file is still coached rather than
silently mislabelled.

📄.habit-hooks/config.toml
```toml
plugins = ["ruby"]

[sensors.todo]
disabled = true
```

📄broken.rb
```ruby
def broken(:
  return 1
end
```

```bash
habit-sensors --all | jq '.[] | {smell, source: .issues[0].details.source}'
```

🖥️ ✅
```json
{
  "smell": "parse-error",
  "source": "rubocop:Syntax"
}
```

## A crashing rubocop fails the run, never reports clean

The `rubocop` sensor runs a Python helper (`rubocop_sensor.py`). A crashing `rubocop`
(here, a malformed `.rubocop.yml` that makes the tool exit non-zero) is a genuine crash,
not a violation. The helper treats any exit other than 0/1 as broken, exiting 2 itself
with nothing on stdout.

📄.habit-hooks/config.toml
```toml
plugins = ["ruby"]

[sensors.todo]
disabled = true
```

📄.rubocop.yml
```yaml
this is not = valid rubocop config
```

📄app.rb
```ruby
require 'json'
```

```bash
habit-sensors --all | jq -c '[.[].smell]'
```

🖥️ ❌ 1
```json
["incomplete-run"]
```

```bash
habit-sensors --all 2>&1 >/dev/null | sed -n 1p
```

🖥️ ❌ 1
```text
habit-sensors: sensor 'rubocop' failed: '${python}' '${dir}/rubocop_sensor.py' '${detector:rubocop}' '${files}'
```

## TODO sensor detects warning comments

The `todo` sensor is a pure Python script that parses Ruby files for warning
comments (TODO, FIXME, HACK).

📄.habit-hooks/config.toml
```toml
plugins = ["ruby"]

[sensors.rubocop]
disabled = true
```

📄app.rb
```ruby
def calculate
  # TODO: Handle edge cases
  # FIXME: Performance issue here
  0
end
```

```bash
habit-sensors --all | jq 'sort_by(.smell)[] | {smell, language, key: .issues[0].key}'
```

🖥️ ✅
```json
{
  "smell": "warning-comment",
  "language": "ruby",
  "key": "app.rb"
}
```
