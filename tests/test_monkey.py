import random
from datetime import UTC, datetime, timedelta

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


@pytest.mark.parametrize(
    ("last_updated", "expected"),
    [
        (None, 1),
        ("2027-01-01T18:18:49Z", 1),
        ("2027-01-01T17:59:59Z", 1),
        ("2027-01-01T16:23:00Z", 2),
        ("2027-01-01T09:55:31Z", 9),
        ("2026-12-01T00:00:00Z", 24),
        ("2027-01-02T00:00:00Z", 1),
    ],
)
def test_counts_one_batch_for_each_hour_since_the_last(last_updated, expected):
    now = datetime(2027, 1, 1, 18, 20, tzinfo=UTC)

    assert monkey.pending_batches(last_updated, now) == expected


def test_run_batches_catches_up_with_batches_of_the_same_size(tmp_path, monkeypatch):
    last_updated = (datetime.now(UTC) - timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
    (tmp_path / "target.txt").write_text("en un\n", encoding="utf-8")
    monkey.save_stats(tmp_path / "stats.json", new_stats("en un") | {"last_updated_utc": last_updated})
    monkeypatch.setattr(main, "DATA_DIR", tmp_path)
    monkeypatch.setenv("BATCH_SIZE", "1000")

    main.run_batches()

    stats = monkey.load_stats(tmp_path / "stats.json", "en un")
    assert (stats["total_keystrokes"], stats["total_batches"]) == (24_000, 24)


def test_run_batches_saves_the_progress(tmp_path, monkeypatch):
    (tmp_path / "target.txt").write_text("en un\n", encoding="utf-8")
    monkey.save_stats(tmp_path / "stats.json", new_stats("en un"))
    monkeypatch.setattr(main, "DATA_DIR", tmp_path)
    monkeypatch.setenv("BATCH_SIZE", "1000")

    main.run_batches()

    stats = monkey.load_stats(tmp_path / "stats.json", "en un")
    assert (stats["total_keystrokes"], stats["total_batches"], len(stats["last_sample"])) == (1000, 1, 200)
