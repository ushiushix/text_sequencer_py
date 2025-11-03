from __future__ import annotations


class ParseError(ValueError):
    def __init__(self, line: int, message: str):
        super().__init__(message)
        self.line = int(line)
