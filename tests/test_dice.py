import random

from srdgm.tools import dice


def test_average_min_max_of_simple_expression():
    r = dice("2d6+3")
    assert (r["average"], r["min"], r["max"]) == (10.0, 5.0, 15.0)


def test_fireball_average():
    assert dice("8d6")["average"] == 28.0


def test_implicit_single_die():
    assert dice("d20")["max"] == 20


def test_roll_is_reproducible_with_seed():
    a = dice("4d8", random.Random(1001))["example_roll"]
    b = dice("4d8", random.Random(1001))["example_roll"]
    assert a == b


def test_roll_stays_within_bounds():
    for seed in range(50):
        r = dice("3d6+2", random.Random(seed))
        assert r["min"] <= r["example_roll"] <= r["max"]


def test_invalid_expressions():
    assert "error" in dice("hello")
    assert "error" in dice("")
    assert "error" in dice("2000d6")
