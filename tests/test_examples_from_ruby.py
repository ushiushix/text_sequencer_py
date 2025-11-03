import json
import os
import subprocess
import sys
from pathlib import Path


def run_cli_json(input_path: str) -> list:
    cmd = [sys.executable, "-m", "text_sequencer", "-i", input_path, "--format", "json"]
    # Ensure local src/ is on PYTHONPATH
    root = Path(__file__).resolve().parents[1]
    src = str(root / "src")
    env = os.environ.copy()
    env["PYTHONPATH"] = src + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    out = subprocess.check_output(cmd, text=True, env=env)
    return json.loads(out)


def test_parse_ruby_example_txt():
    # Use local copy in ./examples (copied from Ruby repo)
    path = str(Path(__file__).resolve().parents[1] / "examples" / "example.txt")
    data = run_cli_json(path)

    # Total number of events (hand-calculated expectation)
    assert len(data) == 53

    # First eight notes c4..c5 (velocity=120, length=1/1, delay=1/1)
    expected_pitches = [60, 62, 64, 65, 67, 69, 71, 72]
    for i, p in enumerate(expected_pitches):
        ev = data[i]
        assert ev["type"] == "note"
        assert ev["pitch"] == p
        assert ev["velocity"] == 120
        assert ev["length"] == "1/1"
        assert ev["delay"] == "1/1"

    # Last five events are pitch bends: 16, -16, 16, -16, 0 (stored multiplied by 128)
    tail = data[-5:]
    expected_values = [16 * 128, -16 * 128, 16 * 128, -16 * 128, 0]
    expected_delays = ["1/4", "1/4", "1/4", "1/4", "1/1"]
    for ev, val, d in zip(tail, expected_values, expected_delays):
        assert ev["type"] == "pitch_bend"
        assert ev["value"] == val
        assert ev["delay"] == d
