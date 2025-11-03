from __future__ import annotations

from .events import NoteEvent, PitchBendEvent
from .parser import Parser


Event = NoteEvent | PitchBendEvent


class Sequencer:
    def __init__(self, parser_cls: type[Parser] = Parser) -> None:
        self.events: list[Event] = []
        # parser depends on sequencer to mutate .events
        self._parser = parser_cls(self)

    def parse(self, text: str) -> "Sequencer":
        self._parser.parse(text)
        return self

    def export(self, exporter) -> None:
        exporter.export(self)
