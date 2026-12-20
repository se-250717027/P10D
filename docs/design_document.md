# P10D Design Document

* **Team:** P10D
* **Project:** P10 Logic Circuit Simulator
* **Repository:** `se-250717027/P10D`
* **Members:** Seda Nur Yeşilvan, Sadık Yakut

---

## 1. The problem in your own words

Our program simulates combinational logic circuits built from `AND`, `OR`, `XOR`, and `NOT` gates. It reads circuits from text files, evaluates them in topological order, and prints their full truth tables. It also builds a half adder, a full adder, and a 4-bit ripple-carry adder from basic gates and checks the adder against integer addition for all $2^9$ inputs. Finally, it turns the truth tables of functions into sum-of-products circuits and reports how many gates of each type they use.

---

## 2. Data Structures

| Structure | Type | Purpose |
| :--- | :--- | :--- |
| `Circuit.inputs`, `Circuit.outputs` | `list[str]` | To create fixed column order of the truth tables. |
| `Circuit.gates` | `dict[str, tuple[str, list[str]]]`, `name` $\rightarrow$ `(type, input names)` | $O(1)$ lookup of a gate by unique name. |
| Signal values | `dict[str, int]`, `name` $\rightarrow$ `0` or `1` | Holds inputs and every computed gate value during one evaluation. |
| Truth table | `list[tuple[tuple[int, ...], tuple[int, ...]]]` | One `(input bits, output bits)` pair per row, rows in order `00..0` to `11..1`. |
| Functions (from `truth_tables.txt`) | `dict[str, tuple[list[str], dict[str, int]]]` | The bit string is a natural key for a row and matches the file format. |
| Gate counts | `dict[str, int]`, `type` $\rightarrow$ `count` | Same keys (`AND`, `OR`, `XOR`, `NOT`) for every circuit, so results are easy to compare. |

---

## 3. Algorithms

* **Reading a circuit:** Skip blank lines and lines starting with `#`. The `INPUTS` and `OUTPUTS` lines give the signal names; every other line `name = TYPE x [y]` becomes one gate.
* **Evaluation in topological order:** A gate can only be computed after all its inputs. We use Kahn's algorithm, which also detects cycles and undefined signals.
* **Truth table:** $2^n$ input rows in the order `00..0`, `00..1`, $\dots$, `11..1`; we evaluate the circuit once per row.
* **Adders:**
  * **Half adder:** $s = x \text{ XOR } y$, $c = x \text{ AND } y$ (2 gates).
  * **Full adder:** Two half adders and one `OR`: $s = x \text{ XOR } y \text{ XOR } c_{\text{in}}$, $c_{\text{out}} = x \cdot y + c_{\text{in}} \cdot (x \text{ XOR } y)$ (5 gates: 2 `XOR`, 2 `AND`, 1 `OR`).
  * **4-bit ripple-carry adder:** Four full adders in a chain; the carry out of bit $i$ is the carry in of bit $i+1$. Gate names get a bit suffix (for example `s0`, `c1`) so they stay unique. Total: 20 gates (8 `XOR`, 8 `AND`, 4 `OR`).
* **Sum of products:** For every row with value `1`, `AND` the literals ($x$ or $\text{NOT } x$), then `OR` the terms; `NOT` gates are shared. With $n$ variables and $m$ ones: at most $n$ `NOT`, $m(n - 1)$ `AND`, $m - 1$ `OR`.

---

## 4. Theory to check

| Result from the course | How the program checks it |
| :--- | :--- |
| $n$ inputs give $2^n$ rows | `assert len(truth_table(c)) == 2 ** n` for every circuit. |
| There are $2^{2^n}$ Boolean functions of $n$ variables | For $n = 2$, build all 16 output vectors with `sum_of_products` and check the 16 tables differ. |
| De Morgan's laws | Compare the tables of $\text{NOT}(x \text{ AND } y)$ and $(\text{NOT } x) \text{ OR } (\text{NOT } y)$, and of $\text{NOT}(x \text{ OR } y)$ and $(\text{NOT } x) \text{ AND } (\text{NOT } y)$. |
| Every Boolean function has a sum-of-products form | The circuits for $F$ and $G$ match their tables on every row. |
| Binary addition | `verify_adder` compares the 4-bit adder with integer addition on all 512 inputs. |

---

## 5. Test plan

| Function | Example | Expected answer |
| :--- | :--- | :--- |
| `read_circuit` | A file with two comment lines in a row and a blank line | Comments and blank lines ignored; correct inputs, outputs, and gate count |
| `evaluate` | `XOR` from `AND`, `OR`, `NOT` with gates in scrambled order (given test) | `f = 0, 1, 1, 0` |
| `evaluate` | Chain of 4 `NOT` gates listed with the output first | `x = 0` gives `f = 0` (even number of NOTs) |
| `evaluate` | Two gates that feed each other | Raises an error (cycle) |
| `truth_table` | `XOR` circuit | Rows `(0,0)`, `(0,1)`, `(1,0)`, `(1,1)` in this order; 4 rows |
| `gate_count` | `XOR` circuit above | `AND` 2, `OR` 1, `NOT` 1, `XOR` 0 |
| `half_adder` | All 4 inputs | `1 + 1` gives `s = 0`, `c = 1` |
| `full_adder` | All 8 inputs | `1 + 1 + 1` gives `s = 1`, `cout = 1` |
| `ripple_carry_adder` | `15 + 1 + 0` and `9 + 6 + 1` | `s = 0000`, `cout = 1` (16); `s = 0000`, `cout = 1` (16) |
| `ripple_carry_adder` | Gate count | 20 gates: 8 `XOR`, 8 `AND`, 4 `OR` |
| `verify_adder` | 4-bit adder (given test) | `True` |
| `read_truth_tables` | Team P10D data | `F` has 3 variables and 8 rows, `G` has 4 variables and 16 rows |
| `sum_of_products` | `x OR y` (given test), and the constant `0` function | Correct on every row |
| `sum_of_products` | `F` of the P10A sample (5 rows with value 1) | Correct on all 8 rows; 3 `NOT`, 10 `AND`, 4 `OR` |

---

## 6. Work split and plan

| Task | Owner | Target and status |
| :--- | :--- | :--- |
| Initial project setup and circuit reading/evaluation support | Sadık Yakut | Completed by week 12; extended by Seda with topological-evaluation fixes and comment handling |
| Adders, truth-table reading, and sum-of-products implementation | Sadık Yakut | Completed by week 12 |
| Theory checks ($2^n$ rows, 16 functions, De Morgan), tests, plots, and circuit data-folder handling | Seda Nur Yeşilvan | Completed in week 13 |
| NAND-only conversion and circuit-depth extension | Seda Nur Yeşilvan | Completed in week 13 |
| Team-data runs and verification | Seda Nur Yeşilvan and Sadık Yakut | In progress: the implementation runs successfully on `data/` |
| Report, README rewrite, AI use declaration | Seda Nur Yeşilvan and Sadık Yakut | Final submission work |