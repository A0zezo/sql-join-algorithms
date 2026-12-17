import random

import pytest

from joins import hash_join, nested_loop_join, sort_merge_join

ALGORITHMS = (nested_loop_join, hash_join, sort_merge_join)


def tables(seed=0, n_left=50, n_right=40):
    rng = random.Random(seed)
    left = [{"id": rng.randint(0, 20), "name": f"L{i}"} for i in range(n_left)]
    right = [{"id": rng.randint(0, 20), "score": rng.randint(0, 100)} for i in range(n_right)]
    return left, right


def test_all_algorithms_agree_on_random_tables():
    left, right = tables()
    results = [algorithm(left, right, "id") for algorithm in ALGORITHMS]
    normalised = [sorted(map(lambda row: tuple(sorted(row.items())), result)) for result in results]
    assert normalised[0] == normalised[1] == normalised[2]
    assert len(results[0]) > 0


def test_duplicate_keys_produce_the_cartesian_product():
    left = [{"id": 1, "a": "x"}, {"id": 1, "a": "y"}]
    right = [{"id": 1, "b": "p"}, {"id": 1, "b": "q"}]
    for algorithm in ALGORITHMS:
        assert len(algorithm(left, right, "id")) == 4


def test_empty_inputs():
    for algorithm in ALGORITHMS:
        assert algorithm([], [{"id": 1}], "id") == []
        assert algorithm([{"id": 1}], [], "id") == []
        assert algorithm([], [], "id") == []


def test_no_matches():
    for algorithm in ALGORITHMS:
        assert algorithm([{"id": 1}], [{"id": 2}], "id") == []


def test_columns_are_merged_and_the_key_appears_once():
    left = [{"id": 7, "name": "left"}]
    right = [{"id": 7, "name": "right", "extra": 1}]
    for algorithm in ALGORITHMS:
        row = algorithm(left, right, "id")[0]
        assert row["id"] == 7
        assert row["name"] == "right"          # the right side wins on a column clash
        assert row["extra"] == 1
        assert list(row).count("id") == 1


def test_validation():
    for algorithm in ALGORITHMS:
        with pytest.raises(KeyError):
            algorithm([{"other": 1}], [{"id": 1}], "id")
        with pytest.raises(KeyError):
            algorithm([{"id": 1}], [{"other": 1}], "id")
        with pytest.raises(TypeError):
            algorithm([{"id": 1}], [{"id": 1}], 5)


def test_input_order_is_not_mutated():
    left, right = tables(seed=1)
    before_left = [dict(row) for row in left]
    before_right = [dict(row) for row in right]
    for algorithm in ALGORITHMS:
        algorithm(left, right, "id")
    assert left == before_left and right == before_right
