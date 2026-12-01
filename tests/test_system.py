"""Self-check for system.latest_tps(). Run with: python -m pytest, or python3 tests/test_system.py"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from ares_cli.system import latest_tps, PROMPT_TPS_RE, GEN_TPS_RE  # noqa: E402


def test_latest_tps(tmp_path):
    log = tmp_path / "sample.log"
    log.write_text(
        "Prompt: 128 tokens, 512.44 tokens-per-sec\n"
        "Generation: 64 tokens, 38.21 tokens-per-sec\n"
        "some unrelated log line\n"
        "Prompt: 10 tokens, 999.0 tokens-per-sec\n"
        "Generation: 12 tokens, 40.55 tokens-per-sec\n"
    )
    assert latest_tps(log, PROMPT_TPS_RE) == 999.0, "should return the most recent match, not the first"
    assert latest_tps(log, GEN_TPS_RE) == 40.55
    assert latest_tps(tmp_path / "missing.log", GEN_TPS_RE) is None, "missing file should return None, not raise"


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        test_latest_tps(Path(d))
    print("ok")
