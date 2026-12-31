import json
import random
from datetime import UTC, datetime
from pathlib import Path

ALPHABET = "abcdefghijklmnñopqrstuvwxyz "
SAMPLE_LENGTH = 200
# keeps the memory of a batch under control
MAX_BATCH_SIZE = 100_000_000


def parse_batch_size(value: str) -> int:
    """Valida el número de teclas de un lote."""
    if not (value.isascii() and value.isdigit() and 1 <= int(value) <= MAX_BATCH_SIZE):
        raise ValueError(f"BATCH_SIZE debe ser un entero entre 1 y {MAX_BATCH_SIZE}")
    return int(value)


def load_target(path: Path) -> str:
    """Lee el texto objetivo y comprueba que el mono puede escribirlo."""
    target = path.read_text(encoding="utf-8").removesuffix("\n")
    if not target or set(target) - set(ALPHABET):
        raise ValueError(f"{path.name} está vacío o tiene caracteres fuera del alfabeto")
    return target


def load_stats(path: Path, target: str) -> dict:
    """Lee las estadísticas y comprueba que corresponden al texto objetivo."""
    stats = json.loads(path.read_text(encoding="utf-8"))
    best = stats["best_length"]
    if (
        stats["target_length"] != len(target)
        or stats["alphabet_size"] != len(ALPHABET)
        or stats["best_prefix"] != target[:best]
        or not 0 <= stats["current_length"] <= best <= len(target)
    ):
        raise ValueError(f"{path.name} no corresponde al texto objetivo")
    return stats


def save_stats(path: Path, stats: dict) -> None:
    """Guarda las estadísticas sin dejar el archivo a medias si algo falla."""
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    temporary.replace(path)


def prefix_borders(target: str) -> list[int]:
    """Calcula cuánto prefijo se conserva al fallar en cada posición (algoritmo KMP)."""
    borders = [0] * len(target)
    length = 0
    for index in range(1, len(target)):
        while length and target[index] != target[length]:
            length = borders[length - 1]
        if target[index] == target[length]:
            length += 1
        borders[index] = length
    return borders


def type_batch(stats: dict, target: str, keys: str) -> None:
    """Procesa las teclas de un lote y actualiza las estadísticas."""
    borders = prefix_borders(target)
    timestamp = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    current, best = stats["current_length"], stats["best_length"]

    for count, key in enumerate(keys, start=stats["total_keystrokes"] + 1):
        while current and (current == len(target) or key != target[current]):
            current = borders[current - 1]
        if key == target[current]:
            current += 1
            if current > best:
                best = current
                stats["history"].append(
                    {"length": best, "prefix": target[:best], "keystrokes": count, "timestamp": timestamp}
                )

    stats["total_keystrokes"] += len(keys)
    stats["total_batches"] += 1
    stats["current_length"] = current
    stats["best_length"] = best
    stats["best_prefix"] = target[:best]
    stats["last_sample"] = keys[-SAMPLE_LENGTH:]
    stats["last_updated_utc"] = timestamp


def random_keys(size: int) -> str:
    """Genera teclas al azar, todas con la misma probabilidad."""
    return "".join(random.choices(ALPHABET, k=size))
