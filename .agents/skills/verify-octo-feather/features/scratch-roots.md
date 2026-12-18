# scratch-roots

Criteria:

- [quality#acceptance-verify-map-current](../../../../docs/specs/quality.spec.html#acceptance-verify-map-current) (the rule: owner ruling 2026-12-06 on #694, a factory run removes the scratch it made and the next run removes what a killed run left, telling its own by marker; issue #1511; and a run below its measured disk need refuses, naming the df line and what holds the space; issue #1513; each agent's TMPDIR its own root, issue #1514; their runs (qa, qc, verify, parity, integrate, post-merge) and kept evidence, issue #1515; a run's and an agent role's memory need, measured, else seeded from measurement, never guessed: owner ruling 2026-12-07 on #1541, issue #1611; an agent spawn or heavy run whose need exceeds the available memory waits, then refuses, naming need, available and holders: issue #1621; its order and the director's notices (`octo-feather-scratch --help`, Memory admission): owner ruling 2026-12-16 on #1794, issue #1796; its backfill past a waiter that cannot fit yet: owner ruling 2026-12-18 on #1810, issue #1814; a selected gate run admitted at its own measured need, issue #1624; a role's memory need not set by one outlier agent peak (its basis: `octo-feather-scratch --help`, Memory need), issue #1683)

Drive criterion: `quality#acceptance-verify-map-current`

## Sub-features

- `list` `octo-feather-scratch list` with one live run and one run SIGKILLed with its process group: both roots listed with kind, owner, age, size, the live one `live`, the killed one `stale`; a dir without the marker not listed.
- `sweep` `octo-feather-scratch sweep`: the stale root removed, one line naming it and its size; the live root and the unmarked dir left.
- `after` `octo-feather-scratch list` once the live run ended (SIGTERM): no root left.
- `need` `octo-feather-scratch need gate`: the df line, the free space, and the need: the live run's recorded peak plus 25%, naming that run; beside it the gate's memory need and its source (`octo-feather-scratch --help`, Memory need), then the memory check a start makes (Memory admission); exit 0, or 75 when the box's memory would not admit a gate now.
- `need-select` `octo-feather-scratch need gate-select`: a selected gate run's memory need (the kind: the justfile's check-tests) and its source, the seeded gate-select default with no such run recorded (gate-budget.toml [memory_need], its comment), well under a full gate's; exit 0, or 75 as `need`.
- `need-role`, `need-role-peak`, `need-role-over`, `need-role-median` `octo-feather-scratch need --role implementer`: an implementer's memory need and its source (`octo-feather-scratch --help`, Memory need), before and after an implementer's agent line is recorded (below its class's floor, then above it), then with a third, larger line that is not the median, each with the memory check its spawn makes; exit 0 when a spawn would start now, else 75.
- `admit-refused` a probe run whose recorded memory peak no box holds, from a kit copy whose gate-budget.toml waits 2 s, in a plain systemd user scope (inside no run): it waits, then is refused, exit 75, naming need, available and holders; logged in the drive's state dir: the wait's start, its two notices (MemAvailable under its need, its refusal), not told (no director pane there), then the wait's end.
- `need-short` `octo-feather-scratch need gate` with a gate peak no filesystem holds recorded: exit 75, the need naming that run, `short:` and the holders.
- `qa-list`, `qa-sweep` a killed `octo-feather-qa` run: its root listed `stale`, kind qa; `sweep` removes it, naming its size.
- `checkout`, `checkout-kept`, `checkout-swept` `octo-feather-scratch checkout verify DIR`: a root for DIR, left by `sweep` while DIR exists, removed by it, named, once DIR is gone.
- `agent` `herdr-spawn` of an implementer: its tab's TMPDIR a new root in the factory dir.
- `agent-list` `octo-feather-scratch list` while a Pi stand-in runs with that TMPDIR: the root listed kind `agent`, owner naming its pane, `live`.
- `agent-close` `herdr-close` of its tab: the root removed, one stderr line naming it, its size and its pane.
- `agent-after` `octo-feather-scratch list`: no root left.

## How to get to it (user POV)

- Every agent `herdr-spawn` starts has a root of kind `agent`: herdr-comms SKILL.md, Spawn an agent.
- Every `just check` and `just fast` (`just check-tests`) runs under `octo-feather-scratch run KIND`, its kind by what it runs (the justfile's check-tests): its scratch in one root, removed at its end, and a killed run's root swept, named, as it starts (the justfile's check-tests recipe).
- `octo-feather-qa`, `octo-feather-qc` (and the qc sandbox by hand), the verify skill's `drive` and `run`, `tests/parity/lever.py`, `octo-feather-integrate` and `octo-feather-lane post-merge` each run again under `octo-feather-scratch run <kind>` as they start (#1515); the verify skill's run state and evidence live in its checkout's root (`octo-feather-scratch checkout verify <checkout>`); the lever keeps its log dir (`octo-feather-scratch keep`; its bound: `octo-feather-scratch --help`, keep).
- Every `just qc` runs under `octo-feather-scratch run qc`. Each run refuses at once (exit 75) below its kind's measured need, else records its peak.
- Anyone on the box runs `octo-feather-scratch` (list) to see the factory's roots, `octo-feather-scratch sweep` to remove the stale ones, and `octo-feather-scratch need gate` (or `qc`) to see the free space against a run's need and its memory need, `octo-feather-scratch need --role ROLE` an agent role's memory need. Its rules, files, liveness and Space: `octo-feather-scratch --help`.

## Driving it with verify-octo-feather

Preconditions:

- `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive scratch-roots`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/scratch-roots/`.

The drive's factory dir and state dir are scratch (`OCTO_FEATHER_SCRATCH` under `$VERIFY_OCTO_FEATHER_RUN_DIR/scratch/scratch-roots/factory`, `XDG_STATE_HOME` its `state` beside it), holding an unmarked `gate.unmarked`; two runs, `octo-feather-scratch run gate -- sh -c '...; exec sleep 300'`, each in a process group of its own, one then SIGKILLed with its group; both roots' markers then dated an hour back (the age `list` shows and the sweep's minimum reads: `octo-feather-scratch --help`).

- **List** (`list`). Observe exit 0, a header, the killed run's root `stale` and the live one's `live`, both kind `gate`, and no `gate.unmarked` line.
- **Sweep** (`sweep`). Observe exit 0, one stderr line `octo-feather-scratch: removed <killed root> (<size>, gate; stale: ...)`, and the factory dir left holding `gate.unmarked` and the live root.
- **After** (`after`). The live run stopped by SIGTERM to its group; observe `no factory scratch roots in <factory>`.
- **Need** (`need`). Observe exit 0, df's header and line, `free: ...`, `need: ... (peak ... + 25% margin; the largest of 1 gate run in the last 7 days: started <time> in <drive dir>, exit 143; ...)`, then `memory: ... for a gate run (...)` naming its recorded line or the seeded run default (whether the drive's run got a scope of its own: `octo-feather-scratch --help`, Run scope), and `enough: ...`.
- **Need of a selected gate run** (`need-select`). Observe `need: 2.0 GB for a gate-select run (the default 2.0 GB: no gate-select run measured yet ...)`, then `memory: 1.4 GB for a gate-select run (the seeded default for a gate-select run, gate-budget.toml [memory_need] gate-select; no gate-select run with a memory peak in <peaks>)`, the reckoning, and `admitted: ...` (`admitted by backfill: ...` past a waiter, #1814) or `short: ...`.
- **Need by role** (`need-role`, `need-role-peak`, `need-role-over`, `need-role-median`). Observe `memory: ... for role implementer (the seeded default of its class worker, gate-budget.toml [memory_need] worker; ...)` then `available: ... = MemAvailable (/proc/meminfo) ... - ... reserved by N kit scopes starting or running ...` and `admitted: ...` (`admitted by backfill: ...` past a waiter) or `short: ...`; after `octo-feather-scratch agent-peak` records an implementer of 300 MiB, the class default still, `..., its floor; over the recorded 375.0 MB (memory peak 300.0 MB + 25% margin; ... pane w1:p2, session s-2, ...; line <n> of <peaks>))`; after one of 1 GiB, `memory: 1.2 GB for role implementer (memory peak 1.0 GB + 25% margin; the median of 2 implementer agents ... pane w1:p3 ...)`; after one of 2 GiB (`need-role-median`), the same 1.2 GB from w1:p3, `the median of 3 implementer agents`, never the 2 GiB line's 2.5 GB.
- **Admission refused** (`admit-refused`). A probe line with a memory peak of 2^50 bytes appended to the drive's peaks file; a copy of `octo-feather-scratch` and `herdr_scope.py` with the kit's gate-budget.toml but `memory_wait_seconds = 2`; `systemd-run --user --scope ... <copy> run probe -- touch ran`. Observe exit 75 after about 2 s, `waits for memory in arrival order (gate-budget.toml memory_wait_seconds 2 s: ...)`, `refused after 2 s`, the `memory: 1310720.0 GB for a probe run ... line <n> of ...` line, the reckoning, `short: ...`, the holders, no `ran` file, and four lines in the drive's `octo-feather/scratch-memory.log`: the wait's start ending `(not told: its cause, MemAvailable under the need, told next)`, the notice `lane <lane>, MemAvailable under the need: ...` and the notice `lane <lane>, refused: ...`, each ending `(not told: no director pane: ...)`, then its end, `... ended its wait: refused after <n>s`.
- **Need short** (`need-short`). A gate line with a peak of 2^60 bytes appended to the state dir's `octo-feather/scratch-peaks.jsonl`; observe exit 75, the need naming that run (`/elsewhere`), `short: ...` and the holders (`factory roots: none in <factory>`, `largest beside it in <drive dir>:`).
- **A killed qa run** (`qa-list`, `qa-sweep`). `octo-feather-qa --evals <scratch evals>` whose suite file is a FIFO (check-evals waits reading it), SIGKILLed with its group, its marker dated an hour back as the gate roots'; observe its root (the marker of kind qa) listed `stale` with kind qa, then one stderr line `octo-feather-scratch: removed <root> (<size>, qa; stale: ...)` and the factory dir left holding `gate.unmarked`.
- **A checkout's root** (`checkout`, `checkout-kept`, `checkout-swept`). `octo-feather-scratch checkout verify <scratch dir>` prints a root in the factory dir (8 random characters, any kind: `octo-feather-scratch --help`, Files); `sweep` prints nothing and leaves it; the dir removed, `sweep` prints `octo-feather-scratch: removed <root> (<size>, verify; its checkout <dir> is gone, ...)` and the factory dir is left holding `gate.unmarked`.
- **Agent** (`agent`, `agent-list`, `agent-close`, `agent-after`). A testkit Herdr world (`tests/gate/kit/testkit/herdr.py`, FAKE_HERDR; systemd stood in) with its own factory dir; the drive spawns `implementer-gh8` as supervisor w1:p1, starts a Pi stand-in with the tab's TMPDIR and session, lists, closes the tab, lists. Observe the root under the factory dir, listed `agent ... (pane <pane>) ... live`, gone after the close, and `no factory scratch roots in <factory>`.

## Gotchas

- Never drive it without `OCTO_FEATHER_SCRATCH` and a scratch `XDG_STATE_HOME`: the box's peaks set every real run's need, and the default factory dir is the box's, where real gate runs keep their roots.
- The helper runs itself under `octo-feather-scratch run verify`, whose memory admission (#1621) reads a state dir of the drive's own that the helper makes first, nothing asked of the driver (what it holds and why: the helper's `own_root`).
