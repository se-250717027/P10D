"""Tests for the core functions. Run from the project folder:  python -m pytest

They pass once you implement circuits.py. Add your own tests.
"""

from pathlib import Path

import pytest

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


# --- tests from the design document (section 5) ---------------------------------

SAMPLE = Path(__file__).resolve().parent.parent / "data_sample" / "P10A" / "P10A_data"


def test_read_circuit_skips_comments_and_blank_lines(tmp_path):
    f = tmp_path / "c.txt"
    f.write_text("# first comment\n# second comment\n\nINPUTS a b\nOUTPUTS f\n\nf = AND a b  # end\n")
    c = cc.read_circuit(f)
    assert c.inputs == ["a", "b"]
    assert c.outputs == ["f"]
    assert c.gates == {"f": ("AND", ["a", "b"])}


def test_evaluate_not_chain_output_first():
    c = cc.Circuit(inputs=["x"], outputs=["f"])
    c.add_gate("f", "NOT", "n3")
    c.add_gate("n3", "NOT", "n2")
    c.add_gate("n2", "NOT", "n1")
    c.add_gate("n1", "NOT", "x")
    assert cc.evaluate(c, {"x": 0})["f"] == 0        # even number of NOTs
    assert cc.evaluate(c, {"x": 1})["f"] == 1


def test_evaluate_cycle_raises():
    c = cc.Circuit(inputs=["x"], outputs=["f"])
    c.add_gate("f", "AND", "x", "g")
    c.add_gate("g", "OR", "x", "f")
    with pytest.raises(ValueError):
        cc.evaluate(c, {"x": 1})


def test_evaluate_undefined_signal_raises():
    c = cc.Circuit(inputs=["x"], outputs=["f"])
    c.add_gate("f", "AND", "x", "missing")
    with pytest.raises(ValueError):
        cc.evaluate(c, {"x": 1})


def test_truth_table_rows():
    rows = cc.truth_table(xor_from_basic_gates())
    assert len(rows) == 4
    assert [outs for _, outs in rows] == [(0,), (1,), (1,), (0,)]


def test_gate_count_xor():
    assert cc.gate_count(xor_from_basic_gates()) == {"AND": 2, "OR": 1, "XOR": 0, "NOT": 1}


def test_full_adder_all_rows():
    for (x, y, cin), (s, cout) in cc.truth_table(cc.full_adder()):
        assert 2 * cout + s == x + y + cin
    assert dict(cc.truth_table(cc.full_adder()))[(1, 1, 1)] == (1, 1)


def adder_inputs(x, y, cin, bits=4):
    values = {f"x{k}": (x >> k) & 1 for k in range(bits)}
    values.update({f"y{k}": (y >> k) & 1 for k in range(bits)})
    values["cin"] = cin
    return values


@pytest.mark.parametrize("x, y, cin", [(15, 1, 0), (9, 6, 1)])
def test_ripple_carry_adder_sixteen(x, y, cin):
    out = cc.evaluate(cc.ripple_carry_adder(4), adder_inputs(x, y, cin))
    assert [out[f"s{k}"] for k in range(4)] == [0, 0, 0, 0]
    assert out["cout"] == 1


def test_ripple_carry_adder_gate_count():
    c = cc.ripple_carry_adder(4)
    assert len(c.gates) == 20
    assert cc.gate_count(c) == {"AND": 8, "OR": 4, "XOR": 8, "NOT": 0}


def test_read_truth_tables(tmp_path):
    f = tmp_path / "t.txt"
    f.write_text("# comment\n# another\nFUNCTION F x y\n00 0\n01 1\n\n10 1\n11 0\n")
    assert cc.read_truth_tables(f) == {"F": (["x", "y"], {"00": 0, "01": 1, "10": 1, "11": 0})}


def test_read_truth_tables_sample():
    tables = cc.read_truth_tables(SAMPLE / "truth_tables.txt")
    variables_f, table_f = tables["F"]
    variables_g, table_g = tables["G"]
    assert len(variables_f) == 3 and len(table_f) == 8
    assert len(variables_g) == 4 and len(table_g) == 16


def test_sum_of_products_constant_zero():
    table = {"00": 0, "01": 0, "10": 0, "11": 0}
    c = cc.sum_of_products(["x", "y"], table)
    assert all(outs == (0,) for _, outs in cc.truth_table(c))


def test_sum_of_products_sample_f():
    variables, table = cc.read_truth_tables(SAMPLE / "truth_tables.txt")["F"]
    c = cc.sum_of_products(variables, table)
    assert all(cc.evaluate(c, dict(zip(variables, map(int, row))))["f"] == v for row, v in table.items())
    assert cc.gate_count(c) == {"AND": 10, "OR": 4, "XOR": 0, "NOT": 3}


def test_sum_of_products_two_input_gates():
    for table in cc.all_boolean_functions(3):
        c = cc.sum_of_products(["a", "b", "c"], table)
        assert all(len(inputs) <= 2 for _, inputs in c.gates.values())


# --- theory checks ----------------------------------------------------------------

def test_rows_are_two_to_the_n():
    for f in sorted((SAMPLE / "circuits").glob("*.txt")):
        assert cc.rows_match_theory(cc.read_circuit(f))


def test_sixteen_functions_of_two_variables():
    assert len(cc.all_boolean_functions(2)) == 16
    assert cc.count_distinct_functions(2) == 16


def test_de_morgan():
    assert cc.de_morgan_holds() == (True, True)


# --- extensions -------------------------------------------------------------------

def test_depth():
    assert cc.depth(xor_from_basic_gates()) == 3          # x -> AND -> NOT -> AND
    assert cc.depth(cc.half_adder()) == 1
    assert cc.depth(cc.ripple_carry_adder(4)) == 9        # 2 * bits + 1


def test_nand_only_same_truth_table():
    for f in sorted((SAMPLE / "circuits").glob("*.txt")):
        c = cc.read_circuit(f)
        nand = cc.to_nand_only(c)
        assert all(gate_type == "NAND" for gate_type, _ in nand.gates.values())
        assert cc.truth_table(nand) == cc.truth_table(c)


def test_nand_only_adder():
    assert cc.verify_adder(cc.to_nand_only(cc.ripple_carry_adder(4)), 4)
