# infinite-monkey-theory

A monkey types at random until it writes the opening of *Don Quijote de la Mancha*, with no genetic algorithm or selection. Only the longest prefix typed so far is kept.

- **Python** — generates the random keystrokes and looks for the text.
- **rich** — styled messages in the terminal.
- **HTML, CSS and JavaScript** — static page with the progress, without frameworks or build step.
- **GitHub Actions** and **GitHub Pages** — run the batches every hour and publish the page.
- **pytest** + **Ruff** — unit tests, lint and format.

![cover](./public/cover.webp)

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
│   ├── ci.yml               # Audit, lint and tests
│   └── monkey.yml           # Types the pending batches and commits the progress
├── data/
│   ├── stats.json           # Progress and records
│   └── target.txt           # Text to write (public domain)
├── docs/                    # Static page
│   ├── fonts/               # Self-hosted fonts
│   ├── app.js               # Reads the data and fills the page
│   ├── index.html
│   ├── style.css
│   └── theme.js             # Light and dark mode
├── public/
│   └── cover.webp
├── src/
│   └── monkey.py            # Random keystrokes and prefix search
├── tests/
├── main.py                  # Entry point: runs the pending batches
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
| `python main.py`                   | Types the pending batches and saves progress   |
| `pytest`                           | Runs the tests (needs `requirements-dev.txt`)  |
| `ruff check .` and `ruff format .` | Lint and format (needs `requirements-dev.txt`) |

`BATCH_SIZE` is an environment variable with the number of keystrokes of each batch: 10,000,000 by default, 100,000,000 at most.

### How it works

- GitHub Actions types one batch of 10 million keystrokes for each hour and commits `data/stats.json`. GitHub can delay or skip scheduled runs, so each run also types the batches of the missed hours, 24 at most. The page reads that file from the repository, with up to 5 minutes of delay.
- The target is the first paragraph of the book, in lowercase and without accents or punctuation: 1174 characters.
- The monkey has 28 keys (`a-z`, `ñ` and space), all with the same probability. Each extra character of the record is 28 times harder.
- The search uses the KMP algorithm, so a failed attempt keeps the part that still matches. A prefix can also continue in the next batch.

## Output

`data/stats.json` keeps the totals, the best prefix, the last 200 keystrokes and one entry in `history` for each record.

## License

MIT (see [LICENSE](LICENSE)). The text of Miguel de Cervantes is in the public domain. The fonts are under the SIL Open Font License, included in `docs/fonts/`.

---

Developed by Héctor Olivares Sánchez.
