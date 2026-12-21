# AI use declaration

One form per team, submitted with the final report.

| Question | Our answer |
| --- | --- |
| Did we use AI tools? | Yes |
| Which tools? | GitHub Copilot, Claude (Claude Code) |
| For which tasks? | GitHub Copilot was used to help write and explain implementation code, debug problems, and assist with test development. Claude was used to implement bug fixes and new functions from our descriptions, write tests and plots, explain the Git and pull request workflow, and draft the report. |
| Example prompts (two or three) | 1. “Help me implement topological evaluation for logic gates and explain the implementation details and concepts.”<br>2. “Explain why the sum-of-products test fails.”<br>3. “Compare this implementation with the P10 assignment and identify missing items.”<br>4. Claude: “There is a bug in evaluate: depths are computed in one pass in file order. Fix it with Kahn's algorithm.” |
| Which parts of the submitted code or report were produced mainly by AI? | Mainly produced with Claude: the topological ordering in `evaluate`, the file-reading fixes, the final `sum_of_products`, the theory checks, the depth and NAND-only extensions, most of the tests, the plots and the first draft of the report. GitHub Copilot suggested tests and implementation ideas. The team chose the tasks, directed and corrected the AI's work, and reviewed and verified the results. |
| How did we check that this output is correct? | We ran the pytest suite, ran the program on the supplied team data, reviewed the implementation and test code as a team, checked De Morgan's laws and Boolean function counts, and exhaustively verified the 4-bit ripple-carry adder for all 512 input combinations. |

We confirm that every member of our team can explain every part of the submitted code and report.

Signatures:

- Seda Nur Yeşilvan
- Sadık Yakut
