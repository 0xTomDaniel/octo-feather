# Memory need of the kit's selected gate runs, measured on the factory box (#1624)

Ticket #1624 (lane #1596): a selected gate run is admitted at its own measured need, not the full
gate's. Supervisor's call on #1624 (2026-12-08): the fast tier its own kind, gate-fast, beside
the full gate; gate-select a run of items that runs no static recipe; a selection that runs a
recipe takes the kind whose records match it (gate-fast). Which run is which kind: the justfile's
check-tests. This file seeds gate-budget.toml `[memory_need]` gate-fast and gate-select by the
rule #1611 seeded the others (evidence/2026-12-08-gh1611-role-memory.md): the largest peak
measured on this box plus the 25% margin, never a guess.

Box: the factory's 8-vCPU, 16 GB (15980 MiB) VM, cgroup v2. Read 2026-12-08 11:10 UTC by the
gh1596-1624 implementer, read only.

## Method

Every kit gate run in the state dir's scratch-peaks.jsonl with a memory peak (kind gate: before
#1624 every run of the gate recorded as gate; memory_peak: its run scope's cgroup v2
memory.peak, page cache included, since #1597, 2026-12-07) is joined to its trend line in
check-runs.jsonl and sorted by what it ran: `evidence/gh1624-gate-select-memory/classify.py`
(its docstring is the exact rule), its output `classify.out` beside it, run as
`python3 classify.py ~/.local/state/octo-feather`. 59 runs, 2026-12-07 18:30 to 2026-12-08
11:09 UTC, lanes gh1596-1597 to gh1596-1624.

## Result

| kind | runs | largest memory peak | its line | median | need (largest + 25%) |
| --- | --- | --- | --- | --- | --- |
| gate (tier full) | 1 | 4658491392 B (4443 MiB) | 1609 | | measured: no seed |
| gate-fast (holds a static recipe item) | 20 | 4698222592 B (4481 MiB) | 3674, a just fast run of 628 items | 4320 MiB | 5872778240 B (5.47 GiB) |
| gate-select (no static recipe item) | 32 | 1182625792 B (1128 MiB) | 1232, 19 items of 5 files | 393 MiB | 1478282240 B (1.38 GiB) |
| no trend line (refused, stopped before pytest) | 6 | 4646113280 B | 1466 | | unsorted, unused |

What sets a fast run's peak: its static recipes. A just fast stopped after its 21 recipes (a red
one) peaked as high as a whole fast run (lines 1884, 3979, 5759, 3125: 4339 to 4405 MiB in 110 to
1830 s), and as high as the full gate (line 1609). The one gate-fast run of a single recipe item
(line 1751, 213 MiB) is classed by the same rule (it holds a recipe item), as the justfile classes
it. Item selections with no recipe: one file 214 to 453 MiB, two to seven files 236 to 1128 MiB.

So gate-select's need (1.38 GiB) sits well under the full gate's (5.43 GiB measured: line 1609
plus 25%; 5.86 GiB seeded for a run), and gate-fast's (5.47 GiB) beside the full gate's: the
ticket's demo holds for gate-select, and the fast tier keeps its own honest records apart.
