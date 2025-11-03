# text_sequencer (Python)

text_sequencer is a Python library that generates a sequence of note events from a simple text notation, and optionally exports them to MIDI. It is a clean Python re‑design of the original Ruby implementation, keeping the same expressive notation while providing a Pythonic API.

Reference implementation (Ruby): https://github.com/ushiushix/text_sequencer

## Installation

- Core (no extra dependencies)
  - `pip install -e .`
- Optional: MIDI export via mido
  - `pip install -e .[midi]`

## Usage

- Generate note events
```python
from text_sequencer import parse

events = parse("""
base 48
step 48
c4
d4
e4 24 12
pb 16 12
""")
```

- Save to MIDI using mido
```python
import mido
from text_sequencer.export_mido import fill_track

mid = mido.MidiFile(ticks_per_beat=480)
track = mido.MidiTrack()
mid.tracks.append(track)
fill_track(track, events, ticks_per_beat=480, channel=0)
mid.save("out.mid")
```

- CLI
```bash
# Print events as JSON
python -m text_sequencer -i examples/example.txt --format json

# Save as MIDI (requires mido)
text-sequencer -i examples/example.txt -o examples/out.mid --quiet

# Dump an existing MIDI (requires mido)
python -m text_sequencer midi-dump -i examples/out.mid            # text
python -m text_sequencer midi-dump -i examples/out.mid --format json  # JSON
```

## Notation Highlights
- Notes: `a–g`, accidentals `#`/`+` (sharp), `-` (flat), octave `0–9`, rest `z`
- Numeric notes: `-?0..999` (raw MIDI note number)
- Timing fields: `st gt vel` (comma/space separated). If omitted, `step/gate` is used
- Commands:
  - `base N`: Timing base (denominator). Timing fields are interpreted over this base (e.g., `base 96`).
  - `step N`: Default step length (delay to the next event) used when `st` is omitted.
  - `gate N`: Default note length used when `gt` is omitted. `0` means use the step length.
  - `row N`: Default octave used when an octave is omitted in letter notes (scientific pitch). For example, with `row 4`, `c` means `C4`. An explicit octave like `c5` overrides `row`.
  - `shift N`: Transpose subsequent notes by `N` semitones (applies to letter and numeric notes; rests `z` are unaffected). Negative values are allowed.
  - `vel N`, `velocity N`: Default velocity.
- Pitch bend: `pb bend delay` (−64..64 scaled by ×128, clamped to 8191), `pbx val delay` (exact −8192..8191)
- Macros: `name( ... )` definition, `name()` call, `) N` to repeat

## Development

- Python 3.9+
- Create a virtualenv
```bash
python -m venv .venv
source .venv/bin/activate
```

- Editable install
```bash
pip install -e .
# To try MIDI export
pip install -e .[midi]
```

## Testing & Quality
```bash
pip install pytest
pytest -q

# Optional tools
pip install ruff black mypy
ruff check --fix
black src tests
mypy src
```

## Project Layout
- `src/text_sequencer/` library code (`parse`, `Sequencer`, `Parser`, events/exceptions, mido export)
- `tests/` pytest test suite (ported to match the Ruby behavior)
- `examples/` samples (ported from the Ruby repo)

## Contributing
See `CONTRIBUTING.md`. Please open issues for bugs and feature requests:
https://github.com/ushiushix/text_sequencer_py/issues

## Security
Please report vulnerabilities via GitHub Security Advisories:
https://github.com/ushiushix/text_sequencer_py/security/advisories/new

## Attribution
This library is inspired by and compatible with the Ruby implementation:
https://github.com/ushiushix/text_sequencer

## License
This project is licensed under the MIT License. See `LICENSE` for details.
