"""P10 · Logic Circuit Simulator: run every core task on a data folder.

    python main.py --data data_sample     # the sample data that comes with the starter
    python main.py --data data            # your team's data
"""

import argparse
from pathlib import Path

import circuits as cc


def task(title, fn, *args):
    print(f"\n=== {title} ===")
    try:
        fn(*args)
    except NotImplementedError as e:
        print(f"[TODO] not implemented yet: {e}")


def print_table(circuit):
    print(" ".join(circuit.inputs), "|", " ".join(circuit.outputs))
    for ins, outs in cc.truth_table(circuit):
        print(" ".join(map(str, ins)), "|", " ".join(map(str, outs)))


def given_circuits(data: Path):
    for f in sorted((data / "circuits").glob("*.txt")):
        c = cc.read_circuit(f)
        print(f"\n{f.name}: {len(c.gates)} gates {cc.gate_count(c)}")
        print_table(c)


def adders(_data: Path):
    print("half adder:")
    print_table(cc.half_adder())
    print("\nfull adder:")
    print_table(cc.full_adder())
    rca = cc.ripple_carry_adder(4)
    print(f"\n4-bit ripple-carry adder: {len(rca.gates)} gates {cc.gate_count(rca)}")
    print("agrees with integer addition on all 2^9 inputs:", cc.verify_adder(rca, 4))


def sop(data: Path):
    for name, (variables, table) in cc.read_truth_tables(data / "truth_tables.txt").items():
        c = cc.sum_of_products(variables, table)
        ok = all(cc.evaluate(c, dict(zip(variables, map(int, row))))[c.outputs[0]] == v for row, v in table.items())
        print(f"{name}: sum-of-products circuit with {len(c.gates)} gates {cc.gate_count(c)}, correct: {ok}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default="data_sample", help="data folder (default: data_sample)")
    data = Path(ap.parse_args().data)
    task("Truth tables of the given circuits", given_circuits, data)
    task("Half adder, full adder and 4-bit adder", adders, data)
    task("Sum-of-products circuits for your functions", sop, data)


if __name__ == "__main__":
    main()
