"""ares entry point. macOS + Apple Silicon only — see require_macos()."""
import sys
import time

from .catalog import ROLE_PORTS
from .dashboard import run_dashboard
from .paths import CONFIG_FILE, LOG_DIR, PID_DIR, load_config
from .process import is_alive, start_role, stop_role
from .system import GEN_TPS_RE, latest_tps
from .wizard import cmd_init


def require_macos():
    if sys.platform != "darwin":
        print("ares is macOS-only (built for Apple Silicon + mlx_lm). Exiting.")
        sys.exit(1)


def cmd_run():
    config = load_config()
    print("Starting local coding environment...\n")
    for role, info in config["roles"].items():
        pid, msg = start_role(role, info["repo"], info["port"])
        print(f"  {role:12s} pid={pid:<7} port={info['port']:<5} [{msg}]")

    print("\nWaiting for servers to come up before opening the dashboard...")
    time.sleep(2)

    try:
        run_dashboard(config)
    except ImportError:
        print("\n(Install `rich` for a live dashboard: pip install rich)")
        print("Servers are running in the background. Use `ares status` / `ares stop`.")


def cmd_stop():
    config = load_config() if CONFIG_FILE.exists() else {"roles": {}}
    print("Stopping local coding environment...")
    roles = config.get("roles", {}) or {r: None for r in ROLE_PORTS}
    for role in roles:
        msg = stop_role(role)
        print(f"  {role:12s} [{msg}]")
    print("Done.")


def cmd_status():
    config = load_config()
    for role, info in config["roles"].items():
        pid_file = PID_DIR / f"{role}.pid"
        log_file = LOG_DIR / f"{role}.log"
        pid = int(pid_file.read_text()) if pid_file.exists() else None
        alive = pid is not None and is_alive(pid)
        dot = "●" if alive else "○"
        gen_tps = latest_tps(log_file, GEN_TPS_RE)
        tps_str = f" gen={gen_tps:.1f}tok/s" if gen_tps else ""
        print(f"  {dot} {role:12s} {info['label']:45s} port={info['port']} pid={pid or '-'}{tps_str}")


def main():
    require_macos()

    usage = (
        "Usage: ares {init|run|stop|status}\n"
        "  init    pick a use-case, model and quantization, then download it\n"
        "  run     start the mlx_lm server(s) and open the live dashboard\n"
        "  stop    stop every server ares started\n"
        "  status  one-shot status check"
    )
    if len(sys.argv) < 2:
        print(usage)
        sys.exit(1)
    if sys.argv[1] in ("-h", "--help", "help"):
        print(usage)
        return

    dispatch = {"init": cmd_init, "run": cmd_run, "stop": cmd_stop, "status": cmd_status}
    cmd = sys.argv[1]
    if cmd not in dispatch:
        print(f"Unknown command: {cmd}")
        print(usage)
        sys.exit(1)
    dispatch[cmd]()


if __name__ == "__main__":
    main()
