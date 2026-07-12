"""Live `ares run` dashboard: RAM/disk + per-server status and tok/s."""
import select
import sys
import time
from pathlib import Path

from .paths import PID_DIR, LOG_DIR
from .process import is_alive
from .system import (
    detect_ram_gb, detect_ram_used_gb, detect_disk_free_gb,
    latest_tps, PROMPT_TPS_RE, GEN_TPS_RE,
)


def render_frame(config):
    """Build one dashboard frame from current on-disk/process state. Pure-ish:
    reads live system/process state each call, no caching, so calling this
    twice in a row reflects whatever changed in between."""
    from rich.console import Group
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text

    ram_gb = detect_ram_gb()
    ram_used = detect_ram_used_gb()
    disk_free, disk_total = detect_disk_free_gb()

    header = Table.grid(padding=(0, 3))
    header.add_row(
        f"[bold]RAM[/]  {ram_used if ram_used is not None else '?'} / {ram_gb if ram_gb else '?'} GB",
        f"[bold]Disk free[/]  {disk_free} / {disk_total} GB",
        f"[bold]Cache[/]  {Path.home() / '.cache' / 'huggingface'}",
    )

    table = Table(expand=True)
    table.add_column("Role")
    table.add_column("Model")
    table.add_column("Port", justify="right")
    table.add_column("PID", justify="right")
    table.add_column("Status")
    table.add_column("Prompt tok/s", justify="right")
    table.add_column("Gen tok/s", justify="right")

    for role, info in config["roles"].items():
        pid_file = PID_DIR / f"{role}.pid"
        log_file = LOG_DIR / f"{role}.log"
        pid = int(pid_file.read_text()) if pid_file.exists() else None
        alive = pid is not None and is_alive(pid)
        status = "[green]● running[/]" if alive else "[red]○ stopped[/]"

        prompt_tps = latest_tps(log_file, PROMPT_TPS_RE)
        gen_tps = latest_tps(log_file, GEN_TPS_RE)

        table.add_row(
            role,
            info["label"],
            str(info["port"]),
            str(pid or "-"),
            status,
            f"{prompt_tps:.1f}" if prompt_tps else "-",
            f"{gen_tps:.1f}" if gen_tps else "-",
        )

    footer = Text("q + Enter closes this view (servers keep running)  ·  `ares stop` shuts down", style="dim")

    return Panel(
        Group(header, "", table, "", footer),
        title="[bold]ares[/]",
        subtitle="run",
        border_style="blue",
    )


def run_dashboard(config):
    from rich.console import Console
    from rich.live import Live

    console = Console()

    with Live(render_frame(config), console=console, refresh_per_second=1) as live:
        while True:
            try:
                ready, _, _ = select.select([sys.stdin], [], [], 0)
                if ready:
                    line = sys.stdin.readline().strip()
                    if line.lower() == "q":
                        break
                live.update(render_frame(config))
                time.sleep(1)
            except KeyboardInterrupt:
                break
