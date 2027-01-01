# AGENTS.md

This file provides guidance to coding agents when working with code in this repository.

## Project

Simulator of the infinite monkey theorem: random keystrokes against the opening of *Don Quijote*, with a static page that shows the progress. Everything that the user reads (messages and page) and the docstrings are in Spanish. Code, comments, README and commits are in English.

## Commands

Use the virtual environment in `.venv`.

- `pip install --require-hashes -r requirements-dev.txt`: install everything
- `python main.py`: type the pending batches, 1 to 24 (`BATCH_SIZE` changes their size). It writes `data/stats.json`: restore the file before a commit
- `ruff check .` and `ruff format .`: lint and format
- `pytest`: tests

CI (`.github/workflows/ci.yml`) runs `pip-audit`, lint, format check and tests. It also runs every week, to find new vulnerabilities. There is no Dependabot: dependencies are updated by hand.

`.github/workflows/monkey.yml` runs `main.py` every hour when GitHub does not skip the run, or by hand with `gh workflow run monkey.yml`, and commits only `data/stats.json` to `main` as `github-actions[bot]`. Those commits do not start CI. Pull before any push to `main`.

Direct dependencies are in the `.in` files. The `.txt` files are generated, never edited. After a change in an `.in` file, run in this order:

```bash
uv pip compile requirements.in -o requirements.txt --universal --python-version 3.13 --generate-hashes --exclude-newer "1 day" --custom-compile-command "see AGENTS.md"
uv pip compile requirements-dev.in -o requirements-dev.txt --universal --python-version 3.13 --generate-hashes --exclude-newer "1 day" --custom-compile-command "see AGENTS.md"
```

## Architecture

- **Flow**: `main.py` reads `data/`, calls `src/monkey.py` and saves `data/stats.json`. `src/monkey.py` only uses the standard library.
- **Data**: `load_stats` rejects statistics that do not match `data/target.txt` or the alphabet. After a change in either, reset `data/stats.json`, with the new `target_length` and `alphabet_size`.
- **Missed hours**: GitHub drops many scheduled runs. `pending_batches` counts the clock hours since `last_updated_utc` and `main.py` types one batch for each. The size of a batch never changes.
- **`current_length`** is the prefix still open at the end of a batch, which the next one continues.
- **Randomness**: `random` is enough, nothing here is a secret.
- **`decorators.py`** is shared with other Python projects. `handle_errors` exits the process, so use it only in `main.py`, never in `src/`.
- **Page**: GitHub Pages serves `docs/` as is, without build step. `docs/app.js` reads `data/` of `main` from `raw.githubusercontent.com` (cached for 5 minutes), because Pages does not publish that folder. A change in the shape of `data/stats.json` also changes that script. Its CSP forbids inline scripts and styles, and any new origin must be added to it.

## Conventions

- Conventional Commits, in English and lowercase, without body.
- Features go in a branch with a pull request; other changes go directly to `main`.
- Every feature includes its tests.
- Colors come from the variables in `docs/style.css`. `#333b4b` is the primary color; dark mode uses a lighter tone for text.
