"""P10 · Logic Circuit Simulator.

A circuit has input names, output names and gates. Each gate has a name, a type
(AND, OR, XOR with two inputs; NOT with one) and the names of its inputs, which are
circuit inputs or other gates. Signals are 0 or 1. A circuit is a directed acyclic
graph of gates: evaluate it in topological order (compare P6).
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Circuit:
    inputs: list[str]
    outputs: list[str]
    gates: dict[str, tuple[str, list[str]]] = field(default_factory=dict)   # name -> (type, inputs)

    def add_gate(self, name: str, gate_type: str, *args: str) -> str:
        """Add a gate and return its name, so that circuits can be built in code."""
        if name in self.gates or name in self.inputs:
            raise ValueError(f"duplicate signal name {name!r}")
        self.gates[name] = (gate_type, list(args))
        return name


def read_circuit(path) -> Circuit:
    """Read 'INPUTS a b c', 'OUTPUTS f', then gate lines 'name = TYPE x [y]' (any order)."""
    
    with open(path) as f:
        lines = f.read().strip().splitlines()
        for line in lines:
            if line.startswith("#"):
                lines.remove(line)
            line.strip()

    inputs = lines[0].split()[1:]
    outputs = lines[1].split()[1:]
    c = Circuit(inputs, outputs)

    for line in lines[2:]:
        name, rest = line.split("=", 1)
        name = name.strip()
        gate_type, *args = rest.split()
        c.add_gate(name, gate_type, *args)
    
    return c


def evaluate(circuit: Circuit, values: dict[str, int]) -> dict[str, int]:
    """The value of every output for the given input values (0 or 1).

    The gates may be listed in any order: evaluate them in topological order.
    """

    gate_depth: dict[str, int] = {name: 0 for name in circuit.gates}
    for name, gate in circuit.gates.items():
        for input_name in gate[1]:
            if input_name in circuit.gates:
                gate_depth[input_name] = max(gate_depth[name], gate_depth[input_name]) + 1

    ordered_gates: list[str] = sorted(circuit.gates, key=lambda name: gate_depth[name], reverse=True)

    gate_values: dict[str, int] = {name: values[name] for name in circuit.inputs}
    for name in ordered_gates:
        gate_type, inputs = circuit.gates[name]
        input_values = [gate_values[input_name] for input_name in inputs]
        if gate_type == "NOT":
            gate_values[name] = 1 - input_values[0]
        elif gate_type == "AND":
            gate_values[name] = all(input_values)
        elif gate_type == "OR":
            gate_values[name] = any(input_values)
        elif gate_type == "XOR":
            gate_values[name] = sum(input_values) % 2

    return {name: gate_values[name] for name in circuit.outputs}


def truth_table(circuit: Circuit) -> list[tuple[tuple[int, ...], tuple[int, ...]]]:
    """All 2^n rows as (input bits, output bits), inputs in the order of circuit.inputs,
    rows in the order 00..0, 00..1, ..., 11..1."""
    raise NotImplementedError("truth_table")


def gate_count(circuit: Circuit) -> dict[str, int]:
    """How many gates of each type."""

    Counter = {gate_type: 0 for gate_type in ["AND", "OR", "XOR", "NOT"]}
    for gate_type, _ in circuit.gates.values():
        Counter[gate_type] += 1
        
    return Counter


def half_adder() -> Circuit:
    """Inputs x, y; outputs s = x XOR y, c = x AND y."""
    raise NotImplementedError("half_adder")


def full_adder() -> Circuit:
    """Inputs x, y, cin; outputs s = x XOR y XOR cin, cout = x·y + cin·(x XOR y)."""
    raise NotImplementedError("full_adder")


def ripple_carry_adder(bits: int = 4) -> Circuit:
    """Inputs x0..x3, y0..y3 (bit 0 is the least significant) and cin;
    outputs s0..s3 and cout. Chain full adders."""
    raise NotImplementedError("ripple_carry_adder")


def verify_adder(circuit: Circuit, bits: int = 4) -> bool:
    """Compare with integer addition for all 2^(2*bits + 1) inputs."""
    raise NotImplementedError("verify_adder")


def read_truth_tables(path) -> dict[str, tuple[list[str], dict[str, int]]]:
    """Read truth_tables.txt: function name -> (variables, {"010": 1, ...})."""
    raise NotImplementedError("read_truth_tables")


def sum_of_products(variables: list[str], table: dict[str, int]) -> Circuit:
    """A circuit for the function: the OR of one product term per input row with value 1."""
    raise NotImplementedError("sum_of_products")


# --- extensions (optional) ------------------------------------------------------

def to_nand_only(circuit: Circuit) -> Circuit:
    """(b) An equivalent circuit that uses only NAND gates."""
    raise NotImplementedError("to_nand_only")


def depth(circuit: Circuit) -> int:
    """(c) The number of gates on the longest path from an input to an output."""
    raise NotImplementedError("depth")
