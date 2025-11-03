# Repository Guidelines

This document outlines the minimum practical guidance for contributing to the text_sequencer_py repository. Prioritize concise, consistent, and reproducible changes.

## Project Structure & Module Organization
- Preferred layout (create the directories if they are missing):
  - `src/text_sequencer/` source code (export the public API from `__init__.py`)
  - `tests/` unit and integration tests (`test_*.py`)
  - `examples/` runnable usage samples
  - `scripts/` helper utilities for development
  - Key files: `pyproject.toml`/`setup.cfg`, `README.md`, `.gitignore`
- Naming: packages use `snake_case`, classes use `CapWords`, functions and variables use `snake_case`.

## Build, Test, and Development Commands
- Environment bootstrap:
  - `python -m venv .venv && source .venv/bin/activate`
  - `pip install -e ".[dev]"` (installs runtime + development dependencies)
- Execution and inspection:
  - `python -m text_sequencer --help` (if an entry point exists)
- Tests:
  - `pytest -q`
- Quality tools (run if available in the project):
  - `ruff check --fix` / `black src tests` / `isort .` / `mypy src`

## Coding Style & Naming Conventions
- Follow PEP 8, use 4-space indentation, and keep lines within 100 characters when practical.
- Provide type hints, especially for the public API.
- Write actionable exception messages and emit logs through the `logging` module with appropriate levels.

## Testing Guidelines
- Framework: `pytest`. Test modules should be named `test_*.py`, and test functions should describe expectations (e.g., `test_sequence_merges_on_gap()`).
- Target at least 90% coverage; new code should be fully covered when feasible.
- Mock external I/O, and fix randomness and time to maintain reproducibility.

## Commit & Pull Request Guidelines
- Commits: present-tense, imperative summaries (e.g., "Add sequence aligner"), scoped to a single logical change.
- Messages: first line <= 72 characters, followed by background, intent, and impact as needed.
- Pull requests: document purpose, changes, test strategy, impact, and related issues; include screenshots or logs when helpful.

## Security & Configuration Tips
- Never commit secrets; use `.env` and update `./.env.example` as needed.
- Keep dependencies minimal and update promptly when security advisories appear. Restrict local configuration to `*.local` files.

## Agent-Specific Instructions
- Follow these AGENTS.md instructions: focus on minimal diffs and avoid unrelated formatting changes.
- When adding new files, update `__init__.py`, exports, and tests as appropriate.
- Avoid breaking changes. If unavoidable, provide clear migration steps and reasoning.
- Maintain English for all documentation (README, samples, comments, PR/Issue descriptions, etc.).
- Ensure all code comments, docstrings, and user-facing output strings remain in English.
