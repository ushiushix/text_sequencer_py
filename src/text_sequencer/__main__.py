from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, is_dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

from . import parse as parse_text
from .events import NoteEvent, PitchBendEvent


def _frac_str(f: Fraction) -> str:
    return f"{f.numerator}/{f.denominator}"


def _event_to_dict(ev: Any) -> dict[str, Any]:
    if isinstance(ev, NoteEvent):
        return {
            "type": "note",
            "pitch": ev.pitch,
            "length": _frac_str(ev.length),
            "delay": _frac_str(ev.delay),
            "velocity": ev.velocity,
        }
    if isinstance(ev, PitchBendEvent):
        return {
            "type": "pitch_bend",
            "value": ev.value,
            "delay": _frac_str(ev.delay),
        }
    if is_dataclass(ev):
        if isinstance(ev, type):
            raise TypeError(f"Unsupported dataclass type: {ev!r}")
        return asdict(ev)
    raise TypeError(f"Unsupported event type: {type(ev)!r}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Parse text music notation and optionally write MIDI.")
    sub = p.add_subparsers(dest="cmd")

    # default (parse text) options kept for backward compatibility
    p.add_argument(
        "-i", "--input", type=str, default="-", help="Input text file path or '-' for stdin"
    )
    p.add_argument(
        "-o", "--midi", type=str, default=None, help="Output MIDI file path (requires mido)"
    )
    p.add_argument("--ticks-per-beat", type=int, default=480)
    p.add_argument("--channel", type=int, default=0)
    p.add_argument(
        "--format", choices=["text", "json"], default="text", help="Output events format"
    )
    p.add_argument("--quiet", action="store_true", help="Do not print events (use with --midi)")

    # midi-dump subcommand
    p_dump = sub.add_parser("midi-dump", help="Dump events from an existing MIDI file")
    p_dump.add_argument("-i", "--input", type=str, required=True, help="Input MIDI file path")
    p_dump.add_argument(
        "--format", choices=["text", "json"], default="text", help="Output events format"
    )

    args = p.parse_args(argv)

    # Subcommand: midi-dump
    if args.cmd == "midi-dump":
        try:
            from .import_mido import read_midi
        except Exception as e:  # pragma: no cover - import error handling
            print(str(e), file=sys.stderr)
            return 2
        try:
            events = read_midi(args.input)
        except ModuleNotFoundError:
            print(
                "mido is not installed. Please run pip install text_sequencer[midi]",
                file=sys.stderr,
            )
            return 2
        if args.format == "json":
            data = [_event_to_dict(ev) for ev in events]
            json.dump(data, sys.stdout, ensure_ascii=False)
            sys.stdout.write("\n")
        else:
            for ev in events:
                if isinstance(ev, NoteEvent):
                    pitch = "None" if ev.pitch is None else str(ev.pitch)
                    print(
                        f"note {pitch} len={_frac_str(ev.length)} delay={_frac_str(ev.delay)} vel={ev.velocity}"
                    )
                elif isinstance(ev, PitchBendEvent):
                    print(f"bend {ev.value} delay={_frac_str(ev.delay)}")
                else:
                    print(repr(ev))
        return 0

    # Default path: parse text and optionally write MIDI
    if args.input == "-":
        text = sys.stdin.read()
    else:
        text = Path(args.input).read_text(encoding="utf-8")

    events = parse_text(text)

    # Write MIDI if requested
    if args.midi:
        try:
            # Responsible only for preparing the track and saving the file
            import mido  # type: ignore[import-untyped]  # lazy import
            from .export_mido import fill_track

            mid = mido.MidiFile(ticks_per_beat=args.ticks_per_beat)
            track = mido.MidiTrack()
            mid.tracks.append(track)
            fill_track(track, events, ticks_per_beat=args.ticks_per_beat, channel=args.channel)
            mid.save(args.midi)
        except ModuleNotFoundError:
            print(
                "mido is not installed. Please run pip install text_sequencer[midi]",
                file=sys.stderr,
            )
            return 2

    if not args.quiet:
        if args.format == "json":
            data = [_event_to_dict(ev) for ev in events]
            json.dump(data, sys.stdout, ensure_ascii=False)
            sys.stdout.write("\n")
        else:
            # text format: one event per line
            for ev in events:
                if isinstance(ev, NoteEvent):
                    pitch = "None" if ev.pitch is None else str(ev.pitch)
                    print(
                        f"note {pitch} len={_frac_str(ev.length)} delay={_frac_str(ev.delay)} vel={ev.velocity}"
                    )
                elif isinstance(ev, PitchBendEvent):
                    print(f"bend {ev.value} delay={_frac_str(ev.delay)}")
                else:
                    print(repr(ev))

    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
