# Memory need of an integrate without its gate, measured on the factory box (#1710)

Ticket #1710 (lane #1706): `octo-feather-integrate` runs its gate as a run of its own
(`octo-feather-scratch run --own`), so its own run, kind integrate-wrap, holds only what the
integrate itself does: merges, the hand-in checks, `octo-feather-qc --covers`, the checkpoint and
record. Supervisor's ruling on #1710 (2026-12-11, option A): a new kind, so the integrate runs
recorded before it, whose scopes held their gate, never price it; seeded from the measured line.
This file seeds gate-budget.toml `[memory_need]` integrate-wrap by the rule #1611 seeded the others
(evidence/2026-12-08-gh1611-role-memory.md): the largest peak measured on this box plus the 25%
margin, never a guess.

Box: the factory's 8-vCPU, 16 GB VM, cgroup v2. Read 2026-12-11 by the gh1706-1710 implementer,
read only, from `$(octo-feather-state)/scratch-peaks.jsonl`.

## Method

Every line of kind integrate with a memory peak (its run scope's cgroup v2 memory.peak, since
#1597), by exit. An integrate's scope held its gate, so only a run that ended before its gate
started measures the integrate alone: exit 1 (a conflict), 64 (usage), 3 (a hand-in refusal,
after the merges and `octo-feather-qc --covers`). Exit 0 and 2 ran the gate; exit 75 ran the
kit gate's static checks before the heavy slot refused it; 143 was stopped inside its gate.

## Result

82 lines: exit 0 39, 75 23, 2 10, 1 4, 64 4, 3 1, 143 1.

| exit | lines | largest memory peak | its line |
| --- | --- | --- | --- |
| 0, 2 (gate ran) | 49 | 5109850112 B (4873 MiB) | |
| 75 (static checks ran) | 23 | 5113393152 B (4877 MiB), two test-world ones 43 MiB | 15733 |
| 3 (merged, qc --covers ran, refused) | 1 | 303267840 B (289.2 MiB) | 15614, 2026-12-11T11:55:51Z, ~/src/octo-feather-gh1682 |
| 1, 64 (stopped before merging or at a conflict) | 8 | 20738048 B (19.8 MiB) | 2999 |

Seed: line 15614, the largest integrate measured without its gate, 303267840 B + 25% =
379084800 B (361.5 MiB). Once integrate-wrap runs record their own peaks, the recorded peak wins
(octo-feather-scratch --help, Memory need); a heavy run under this kind raises its need as any
kind's.
