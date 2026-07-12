"""macOS system detection + mlx_lm.server log parsing.

The RAM/disk detectors shell out to macOS-only tools (sysctl, vm_stat) on
purpose — this whole project is macOS-only, see cli.require_macos().
"""

import re
import shutil
import subprocess
from pathlib import Path

# mlx_lm.server logs lines shaped roughly like:
#   Prompt: 128 tokens, 512.44 tokens-per-sec
#   Generation: 64 tokens, 38.21 tokens-per-sec
#
# ponytail: regex is tied to mlx_lm.server's current log wording. If a future
# mlx_lm release changes that wording, these silently stop matching (return
# None, no crash) rather than erroring loudly. Upgrade path: switch to
# mlx_lm's structured/JSON logging if the project ever ships one.
PROMPT_TPS_RE = re.compile(
    r"Prompt:\s*[\d.]+\s*tokens,\s*([\d.]+)\s*tokens-per-sec", re.IGNORECASE
)
GEN_TPS_RE = re.compile(
    r"Generation:\s*[\d.]+\s*tokens,\s*([\d.]+)\s*tokens-per-sec", re.IGNORECASE
)


def detect_ram_gb():
    try:
        out = subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True).strip()
        return round(int(out) / (1024**3), 1)
    except Exception:
        return None


def detect_disk_free_gb(path=None):
    total, used, free = shutil.disk_usage(str(path or Path.home()))
    return round(free / (1024**3), 1), round(total / (1024**3), 1)


def detect_ram_used_gb():
    # approximates used RAM as (active + wired) pages from `vm_stat`,
    # ignoring compressed-memory accounting. Fine for a live dashboard glance,
    # not for precise measurement — swap in `psutil.virtual_memory()` if that
    # precision is ever needed.
    try:
        out = subprocess.check_output(["vm_stat"], text=True)
        page_size = 4096
        stats = {}
        for line in out.splitlines():
            if ":" in line:
                key, val = line.split(":", 1)
                stats[key.strip()] = int(val.strip().rstrip(".") or 0)
        used_pages = stats.get("Pages active", 0) + stats.get("Pages wired down", 0)
        return round(used_pages * page_size / (1024**3), 1)
    except Exception:
        return None


def latest_tps(log_file, pattern, tail_lines=200):
    """Scan the tail of a log file for the most recent tokens-per-sec match."""
    if not log_file.exists():
        return None
    try:
        with open(log_file, "r", errors="ignore") as f:
            lines = f.readlines()[-tail_lines:]
        for line in reversed(lines):
            m = pattern.search(line)
            if m:
                return float(m.group(1))
    except Exception:
        pass
    return None
