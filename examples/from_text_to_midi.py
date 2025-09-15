from text_sequencer import parse
from text_sequencer.export_mido import fill_track
import mido


def main():
    text = """
    base 48
    step 48
    vel 100
    c4
    d4
    e4
    f4
    g4 96
    pb 16 12
    pb -16 12
    pb 0 24
    """
    events = parse(text)
    try:
        mid = mido.MidiFile(ticks_per_beat=480)
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        fill_track(tr, events, ticks_per_beat=480, channel=0)
        mid.save("example.mid")
        print("Wrote example.mid")
    except ModuleNotFoundError:
        print("Install mido to export MIDI: pip install mido")


if __name__ == "__main__":
    main()
