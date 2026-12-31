import random

import pytest

import main
from src import monkey


def new_stats(target: str) -> dict:
    return {
        "target_length": len(target),
        "alphabet_size": len(monkey.ALPHABET),
        "total_keystrokes": 0,
        "total_batches": 0,
        "current_length": 0,
        "best_prefix": "",
        "best_length": 0,
        "last_sample": "",
        "last_updated_utc": None,
        "history": [],
    }


def type_keys(target: str, *batches: str) -> dict:
    stats = new_stats(target)
    for keys in batches:
        monkey.type_batch(stats, target, keys)
    return stats


def test_records_every_new_best_prefix():
    stats = type_keys("en un", "xexenxen z")

    assert (stats["best_length"], stats["best_prefix"], stats["current_length"]) == (3, "en ", 0)
    assert [(record["prefix"], record["keystrokes"]) for record in stats["history"]] == [
        ("e", 2),
        ("en", 5),
        ("en ", 9),
    ]


def test_failed_prefix_keeps_the_part_that_still_matches():
    # after "aab", a reset to 0 or 1 would miss the match that starts at the second "a"
    assert type_keys("aab", "aaab")["best_length"] == 3


def test_prefix_continues_in_the_next_batch():
    stats = type_keys("en un", "xxen", " un")

    assert stats["best_length"] == 5
    assert (stats["total_keystrokes"], stats["total_batches"]) == (7, 2)


def test_keeps_typing_after_the_whole_target():
    stats = type_keys("aba", "ababa")

    assert (stats["best_length"], stats["current_length"]) == (3, 3)


def test_matches_a_direct_search():
    rng = random.Random(1)
    for _ in range(300):
        target = "".join(rng.choices("ab", k=8))
        keys = "".join(rng.choices("ab", k=60))
        expected = max(length for length in range(len(target) + 1) if target[:length] in keys)
        assert type_keys(target, keys)["best_length"] == expected


def test_random_keys_use_the_alphabet():
    keys = monkey.random_keys(5000)

    assert len(keys) == 5000
    assert set(keys) == set(monkey.ALPHABET)


@pytest.mark.parametrize("value", ["", "0", "-1", "1.5", "abc", "²", "100000001"])
def test_rejects_invalid_batch_size(value):
    with pytest.raises(ValueError):
        monkey.parse_batch_size(value)


@pytest.mark.parametrize("text", ["", "En un lugar", "acción"])
def test_rejects_invalid_target(tmp_path, text):
    path = tmp_path / "target.txt"
    path.write_text(text, encoding="utf-8")

    with pytest.raises(ValueError):
        monkey.load_target(path)


@pytest.mark.parametrize("change", [{"target_length": 4}, {"best_length": 2}, {"current_length": 1}])
def test_rejects_stats_of_another_target(tmp_path, change):
    path = tmp_path / "stats.json"
    monkey.save_stats(path, new_stats("en un") | change)

    with pytest.raises(ValueError):
        monkey.load_stats(path, "en un")


def test_versioned_data_is_consistent():
    target = monkey.load_target(main.DATA_DIR / "target.txt")

    assert monkey.load_stats(main.DATA_DIR / "stats.json", target)["target_length"] == len(target)


def test_run_batch_saves_the_progress(tmp_path, monkeypatch):
    (tmp_path / "target.txt").write_text("en un\n", encoding="utf-8")
    monkey.save_stats(tmp_path / "stats.json", new_stats("en un"))
    monkeypatch.setattr(main, "DATA_DIR", tmp_path)
    monkeypatch.setenv("BATCH_SIZE", "1000")

    main.run_batch()

    stats = monkey.load_stats(tmp_path / "stats.json", "en un")
    assert (stats["total_keystrokes"], stats["total_batches"], len(stats["last_sample"])) == (1000, 1, 200)
