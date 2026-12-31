# AGENTS.md

This file provides guidance to coding agents when working with code in this repository.

## Project

Simulator of the infinite monkey theorem: random keystrokes against the opening of *Don Quijote*, with a static page that shows the progress. Everything that the user reads (messages and page) and the docstrings are in Spanish. Code, comments, README and commits are in English.

## Commands

Use the virtual environment in `.venv`.

- `pip install --require-hashes -r requirements-dev.txt`: install everything
- `ruff check .` and `ruff format .`: lint and format
- `pytest`: tests

CI (`.github/workflows/ci.yml`) runs `pip-audit`, lint, format check and tests. It also runs every week, to find new vulnerabilities. There is no Dependabot: dependencies are updated by hand.

Direct dependencies are in the `.in` files. The `.txt` files are generated, never edited. After a change in an `.in` file, run in this order:

```bash
uv pip compile requirements.in -o requirements.txt --universal --python-version 3.13 --generate-hashes --exclude-newer "1 day" --custom-compile-command "see AGENTS.md"
uv pip compile requirements-dev.in -o requirements-dev.txt --universal --python-version 3.13 --generate-hashes --exclude-newer "1 day" --custom-compile-command "see AGENTS.md"
```

## Architecture

- **`decorators.py`** is shared with other Python projects. `handle_errors` exits the process, so use it only in `main.py`, never in `src/`.
- **Page**: `docs/` is served as is, without build step. Its CSP forbids inline scripts and styles, and any new origin must be added to it.

## Conventions

- Conventional Commits, in English and lowercase, without body.
- Features go in a branch with a pull request; other changes go directly to `main`.
- Every feature includes its tests.
- Colors come from the variables in `docs/style.css`. `#333b4b` is the primary color; dark mode uses a lighter tone for text.
