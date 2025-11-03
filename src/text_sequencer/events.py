from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Optional


@dataclass(frozen=True)
class NoteEvent:
    pitch: Optional[int]  # None means rest
    length: Fraction
    delay: Fraction
    velocity: int


@dataclass(frozen=True)
class PitchBendEvent:
    value: int  # -8192..8191
    delay: Fraction
