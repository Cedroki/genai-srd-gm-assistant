from srdgm.tools import calculator


def test_basic_arithmetic():
    assert calculator("8 + 3 + 4")["result"] == 15
    assert calculator("1500 - 120")["result"] == 1380


def test_precedence_and_unary():
    assert calculator("2 + 3 * 4")["result"] == 14
    assert calculator("-5 + 2")["result"] == -3


def test_rejects_names_and_calls():
    assert "error" in calculator("__import__('os').system('x')")
    assert "error" in calculator("abs(-1)")


def test_division_by_zero_is_an_error_not_a_crash():
    assert "error" in calculator("1 / 0")
