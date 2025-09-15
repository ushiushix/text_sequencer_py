import json
import os
import subprocess
import sys
from pathlib import Path

import pytest


def mido_available():
    try:
        import mido  # noqa: F401

        return True
    except Exception:
        return False


@pytest.mark.skipif(not mido_available(), reason="mido is not installed")
def test_cli_midi_dump_roundtrip(tmp_path):
    # Input text (end with a note so delay reconstruction remains stable)
    text = "\n".join(
        [
            "base 48",
            "step 48",
            "gate 24",
            "c4",
            "d4",
            "pbx 4096 48",
            "c4 96",
        ]
    )

    # First, export MIDI through the Python API
    from text_sequencer import parse
    from text_sequencer.export_mido import fill_track
    import mido

    events = parse(text)
    mid_path = tmp_path / "out.mid"
    mid = mido.MidiFile(ticks_per_beat=480)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    fill_track(tr, events, ticks_per_beat=480, channel=0)
    mid.save(str(mid_path))

    # Then use the CLI to dump JSON via midi-dump
    cmd = [
        sys.executable,
        "-m",
        "text_sequencer",
        "midi-dump",
        "-i",
        str(mid_path),
        "--format",
        "json",
    ]
    root = Path(__file__).resolve().parents[1]
    src = str(root / "src")
    env = os.environ.copy()
    env["PYTHONPATH"] = src + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    out = subprocess.check_output(cmd, text=True, env=env)
    data = json.loads(out)

    # Expect four events: note C4, note D4, pitch bend, note C4
    assert len(data) == 4
    # First note: C4=60, length=1/2, delay=1/1
    assert data[0]["type"] == "note"
    assert data[0]["pitch"] == 60
    assert data[0]["length"] == "1/2"
    assert data[0]["delay"] == "1/1"
    # Second note: D4=62, length=1/2, delay=1/1
    assert data[1]["type"] == "note"
    assert data[1]["pitch"] == 62
    assert data[1]["length"] == "1/2"
    assert data[1]["delay"] == "1/1"
    # Third event: pitch bend 4096, delay=1/1
    assert data[2]["type"] == "pitch_bend"
    assert data[2]["value"] == 4096
    assert data[2]["delay"] == "1/1"
