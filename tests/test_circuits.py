"""Tests for the core functions. Run from the project folder:  python -m pytest

They pass once you implement circuits.py. Add your own tests.
"""

import circuits as cc


def xor_from_basic_gates():
    # x XOR y = (x OR y) AND NOT (x AND y); gates added in a scrambled order on purpose
    c = cc.Circuit(inputs=["x", "y"], outputs=["f"])
    c.add_gate("f", "AND", "o", "n")
    c.add_gate("n", "NOT", "a")
    c.add_gate("o", "OR", "x", "y")
    c.add_gate("a", "AND", "x", "y")
    return c


def test_evaluate_any_order():
    c = xor_from_basic_gates()
    assert [cc.evaluate(c, {"x": x, "y": y})["f"] for x in (0, 1) for y in (0, 1)] == [0, 1, 1, 0]


def test_truth_table_order():
    rows = cc.truth_table(xor_from_basic_gates())
    assert [ins for ins, _ in rows] == [(0, 0), (0, 1), (1, 0), (1, 1)]


def test_half_adder():
    rows = dict(cc.truth_table(cc.half_adder()))
    assert rows[(1, 1)] == (0, 1)       # 1 + 1 = 10 in binary: s = 0, c = 1
    assert rows[(1, 0)] == (1, 0)


def test_ripple_carry_adder():
    assert cc.verify_adder(cc.ripple_carry_adder(4), 4)


def test_sum_of_products():
    table = {"00": 0, "01": 1, "10": 1, "11": 1}           # x OR y
    c = cc.sum_of_products(["x", "y"], table)
    assert all(cc.evaluate(c, {"x": int(r[0]), "y": int(r[1])})[c.outputs[0]] == v for r, v in table.items())
