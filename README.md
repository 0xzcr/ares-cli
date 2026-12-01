# ares

A local coding-environment manager for [mlx_lm](https://github.com/ml-explore/mlx-examples) on Apple Silicon Macs.

Manages a FIM autocomplete model and a codegen/chat model as background
`mlx_lm.server` processes, with a one-command start/stop and a live
terminal dashboard (RAM, disk, per-server status, tokens/sec).

macOS + Apple Silicon only.

## Install

```bash
pip install .
# or, for an isolated install:
pipx install .
```

This registers the `ares` command directly on your PATH via a
`console_scripts` entry point — no manual chmod/mv required.

## Usage

```bash
ares init      # pick use-case (autocomplete/codegen/both), model, quant; downloads it
ares run       # starts server(s) + opens a live dashboard
ares stop      # stops everything, cleans up
ares status    # one-shot status check
```

## Test

```bash
python3 -m venv .venv && .venv/bin/pip install -e . pytest
.venv/bin/python -m pytest -q      # log parsing for the tokens/sec readout
```

## Layout

```
src/ares_cli/
  catalog.py    model catalog — add a new use-case by adding a key here
  paths.py      ~/.ares/ layout, config load/save
  system.py     RAM/disk detection, mlx_lm.server log parsing (has the only
                pure logic worth unit testing — see tests/test_system.py)
  process.py    start/stop/check mlx_lm.server background processes
  wizard.py     `ares init` — arrow-key model picker + download
  dashboard.py  `ares run`'s live status view
  cli.py        entry point: argv -> dispatch, nothing else
tests/
  test_system.py   plain-assert self-check, run with `python3 tests/test_system.py`
```



- Config lives at `~/.ares/config.json`, logs at `~/.ares/logs/`, PIDs at `~/.ares/pids/`.
- The tokens/sec columns in the dashboard are parsed from `mlx_lm.server`'s
  own log output via regex (see `PROMPT_TPS_RE` / `GEN_TPS_RE` in `cli.py`).
  If a newer `mlx_lm` version changes its log wording, update those patterns.
- Model catalog (and which use cases are offered) lives in the `CATALOG`
  dict in `cli.py` — add a new top-level key to support a new use case.
