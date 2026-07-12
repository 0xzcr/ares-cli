"""ares's on-disk layout: where config, PIDs, and logs live."""
import json
import sys
from pathlib import Path

ARES_HOME = Path.home() / ".ares"
PID_DIR = ARES_HOME / "pids"
LOG_DIR = ARES_HOME / "logs"
CONFIG_FILE = ARES_HOME / "config.json"

for _d in (PID_DIR, LOG_DIR):
    _d.mkdir(parents=True, exist_ok=True)


def load_config():
    if not CONFIG_FILE.exists():
        print("No config found. Run `ares init` first.")
        sys.exit(1)
    return json.loads(CONFIG_FILE.read_text())


def save_config(config):
    CONFIG_FILE.write_text(json.dumps(config, indent=2))
