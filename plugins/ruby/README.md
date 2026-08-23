# habit-hooks-ruby

The Ruby Habit Hooks plugin: wraps [`RuboCop`](https://rubocop.org/) for
structural smells (complexity, too many parameters, swallowed exceptions, …)
and includes a pure-Python warning comment detector (TODOs, FIXMEs).

## Install

```sh
pip install "habit-hooks[ruby]"
```

## Enable

```toml
# .habit-hooks/config.toml
plugins = ["ruby", "generic"]
```

Installing a plugin does not switch it on — it has to be named in
`plugins` before habit-hooks runs it.

## Detectors

- [`rubocop`](https://rubocop.org/) — `gem install rubocop`

Part of [habit-hooks](https://github.com/habit-hooks/habit-hooks).
