# P10 · Logic Circuit Simulator ★★★

Starter code for the mini project *Discrete Mathematics in Code*. The full task description, rules and grading are in the project document; this README only explains the starter.

## Quick start

```bash
python main.py --data data_sample     # runs every core task; unfinished ones print [TODO]
python -m pytest                      # runs the tests
```

When your team's data is published, copy it into a folder `data/` and run `python main.py --data data`. All results in your report must come from your own data.

## Files

| File | What it is |
| --- | --- |
| `main.py` | Runs all core tasks on a data folder. Extend it as you go. |
| `circuits.py` | The `Circuit` class is **provided**. **You write:** reading, evaluation in topological order, truth tables, adders, sum of products, extensions. |
| `tests/test_circuits.py` | First tests; add your own. |
| `data_sample/` | Sample data in the same format as your team's data. |
| `docs/` | Templates: design document, report outline, AI use declaration, contribution form. |

## Data format

- `circuits/circuit_*.txt`: `INPUTS a b c`, `OUTPUTS f`, then one gate per line as `name = TYPE input1 [input2]` with TYPE in AND, OR, XOR (two inputs) and NOT (one input). **Gates are listed in no particular order.**
- `truth_tables.txt`: your functions F (3 variables) and G (4 variables): a line `FUNCTION name variables`, then one line per input row, `bits value`.

## Core tasks → functions

1. Read circuits, evaluate them and print their truth tables → `read_circuit`, `evaluate`, `truth_table`
2. Half adder, full adder and 4-bit ripple-carry adder from AND, OR, NOT and XOR → `half_adder`, `full_adder`, `ripple_carry_adder`
3. Verify the 4-bit adder against integer addition for all 2⁹ inputs → `verify_adder`
4. A sum-of-products circuit from a truth table, with its gate count → `read_truth_tables`, `sum_of_products`, `gate_count`

**Theory to check:** n inputs give 2ⁿ rows; there are 2^(2ⁿ) Boolean functions of n variables (enumerate the 16 for n = 2); De Morgan's laws hold for gates.

## Rules (short version)

- Python 3.11+, standard library and matplotlib only.
- Every team member must be able to explain every line. Declare AI use in `docs/ai_use_declaration.md`.
- The final zip contains the code, tests, this README (rewritten for your solution), the report, the AI declaration and one contribution form per member.
