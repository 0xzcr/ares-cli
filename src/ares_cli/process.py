"""Start/stop/check mlx_lm.server background processes."""
import os
import signal
import subprocess
import time

from .paths import PID_DIR, LOG_DIR


def is_alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ProcessLookupError):
        return False


def start_role(role, repo, port):
    pid_file = PID_DIR / f"{role}.pid"
    log_file = LOG_DIR / f"{role}.log"

    if pid_file.exists() and is_alive(int(pid_file.read_text())):
        return int(pid_file.read_text()), "already running"

    with open(log_file, "w") as log:
        proc = subprocess.Popen(
            ["mlx_lm.server", "--model", repo, "--port", str(port)],
            stdout=log, stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    pid_file.write_text(str(proc.pid))
    return proc.pid, "started"


def stop_role(role):
    pid_file = PID_DIR / f"{role}.pid"
    if not pid_file.exists():
        return "not running"
    pid = int(pid_file.read_text())
    if is_alive(pid):
        try:
            os.kill(pid, signal.SIGTERM)
            for _ in range(10):
                if not is_alive(pid):
                    break
                time.sleep(0.5)
            if is_alive(pid):
                os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    pid_file.unlink(missing_ok=True)
    return "stopped"
