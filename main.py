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


def data_folders(root: Path) -> list[Path]:
    """The folders that hold circuits/ and truth_tables.txt: root itself, or else the folders
    inside it (data_sample has one for each sample team)."""
    return sorted(f.parent for f in root.rglob("truth_tables.txt") if (f.parent / "circuits").is_dir())


def print_table(circuit):
    print(" ".join(circuit.inputs), "|", " ".join(circuit.outputs))
    for ins, outs in cc.truth_table(circuit):
        print(" ".join(map(str, ins)), "|", " ".join(map(str, outs)))


def given_circuits(data: Path):
    for f in sorted((data / "circuits").glob("*.txt")):
        c = cc.read_circuit(f)
        print(f"\n{f.name}: {len(c.gates)} gates {cc.gate_count(c)}")
        print_table(c)


def adders():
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


def theory(folders: list[Path]):
    circuits = [cc.read_circuit(f) for data in folders for f in sorted((data / "circuits").glob("*.txt"))]
    circuits += [cc.half_adder(), cc.full_adder(), cc.ripple_carry_adder(4)]
    ok = all(cc.rows_match_theory(c) for c in circuits)
    print(f"n inputs give 2^n rows, for all {len(circuits)} circuits: {ok}")
    for n in (1, 2, 3):
        print(f"distinct Boolean functions of {n} variables: {cc.count_distinct_functions(n)}"
              f" (theory 2^(2^{n}) = {2 ** (2 ** n)})")
    first, second = cc.de_morgan_holds()
    print(f"De Morgan NOT(x AND y) = NOT x OR NOT y: {first}")
    print(f"De Morgan NOT(x OR y) = NOT x AND NOT y: {second}")


def extensions(data: Path):
    for f in sorted((data / "circuits").glob("*.txt")):
        c = cc.read_circuit(f)
        nand = cc.to_nand_only(c)
        same = cc.truth_table(c) == cc.truth_table(nand)
        print(f"{f.name}: depth {cc.depth(c)}, {len(c.gates)} gates -> {len(nand.gates)} NAND gates,"
              f" same truth table: {same}")
    rca = cc.ripple_carry_adder(4)
    print(f"4-bit adder: depth {cc.depth(rca)}, NAND-only version correct: {cc.verify_adder(cc.to_nand_only(rca), 4)}")


def plots(out: Path = Path("results")):
    import matplotlib
    matplotlib.use("Agg")                       # write files, no window
    import matplotlib.pyplot as plt

    out.mkdir(exist_ok=True)

    # 1. Sum of products: gates against the number m of rows with value 1, all 256 functions of 3 variables.
    n = 3
    variables = [f"x{i}" for i in range(n)]
    ms, gates = [], []
    for table in cc.all_boolean_functions(n):
        m = sum(table.values())
        if m == 0:
            continue                             # constant 0 is a special case (one XOR gate)
        ms.append(m)
        gates.append(len(cc.sum_of_products(variables, table).gates))
    bound = [m * (n - 1) + (m - 1) + n for m in range(1, 2 ** n + 1)]   # AND + OR + at most n NOT
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.scatter(ms, gates, alpha=0.4, label="sum-of-products circuit")
    ax.plot(range(1, 2 ** n + 1), bound, color="black", label="bound m(n-1) + (m-1) + n")
    ax.set_xlabel("rows with value 1 (m)")
    ax.set_ylabel("gates")
    ax.set_title("Sum of products, all functions of 3 variables")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "sop_gates.png", dpi=150)
    plt.close(fig)

    # 2. Ripple-carry adder: gates and depth against the number of bits.
    bits = list(range(1, 9))
    adders = [cc.ripple_carry_adder(b) for b in bits]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(bits, [len(a.gates) for a in adders], marker="o", label="gates (theory 5b)")
    ax.plot(bits, [cc.depth(a) for a in adders], marker="s", label="depth (theory 2b + 1)")
    ax.set_xlabel("bits (b)")
    ax.set_ylabel("count")
    ax.set_title("Ripple-carry adder")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "adder_size_depth.png", dpi=150)
    plt.close(fig)

    print(f"saved {out / 'sop_gates.png'} and {out / 'adder_size_depth.png'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default="data_sample", help="data folder (default: data_sample)")
    root = Path(ap.parse_args().data)
    folders = data_folders(root)
    if not folders:
        ap.error(f"no folder with circuits/ and truth_tables.txt found in {root}")

    for data in folders:
        task(f"Truth tables of the given circuits ({data.name})", given_circuits, data)
        task(f"Sum-of-products circuits for your functions ({data.name})", sop, data)
        task(f"Extensions: depth and NAND-only circuits ({data.name})", extensions, data)
    task("Half adder, full adder and 4-bit adder", adders)
    task("Theory checks", theory, folders)
    task("Plots", plots)


if __name__ == "__main__":
    main()
