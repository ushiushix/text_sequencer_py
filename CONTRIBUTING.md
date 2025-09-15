# Contributing to text_sequencer

Thanks for your interest in contributing! This guide covers local setup, testing, and pull requests.

## Setup

- Python 3.9+
- Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

- Install in editable mode with dev tools:

```bash
pip install -e ".[dev]"
```

## Test & Quality

```bash
pytest -q
ruff check --fix
black src tests
mypy src
```

## Commit & PR

- Keep commits focused and in imperative present (e.g., "Add parser option").
- Include context in PR description: purpose, changes, tests, impact, related issues.
- Open issues for bugs/feature requests: https://github.com/ushiushix/text_sequencer_py/issues

## Security

- For security vulnerabilities, use GitHub Security Advisories (private):
  https://github.com/ushiushix/text_sequencer_py/security/advisories/new

