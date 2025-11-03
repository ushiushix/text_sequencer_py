import importlib
from fractions import Fraction

import pytest

from text_sequencer import NoteEvent, PitchBendEvent
from text_sequencer.export_mido import fill_track


def mido_available():
    try:
        importlib.import_module("mido")
        return True
    except Exception:
        return False


@pytest.mark.skipif(not mido_available(), reason="mido is not installed")
def test_to_midi_note_and_rest_and_bend(tmp_path):
    events = [
        NoteEvent(60, Fraction(1, 2), Fraction(1, 1), 100),
        NoteEvent(None, Fraction(0, 1), Fraction(1, 2), 100),
        PitchBendEvent(4096, Fraction(1, 4)),
    ]
    import mido

    mid = mido.MidiFile(ticks_per_beat=480)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)

    fill_track(tr, events, ticks_per_beat=480)
    # basic structure
    assert len(mid.tracks) == 1
    # Expect: note_on (time=1*480), note_off (time=1/2*480), pitchwheel (time=1/2*480)
    assert tr[0].type == "note_on" and tr[0].time == 480
    assert tr[1].type == "note_off" and tr[1].time == 240
    assert tr[2].type == "pitchwheel" and tr[2].time == 240
