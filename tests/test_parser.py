from fractions import Fraction

import pytest

from text_sequencer import Parser, Sequencer, ParseError, NoteEvent, PitchBendEvent, parse


def test_parser_defaults():
    seq = Sequencer()
    parser = Parser(seq)
    # private attributes are implementation detail; verify via parse behavior
    parser.parse("")
    assert seq.events == []


def test_parse_single_note():
    result = parse("c")
    assert len(result) == 1
    ev = result[0]
    assert isinstance(ev, NoteEvent)
    assert (
        ev.pitch == 60
        and ev.length == Fraction(1, 1)
        and ev.delay == Fraction(1, 1)
        and ev.velocity == 100
    )


def test_parse_multiple_notes_and_comments():
    seq = Sequencer().parse("c\n d ; comment\n e")
    assert len(seq.events) == 3
    assert isinstance(seq.events[0], NoteEvent)
    assert seq.events[0].pitch == 60
    assert seq.events[1].pitch == 62
    assert seq.events[2].pitch == 64


def test_note_with_accidentals_and_row():
    ev = parse("c#")[0]
    assert ev.pitch == 61
    ev = parse("c-")[0]
    assert ev.pitch == 59
    ev = parse("c+")[0]
    assert ev.pitch == 61
    ev = parse("c5")[0]
    assert ev.pitch == 72


def test_rest_and_numeric_notes():
    ev = parse("z")[0]
    assert ev.pitch is None
    ev = parse("60")[0]
    assert ev.pitch == 60
    ev = parse("-12")[0]
    assert ev.pitch == -12


def test_timing_and_velocity_fields():
    ev = parse("c 24 12")[0]
    assert ev.length == Fraction(1, 4)
    assert ev.delay == Fraction(1, 2)
    ev = parse("c , , 80")[0]
    assert ev.velocity == 80


def test_commands_and_shift():
    s = Sequencer()
    s.parse("base 96\nstep 24\ngate 12\nrow 5\nvel 80\nshift 12\nc")
    ev = s.events[-1]
    # C in row 5 is 72, and shift 12 raises it to 84
    assert ev.pitch == 84
    assert ev.velocity == 80
    assert ev.length == Fraction(1, 8)  # gate 12 / base 96


def test_pitch_bend():
    s = Sequencer().parse("pb 32 24")
    ev = s.events[0]
    assert isinstance(ev, PitchBendEvent)
    assert ev.value == 4096
    s = Sequencer().parse("pbx 4096 24")
    assert isinstance(s.events[0], PitchBendEvent)
    assert s.events[0].value == 4096
    s = Sequencer().parse("pb 64 24")
    assert s.events[0].value == 8191
    with pytest.raises(ParseError):
        Sequencer().parse("pb 65 24")
    with pytest.raises(ParseError):
        Sequencer().parse("pbx 8192 24")


def test_macros_and_mismatched_paren():
    s = Sequencer()
    s.parse("test(\nc\nd\n)\n test()")
    assert len(s.events) == 2
    s = Sequencer()
    s.parse("test(\nc\n) 2")
    assert len(s.events) == 0
    with pytest.raises(ParseError):
        Sequencer().parse("undefined()")
    with pytest.raises(ParseError):
        Sequencer().parse("(")


def test_invalid_command_error():
    with pytest.raises(ParseError):
        Sequencer().parse("invalid")
    with pytest.raises(ParseError):
        Sequencer().parse("base 1 2")
