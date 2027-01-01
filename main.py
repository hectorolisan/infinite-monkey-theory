#!/usr/bin/env python3

import os
import sys
from datetime import UTC, datetime
from pathlib import Path

from decorators import clean, handle_errors, print_styled
from src import monkey

DATA_DIR = Path(__file__).parent / "data"
DEFAULT_BATCH_SIZE = "10000000"


@handle_errors("Error al ejecutar los lotes")
def run_batches() -> None:
    """Teclea al azar los lotes pendientes y guarda el progreso."""
    size = monkey.parse_batch_size(os.environ.get("BATCH_SIZE", DEFAULT_BATCH_SIZE))
    target = monkey.load_target(DATA_DIR / "target.txt")
    stats = monkey.load_stats(DATA_DIR / "stats.json", target)
    previous = stats["best_length"]

    batches = monkey.pending_batches(stats["last_updated_utc"], datetime.now(UTC))
    print_styled(message=f"Lotes pendientes: {batches}, de {size} caracteres cada uno", color="cyan")
    for _ in range(batches):
        monkey.type_batch(stats, target, monkey.random_keys(size))
    monkey.save_stats(DATA_DIR / "stats.json", stats)

    if stats["best_length"] > previous:
        print_styled(message="¡Nuevo récord!", color="yellow")
    print_styled(
        message=f"✓ Récord: {stats['best_length']} de {len(target)} caracteres («{clean(stats['best_prefix'])}»)",
        color="green",
    )


def main() -> None:
    """Función principal que maneja la ejecución del script."""
    # redirected output on Windows uses an encoding without these characters
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        run_batches()
    except KeyboardInterrupt:
        sys.exit(130)


if __name__ == "__main__":
    main()
