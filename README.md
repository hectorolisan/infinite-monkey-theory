# infinite-monkey-theory

A monkey types at random until it writes the opening of *Don Quijote de la Mancha*, with no genetic algorithm or selection. Only the longest prefix typed so far is kept.

- **Python** — generates the random keystrokes and looks for the text.
- **rich** — styled messages in the terminal.
- **HTML, CSS and JavaScript** — static page with the progress, without frameworks or build step.
- **pytest** + **Ruff** — unit tests, lint and format.

## Requirements

- Python 3.13 or higher
- pip (Python package manager)

## Installation

1. Clone the repository:

```bash
git clone git@github.com:hectorolisan/infinite-monkey-theory.git
cd infinite-monkey-theory
```

2. Create a virtual environment:

```bash
python -m venv .venv
```

3. Activate it:

```bash
source .venv/bin/activate     # Linux/macOS
.venv\Scripts\activate        # Windows
```

4. Install the dependencies:

```bash
pip install --require-hashes -r requirements.txt
```

## Project Structure

```
infinite-monkey-theory/
├── .github/workflows/
│   └── ci.yml               # Audit, lint and tests
├── docs/                    # Static page
│   ├── fonts/               # Self-hosted fonts
│   ├── index.html
│   ├── style.css
│   └── theme.js             # Light and dark mode
├── tests/
├── decorators.py            # Error handling and styled messages
├── requirements.in          # Direct dependencies
├── requirements-dev.in      # Adds the tests and the linter
├── requirements*.txt        # Every version locked with its hash, generated from the .in files
├── pyproject.toml           # Ruff and pytest settings
├── AGENTS.md
├── LICENSE
└── README.md
```

### Dependencies

- `rich`: terminal colors

## Usage

| Command                            | Action                                         |
| :--------------------------------- | :--------------------------------------------- |
| `pytest`                           | Runs the tests (needs `requirements-dev.txt`)  |
| `ruff check .` and `ruff format .` | Lint and format (needs `requirements-dev.txt`) |

## License

MIT (see [LICENSE](LICENSE)). The text of Miguel de Cervantes is in the public domain. The fonts are under the SIL Open Font License, included in `docs/fonts/`.

---

Developed by Héctor Olivares Sánchez.
