from __future__ import annotations

import re
from fractions import Fraction
from typing import Optional, TYPE_CHECKING

from .events import NoteEvent, PitchBendEvent
from .exceptions import ParseError


NOTE_RE = re.compile(r"^([a-gz])([#\+\-])?([0-9])?$")

Event = NoteEvent | PitchBendEvent

if TYPE_CHECKING:
    from .sequencer import Sequencer


class Parser:
    DEFAULT_BASE = 48
    DEFAULT_ROW = 4
    DEFAULT_VELOCITY = 100

    def __init__(self, sequencer: "Sequencer") -> None:
        self._stack: list[list[Event] | str] = []
        self._stack.append(sequencer.events)
        self._sequence: list[Event] = sequencer.events
        self._base = self.DEFAULT_BASE
        self._step = self.DEFAULT_BASE
        self._gate = 0  # 0 means inherit
        self._row = self.DEFAULT_ROW
        self._velocity = self.DEFAULT_VELOCITY
        self._shift = 0
        self._line_num = 0
        self._macros: dict[str, list[Event]] = {}

    def parse(self, text: str) -> "Parser":
        for raw in text.splitlines():
            self._parse_one(raw.rstrip("\n"))
        self._finalize()
        return self

    # internals
    def _parse_one(self, line: str) -> None:
        s = line.lower()
        self._line_num += 1
        s = re.sub(r";.*$", "", s).strip()
        if not s:
            return
        tokens = re.split(r",?\s+|,", s)
        if not tokens:
            return
        first = tokens[0]
        if NOTE_RE.match(first):
            self._note(tokens)
        elif re.match(r"^-?\d{1,3}$", first):
            self._note_digit(tokens)
        elif re.match(r"^([a-z0-9_]+)?\(\)$", first):
            self._call_macro(tokens)
        elif re.match(r"^([a-z0-9_]+)?\($", first):
            self._stack_start(tokens)
        elif first == ")":
            self._stack_end(tokens)
        else:
            self._command(tokens)

    def _note(self, record: list[str]) -> None:
        ints = [self._int_value(x) for x in record[1:4]]
        while len(ints) < 3:
            ints.append(None)
        m = NOTE_RE.match(record[0])
        assert m is not None
        adjust = m.group(2) or ""
        row = int((m.group(3) or str(self._row)))
        note = self._note_to_number(m.group(1), adjust, row)
        if note is not None:
            note += self._shift
        st, gt = self._calc_note_timing(ints)
        velocity = ints[2] if ints[2] is not None else self._velocity
        self._sequence.append(NoteEvent(pitch=note, length=gt, delay=st, velocity=velocity))

    def _note_digit(self, record: list[str]) -> None:
        ints = [self._int_value(x) for x in record[1:4]]
        while len(ints) < 3:
            ints.append(None)
        note = int(record[0])
        note += self._shift
        st, gt = self._calc_note_timing(ints)
        velocity = ints[2] if ints[2] is not None else self._velocity
        self._sequence.append(NoteEvent(pitch=note, length=gt, delay=st, velocity=velocity))

    def _pitch_bend(self, val: int, delay: int) -> None:
        self._sequence.append(PitchBendEvent(value=val, delay=Fraction(delay, self._base)))

    def _stack_start(self, record: list[str]) -> None:
        if len(record) > 1:
            raise ParseError(self._line_num, " ".join(record))
        self._sequence = []
        m = re.match(r"^(?P<name>[a-z0-9_]+)\($", record[0])
        if m:
            self._stack.append(m.group("name"))
        self._stack.append(self._sequence)

    def _stack_end(self, record: list[str]) -> None:
        if len(self._stack) == 1:
            raise ParseError(self._line_num, " ".join(record))
        seq_item = self._stack.pop()
        if isinstance(seq_item, str):
            raise ParseError(self._line_num, "Invalid stack state")
        seq = seq_item
        # repetition
        if len(record) > 1 and re.match(r"^\d+$", record[1] or ""):
            times = int(record[1])
            seq = seq * times
        parent = self._stack[-1]
        if isinstance(parent, str):
            name_candidate = self._stack.pop()
            if not isinstance(name_candidate, str):
                raise ParseError(self._line_num, "Invalid stack state")
            name = name_candidate
            self._macros[name] = list(seq)
            parent = self._stack[-1]
            if isinstance(parent, str):
                raise ParseError(self._line_num, "Invalid stack state")
            self._sequence = parent
        else:
            parent.extend(seq)
            self._sequence = parent

    def _command(self, record: list[str]) -> None:
        cmd = record[0]
        if cmd in {"base", "step", "gate", "row", "shift"}:
            if len(record) != 2:
                raise ParseError(self._line_num, " ".join(record))
            value = int(record[1])
            setattr(self, f"_{cmd}", value)
        elif cmd in {"vel", "velocity"}:
            if len(record) != 2:
                raise ParseError(self._line_num, " ".join(record))
            self._velocity = int(record[1])
        elif cmd in {"pbx", "pitch_bend_exact"}:
            if len(record) < 3:
                raise ParseError(self._line_num, " ".join(record))
            bend = int(record[1])
            delay = int(record[2])
            if bend > 8191 or bend < -8192:
                raise ParseError(self._line_num, " ".join(record))
            self._pitch_bend(bend, delay)
        elif cmd in {"pb", "pitch_bend"}:
            if len(record) < 3:
                raise ParseError(self._line_num, " ".join(record))
            bend = int(record[1])
            delay = int(record[2])
            if bend > 64 or bend < -64:
                raise ParseError(self._line_num, " ".join(record))
            real_bend = min(bend * 128, 8191)
            self._pitch_bend(real_bend, delay)
        else:
            raise ParseError(self._line_num, " ".join(record))

    def _call_macro(self, record: list[str]) -> None:
        m = re.match(r"^(?P<name>[a-z0-9_]+)\(", record[0])
        if not m:
            raise ParseError(self._line_num, " ".join(record))
        name = m.group("name")
        if name not in self._macros:
            raise ParseError(self._line_num, " ".join(record))
        self._sequence.extend(self._macros[name])

    def _finalize(self) -> None:
        if len(self._stack) != 1:
            raise ParseError(self._line_num, "Mismatched ()")

    def _note_to_number(self, note: str, adjust: str, row: int) -> Optional[int]:
        if note == "z":
            return None
        # offsets for c d e f g a b
        off_map = [0, 2, 4, 5, 7, 9, 11]
        off = off_map["cdefgab".index(note)]
        a = 1 if adjust in ("#", "+") else (-1 if adjust == "-" else 0)
        return 12 + row * 12 + off + a

    def _calc_note_timing(self, ints: list[Optional[int]]) -> tuple[Fraction, Fraction]:
        st, gt, _vel = ints
        if st is not None and gt is not None:
            return Fraction(st, self._base), Fraction(gt, self._base)
        if st is not None:
            stf = Fraction(st, self._base)
            if self._gate != 0:
                return stf, Fraction(self._gate, self._base)
            else:
                return stf, (stf if st != 0 else Fraction(self._step, self._base))
        # no st
        stf = Fraction(self._step, self._base)
        gtf = Fraction(self._gate, self._base) if self._gate != 0 else stf
        return stf, gtf

    @staticmethod
    def _int_value(s: Optional[str]) -> Optional[int]:
        if s is None or s == "":
            return None
        return int(s)
