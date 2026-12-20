# P10 · Logic Circuit Simulator

A Python implementation of the P10 mini-project for *Discrete Mathematics in Code*. The program reads combinational logic circuits from text files, evaluates gates in topological order, verifies half/full/ripple-carry adders, builds sum-of-products circuits, checks Boolean theory results, and performs the NAND-only extension.

## Requirements

- Python 3.11 or newer
- `pytest`
- `matplotlib`

Install the dependencies from the project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run the project

Run all tasks on the supplied team data:

```powershell
python main.py --data data
```

Run the sample datasets:

```powershell
python main.py --data data_sample
```

The program prints the truth tables and gate counts, verifies the adders and theory checks, runs the NAND-only extension, and creates two plots in `results/`:

- `results/sop_gates.png`
- `results/adder_size_depth.png`

Run the tests:

```powershell
python -m pytest
```

## Data format

Circuit files are stored in `circuits/circuit_*.txt` and use this format:

```text
INPUTS a b c
OUTPUTS f
g1 = AND a b
f = XOR g1 c
```

Gate lines may be in any order. Supported gate types are `AND`, `OR`, `XOR`, and `NOT`.

Truth-table files use:

```text
FUNCTION F a b c
000 1
001 0
...
```

For this project, `data/truth_tables.txt` contains functions `F` and `G`, and `data/circuits/` contains three supplied circuit files.

## Features

### Core tasks

1. Reads and evaluates circuits using Kahn's topological sorting algorithm.
2. Prints complete truth tables and gate counts.
3. Constructs:
   - a half adder,
   - a full adder,
   - a configurable ripple-carry adder.
4. Verifies the 4-bit ripple-carry adder exhaustively over all $2^9=512$ combinations of two 4-bit inputs and an input carry.
5. Builds sum-of-products circuits from supplied truth tables and reports their gate counts.

### Theory checks

The program verifies that:

- an $n$-input circuit has $2^n$ truth-table rows;
- a two-variable Boolean function system contains 16 distinct functions;
- both De Morgan identities hold;
- the generated sum-of-products circuits reproduce their truth tables.

### Optional NAND extension

The implementation also converts circuits to NAND-only circuits, compares their truth tables with the originals, and calculates circuit depth.

## Experiments and plots

`main.py` creates two matplotlib plots:

1. `sop_gates.png`: sum-of-products gate counts for all 256 three-variable Boolean functions, compared with a theoretical upper bound.
2. `adder_size_depth.png`: gate count and circuit depth of ripple-carry adders from 1 to 8 bits.

## Project structure

| Path | Purpose |
| --- | --- |
| `main.py` | Command-line entry point and task runners |
| `circuits.py` | Circuit model, parser, evaluator, adders, theory checks, and extensions |
| `tests/test_circuits.py` | Unit and theory tests |
| `data/` | Supplied team data |
| `data_sample/` | Example datasets |
| `docs/` | Design document and submission forms |
| `results/` | Generated PNG plots |
| `requirements.txt` | Python dependencies |

## Tests

The test suite covers circuit parsing, comments and blank lines, topological evaluation, cycles and undefined signals, truth-table ordering, adders, sum-of-products construction, gate counts, Boolean theory, circuit depth, and NAND-only equivalence.

Run it with:

```powershell
python -m pytest
```
