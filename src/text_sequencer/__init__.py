from .events import NoteEvent, PitchBendEvent
from .exceptions import ParseError
from .parser import Parser
from .sequencer import Sequencer
from importlib.metadata import PackageNotFoundError, version as _pkg_version

try:  # optional export when mido is available at runtime
    from .import_mido import read_midi  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    read_midi = None  # type: ignore


def parse(text: str):
    """Parse text notation and return a list of events.

    This is a convenience wrapper for one‑shot parsing.
    """
    seq = Sequencer()
    seq.parse(text)
    return seq.events


# Expose package version
try:  # pragma: no cover - runtime metadata
    __version__ = _pkg_version("text_sequencer")
except PackageNotFoundError:  # pragma: no cover - editable installs
    __version__ = "0.0.0"


__all__ = [
    "parse",
    "Sequencer",
    "Parser",
    "NoteEvent",
    "PitchBendEvent",
    "ParseError",
    "__version__",
    "read_midi",
]
