# E2e families beside a full gate, lane gh1393 (#1394)

Rule: owner ruling #1369, `tests/parity/lever.py --help` (Background, E2e families). Method and table shape:
evidence/gh1343/e2e-families.md. Brief: #1394, lane brief on #1393.

## The proof-run script

`evidence/gh1393/beside.py CASE...`: one stdlib Python script, run from the repo root of the tree under test. It
replaces gh1343's uncommitted beside.sh, more-gates.sh, sampler and table.py. What it does, its options and its
verdict rule: its `--help`. In short:

- It holds the heavy slot for its whole life (`octo-feather-slot hold --kind heavy`). Each gate runs nested under it.
- It runs full `just check` back to back.
- It runs each CASE as `tests/parity/lever.py --background CASE` in a `systemd-run --user --scope -p
  MemoryAccounting=yes` scope. The scope's memory.peak and cpu.stat are read as the lever exits.
- A sampler ticks every 1 s. It tells the test's process (an argv ending in the case's old test path) to the gate's
  side or the lever's side by its ancestors.
- Leftovers: a snapshot before and after (scratch dirs, slot records, user units, processes).
- Item times come from `~/.local/state/octo-feather/check-runs.jsonl`. "Alone" is the 12 newest full green gates
  before the run, minus gates an earlier run here ran beside a lever.
- Output: `runs/<UTC stamp>/` (run.json, table.md, sampler.log, gate-N.log, CASE-tryK.lever.log). The rows are
  printed too.
- The case must carry `e2e_family` while it runs: unmarked, the lever exits 3. Uncommitted is enough, as the lever
  reads the tree.
- Smoke: `--max-gates 1 --tries 1`.

Rerun for the next families, no edit: `evidence/gh1393/beside.py CASE...` with the cases marked in the tree.

## Clean tree first

`tests/parity/lever.py spend-ledger` alone at e8f98031 (2026-12-01 13:20Z): parity holds, 1:44 wall, 101 s user CPU.
The case is alive.

## Resources spend-ledger claims (tests/spend-ledger.sh, tests/lib/spend-ledger.sh)

- Network: the testkit provider (tests/gate/kit/testkit/provider.py) on an ephemeral 127.0.0.1 port, its number read
  from its own output. No fixed port. Under the lever each run is in bwrap's own network namespace, so it has its
  own loopback. No model is called: Pi gets only the fake provider, with PI_OFFLINE=1.
- State: `mktemp -d` per run ($t): HOME, PI_CODING_AGENT_DIR, XDG_STATE_HOME, XDG_CACHE_HOME, TMPDIR, the ledger and
  the repo. A trap removes it.
- Herdr: no session. HERDR_WORKSPACE_ID is only a value the extension reads; the lane record is in $t's state dir.
- systemd: no unit.
- Time limits: `calls N` waits up to 10 s for the detached ledger writer (tests/spend-out). There is no gate item
  timeout.
- Shared, read only: the pi install, mise's data dir, the kit's scripts and extensions.
- Pi count: each run starts one Pi at a time, which the box's Pi limit counts (docs/adr/0005).

Seen beside: no collision. Every lever run and every gate was green.

## Runs

Box: 8 vCPU, 15 GiB, idle from other lanes (load 1 to 6 at each start). Head e8f98031 plus the uncommitted marker.
The heavy slot was self-granted to gh1393 each time.

- Run 1 (13:25Z) is the smoke: `--max-gates 1 --tries 1`, an earlier version of the script.
- Runs 2 and 3: the same, before the gate wall and CPU note and the beside-gate exclusion from "alone" were added.
- Runs 4 and 5: the committed script.
- Between runs 4 and 5: two control gates, `just check` alone in this worktree with the same tree, 14:08Z and
  14:18Z. Both exit 0. Item 35.4 s (cpu 30.2 s) and 29.4 s (cpu 28.4 s). Gate wall 589 s and 581 s.

Item time in seconds. The alone noise is the 12 newest full green kit gates before each run (min to max).

| family | case run | lever result | gates beside (n, exit, item s, item cpu s) | item alone: median; noise | overlap seen | peak memory | leftovers | verdict (script) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| spend-ledger | spend-ledger, run 1 | parity holds, 346 s, cpu 192 s | 1 (0, 27.9, 22.6) | 27.4; 22.8 to 33.9 | 13:27:00Z to 13:27:27Z, 16 ticks | 288 MiB | none | pass |
| spend-ledger | spend-ledger, run 2 | parity holds, 402 s, cpu 210 s | 1 (0, 33.2, 28.3) | 27.8; 22.8 to 33.9 (*) | 13:37:07Z to 13:37:34Z, 28 ticks | 281 MiB | none | pass |
| spend-ledger | spend-ledger, run 3 | parity holds, 353 s, cpu 193 s | 1 (0, 29.2, 26.8) | 27.4; 22.8 to 33.9 | 13:47:16Z to 13:47:36Z, 21 ticks | 272 MiB | none | pass |
| spend-ledger | spend-ledger, run 4 | parity holds, 361 s, cpu 203 s | 1 (0, 38.0, 29.7) | 27.4; 22.8 to 33.9 | 14:00:20Z to 14:00:49Z, 30 ticks | 274 MiB | none | not proved: item 38.0 s over 33.9 |
| spend-ledger | spend-ledger, run 5 | parity holds, 494 s, cpu 247 s | 1 (0, 48.8, 39.6) | 28.4; 22.8 to 35.4 | 14:34:43Z to 14:35:10Z, 28 ticks | 276 MiB | none | not proved: item 48.8 s over 35.4 |

(*) Run 2's alone set holds run 1's beside gate (13:25Z, 27.9 s). The committed script now leaves such gates out.

Other facts, from each run's run.json and table.md:

- Gate wall beside: 538, 560, 511, 561, 623 s. Alone (12 gates): median 515 to 532 s, 473 to 654 s. Gate CPU (items
  summed) beside: 3104, 3267, 2979, 3275, 3621 s. Alone: median 2865 to 2910 s, 2580 to 3531 s.
- Lowest MemAvailable seen in any run: 8540 MiB.
- Leftovers in every run: none.
  - Not counted: the lever's own log dir /tmp/parity-spend-ledger-*, kept by design (--help).
  - Already there before the runs and untouched: parity-kit-* in the common dir and lever-old-* in /tmp.

## Verdict: spend-ledger not marked; the item-time condition does not hold reliably

The rule's other conditions hold in all five runs:
- Lever green and gate green.
- The same test overlapped every time (16 to 30 ticks).
- No shared resource found.
- Peak memory 272 to 288 MiB, below install-check's 821 MiB, so the lever's 3 GiB floor stands.
- No leftovers.

The item-time condition fails in 2 of 5 runs:
- The gate's spend-ledger item ran 38.0 s and 48.8 s beside the lever. The 12-gate alone maximum was 33.9 s and
  35.4 s.
- The item's own CPU time rose with it: 29.7 s and 39.6 s, against at most 30.2 s alone. The gate item did more CPU
  work for the same test. The lever runs at SCHED_IDLE, but it still shares cores (SMT siblings), caches and memory
  bandwidth. SCHED_IDLE does not protect against that kind of slowdown, only against losing a share of CPU time.
- Run 5's load during the item was 17 to 20, against 13 to 16 in the others. Some of that may be other lanes'
  work. The sampler cannot split it.
- The 12-gate noise is narrow. The same-tree control gate alone ran the item in 35.4 s, above the 33.9 s maximum
  of the 12 gates before it. Over the 30 newest full green gates before run 1 the item ran 22.8 to 49.3 s, which
  would hold all five runs.

The rule (owner ruling #1369) asks for the item time unchanged within the alone noise, and the brief names that
noise as the min to max of the full green gates before the run. Read strictly, 3 runs prove the family and 2 do not.
So no marker is committed. The call goes to the supervisor:
1. Mark on runs 1 to 3. The change is one line in tests/parity/spend-ledger/case.toml, `e2e_family =
   "spend-ledger"`.
2. Widen the noise window (for example 30 gates) and mark.
3. Record spend-ledger as not runnable in the background: a SCHED_IDLE neighbour still slows the gate's item by up
   to 1.7 times its alone median.
