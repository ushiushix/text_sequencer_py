from __future__ import annotations

from fractions import Fraction
from typing import Iterable, List, Tuple, Any

from .events import NoteEvent, PitchBendEvent


def _to_ticks(frac: Fraction, ppq: int) -> int:
    return int(round(frac * ppq))


def fill_track(
    track: Any, events: Iterable[object], *, ticks_per_beat: int = 480, channel: int = 0
) -> None:
    """Write events into a prepared ``mido.MidiTrack``.

    Responsibilities:
    - Append ``events`` to ``track`` as MIDI messages.
    - Preserve delta times from the existing tail when the track already contains messages.

    Notes:
    - ``mido`` is a runtime dependency and is imported lazily.
    - This function does not create tracks or save ``MidiFile`` objects.
    """
    import mido  # type: ignore[import-untyped]  # lazy import

    # Absolute tick at the end of the existing track (sum of delta times)
    base_tick = 0
    for msg in getattr(track, "_messages", None) or []:
        base_tick += int(getattr(msg, "time", 0))
    # ``_messages`` is internal; fall back for environments where it is unavailable
    if base_tick == 0:
        try:
            base_tick = sum(int(getattr(msg, "time", 0)) for msg in track)
        except TypeError:
            base_tick = 0

    # Schedule all messages by absolute tick, then convert back to deltas at the end
    # Priority for identical ticks: note_off(0) -> pitchwheel(1) -> note_on(2)
    scheduled: List[Tuple[int, int, int, mido.Message]] = []
    seq = 0

    def push(tick: int, prio: int, msg: mido.Message) -> None:
        nonlocal seq
        scheduled.append((tick, prio, seq, msg))
        seq += 1

    # Anchor (last sounding event) start tick and its delay until the next event
    anchor_start = 0
    anchor_delay_ticks = _to_ticks(Fraction(1, 1), ticks_per_beat)  # Start with one beat
    last_note_length_ticks = 0  # Length of the most recent note (used when rests follow)
    rest_accum_ticks = 0  # Accumulated rests since the last anchor

    for ev in events:
        if isinstance(ev, NoteEvent):
            if ev.pitch is not None:
                # Determine the interval until the next event starts
                dt = (
                    last_note_length_ticks + rest_accum_ticks
                    if rest_accum_ticks > 0
                    else anchor_delay_ticks
                )
                if dt < 0:
                    dt = 0
                start_tick = anchor_start + dt
                push(
                    start_tick,
                    2,
                    mido.Message(
                        "note_on",
                        channel=channel,
                        note=ev.pitch,
                        velocity=ev.velocity,
                        time=0,
                    ),
                )
                length_ticks = _to_ticks(ev.length, ticks_per_beat)
                push(
                    start_tick + length_ticks,
                    0,
                    mido.Message(
                        "note_off",
                        channel=channel,
                        note=ev.pitch,
                        velocity=ev.velocity,
                        time=0,
                    ),
                )
                # Update the anchor
                anchor_start = start_tick
                anchor_delay_ticks = _to_ticks(ev.delay, ticks_per_beat)
                last_note_length_ticks = length_ticks
                rest_accum_ticks = 0
            else:
                # Accumulate rests
                rest_accum_ticks += _to_ticks(ev.delay, ticks_per_beat)
        elif isinstance(ev, PitchBendEvent):
            dt = (
                last_note_length_ticks + rest_accum_ticks
                if rest_accum_ticks > 0
                else anchor_delay_ticks
            )
            if dt < 0:
                dt = 0
            start_tick = anchor_start + dt
            push(
                start_tick,
                1,
                mido.Message(
                    "pitchwheel",
                    channel=channel,
                    pitch=ev.value,
                    time=0,
                ),
            )
            anchor_start = start_tick
            anchor_delay_ticks = _to_ticks(ev.delay, ticks_per_beat)
            last_note_length_ticks = 0
            rest_accum_ticks = 0
        else:
            raise TypeError(f"Unsupported event type: {type(ev)!r}")

    scheduled.sort(key=lambda x: (x[0], x[1], x[2]))

    # Append using deltas measured from the existing tail
    cur_abs = base_tick
    for t, _prio, _seq, msg in scheduled:
        abs_time = base_tick + t
        delta = abs_time - cur_abs
        if delta < 0:
            delta = 0
        msg.time = delta
        track.append(msg)
        cur_abs = abs_time
