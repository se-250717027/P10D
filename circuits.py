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

    # Kahn's algorithm: a gate is ready once all of its gate inputs are computed.
    waiting: dict[str, int] = {}                 # gate -> number of gate inputs not yet ordered
    users: dict[str, list[str]] = {name: [] for name in circuit.gates}   # gate -> gates fed by it
    for name, (_, inputs) in circuit.gates.items():
        waiting[name] = 0
        for input_name in inputs:
            if input_name in circuit.gates:
                waiting[name] += 1
                users[input_name].append(name)

    ready: list[str] = [name for name in circuit.gates if waiting[name] == 0]
    ordered_gates: list[str] = []
    while ready:
        name = ready.pop()
        ordered_gates.append(name)
        for user in users[name]:
            waiting[user] -= 1
            if waiting[user] == 0:
                ready.append(user)

    if len(ordered_gates) != len(circuit.gates):
        raise ValueError("circuit contains a cycle")

    gate_values: dict[str, int] = {name: values[name] for name in circuit.inputs}
    for name in ordered_gates:
        gate_type, inputs = circuit.gates[name]
        input_values = [gate_values[input_name] for input_name in inputs]
        if gate_type == "NOT":
            gate_values[name] = 1 - input_values[0]
        elif gate_type == "AND":
            gate_values[name] = (int)(all(input_values))
        elif gate_type == "OR":
            gate_values[name] = (int)(any(input_values))
        elif gate_type == "XOR":
            gate_values[name] = (int)(sum(input_values) % 2)

    return {name: gate_values[name] for name in circuit.outputs}


def truth_table(circuit: Circuit) -> list[tuple[tuple[int, ...], tuple[int, ...]]]:
    """All 2^n rows as (input bits, output bits), inputs in the order of circuit.inputs,
    rows in the order 00..0, 00..1, ..., 11..1."""

    length = len(circuit.inputs)
    table: list[tuple[tuple[int, ...], tuple[int, ...]]] = []

    for i in range(2**length):
        input_bits = tuple((i >> (length - 1 - j)) & 1 for j in range(length))  # inputs in circuit.inputs order
        values = dict(zip(circuit.inputs, input_bits))          # input name -> value

        output_values = evaluate(circuit, values)
        output_bits = tuple(output_values[name] for name in circuit.outputs)
        table.append((input_bits, output_bits))

    return table


def gate_count(circuit: Circuit) -> dict[str, int]:
    """How many gates of each type."""

    Counter = {gate_type: 0 for gate_type in ["AND", "OR", "XOR", "NOT"]}
    for gate_type, _ in circuit.gates.values():
        Counter[gate_type] += 1
        
    return Counter


def half_adder() -> Circuit:
    """Inputs x, y; outputs s = x XOR y, c = x AND y."""

    c = Circuit(inputs=["x", "y"], outputs=["s", "c"])
    c.add_gate("s", "XOR", "x", "y")
    c.add_gate("c", "AND", "x", "y")
    return c


def full_adder() -> Circuit:
    """Inputs x, y, cin; outputs s = x XOR y XOR cin, cout = x·y + cin·(x XOR y)."""

    c = Circuit(inputs=["x", "y", "cin"], outputs=["s", "cout"])
    c.add_gate("x_AND_y", "AND", "x", "y")
    c.add_gate("x_XOR_y", "XOR", "x", "y")
    c.add_gate("cin_AND_x_XOR_y", "AND", "cin", "x_XOR_y")
    c.add_gate("s", "XOR", "cin", "x_XOR_y")
    c.add_gate("cout", "OR", "x_AND_y", "cin_AND_x_XOR_y")
    return c


def ripple_carry_adder(bits: int = 4) -> Circuit:
    """Inputs x0..x3, y0..y3 (bit 0 is the least significant) and cin;
    outputs s0..s3 and cout. Chain full adders."""

    inputs = [f"x{i}" for i in range(bits)] + [f"y{i}" for i in range(bits)] + ["cin"]
    outputs = [f"s{i}" for i in range(bits)] + ["cout"]

    c = Circuit(inputs=inputs, outputs=outputs)
    for i in range(bits):
        x = f"x{i}"
        y = f"y{i}"
        cin = "cin" if i == 0 else f"cout_{i-1}"        # the carry from the previous bit
        s = f"s{i}"
        cout = "cout" if i == bits - 1 else f"cout_{i}" # the carry to the next bit

        c.add_gate(f"x_AND_y_{i}", "AND", x, y)
        c.add_gate(f"x_XOR_y_{i}", "XOR", x, y)
        c.add_gate(f"cin_AND_x_XOR_y_{i}", "AND", cin, f"x_XOR_y_{i}")
        c.add_gate(s, "XOR", cin, f"x_XOR_y_{i}")
        c.add_gate(cout, "OR", f"x_AND_y_{i}", f"cin_AND_x_XOR_y_{i}")
    
    return c


def verify_adder(circuit: Circuit, bits: int = 4) -> bool:
    """Compare with integer addition for all 2^(2*bits + 1) inputs."""
    
    for x in range(2**bits):
        for y in range(2**bits):
            for cin in (0, 1):
                x_bits = [(x >> k) & 1 for k in range(bits)]
                y_bits = [(y >> k) & 1 for k in range(bits)]
                inputs = {f"x{k}": x_bits[k] for k in range(bits)}
                inputs.update({f"y{k}": y_bits[k] for k in range(bits)})
                inputs["cin"] = cin

                outputs = evaluate(circuit, inputs)
                s_bits = [outputs[f"s{k}"] for k in range(bits)]
                cout = outputs["cout"]

                sum_int = x + y + cin
                expected_s_bits = [(sum_int >> k) & 1 for k in range(bits)]
                expected_cout = (sum_int >> bits) & 1

                if s_bits != expected_s_bits or cout != expected_cout:
                    return False
    return True


def read_truth_tables(path) -> dict[str, tuple[list[str], dict[str, int]]]:
    """Read truth_tables.txt: function name -> (variables, {"010": 1, ...})."""

    with open(path) as f:
        lines = f.read().strip().splitlines()
        for line in lines:
            if line.startswith("#"):
                lines.remove(line)
            line.strip()

    # Function name, variables, then rows of binary values.
    tables: dict[str, tuple[list[str], dict[str, int]]] = {} 
    current_function = None

    for line in lines:
        if line.startswith("FUNCTION"):
            _, name, *variables = line.split()
            tables[name] = (variables, {})
            current_function = name

        elif current_function is not None:
            row, value = line.split()
            tables[current_function][1][row] = int(value)

    return tables


def sum_of_products(variables: list[str], table: dict[str, int]) -> Circuit:
    """A circuit for the function: the OR of one product term per input row with value 1."""

    c = Circuit(inputs=variables, outputs=["f"])
    product_terms = []

    for row, value in table.items(): # row is a string of bits, value is 0 or 1
        if value == 1:  # we ignore rows where the function output is 0 because they don't contribute to the sum of products
            term_name = f"term_{row}"
            inputs_for_term = []

            for var, bit in zip(variables, row): # for each variable and its corresponding bit in the row
                if bit == "1":
                    inputs_for_term.append(var)  # If the bit is 1, we use the variable directly
                else:
                    not_var = f"not_{var}_{row}" # Else we create a NOT gate for the variable
                    c.add_gate(not_var, "NOT", var)
                    inputs_for_term.append(not_var)

            # Add the AND gate for this product term because it combines all the inputs for this specific row
            c.add_gate(term_name, "AND", *inputs_for_term)
            product_terms.append(term_name)

    if product_terms:
        c.add_gate("f", "OR", *product_terms)
    else:
        # If there are no product terms (function is always 0), we can add a constant 0 output
        c.add_gate("f", "XOR", variables[0], variables[0])  # This will always be 0

    return c


# --- extensions (optional) ------------------------------------------------------

def to_nand_only(circuit: Circuit) -> Circuit:
    """(b) An equivalent circuit that uses only NAND gates."""
    raise NotImplementedError("to_nand_only")


def depth(circuit: Circuit) -> int:
    """(c) The number of gates on the longest path from an input to an output."""
    raise NotImplementedError("depth")
