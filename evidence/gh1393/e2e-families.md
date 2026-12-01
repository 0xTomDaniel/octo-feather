# E2e families beside a full gate, lane gh1393 (#1394)

Rule: owner ruling #1369, `tests/parity/lever.py --help` (Background, E2e families). Method and table shape:
evidence/gh1343/e2e-families.md. Brief: #1394, lane brief on #1393. The test below: director's ruling on #1394.

## The test (fixed before any further family run; the same for every family)

- **Window.** The family's gate item time (`new` in its case.toml) in the 30 newest full green gates on main started
  before the family's first kept beside run, plus the two newest same-tree alone controls. "On main": the gate's
  head is reachable from main. "Same tree": the repo path and head of the newest kept run; no kept run's own gate
  counts. The range is their min to max. Each gate is named: its start, repo, head and item time.
- **Pass.** Every beside run is green: the lever exits 0 (parity holds) and every gate overlapping it exits 0.
  Overlap is seen. Nothing is shared and nothing is left behind (no leftover in any kept run, peak memory
  recorded). The window is whole. Every beside time of the item is inside the range.
- **Not runnable in the background.** Any beside time of the item outside the range. The family is never rerun
  until it fits: `beside.py run` refuses it (exit 2).
- **Not proved.** Any other condition failing, each named.
- **Reported, not only judged.** Item time, the item's own CPU and gate wall: median and max alone (the window)
  against beside.

`evidence/gh1393/beside.py verdict CASE...` computes the window and the verdict by exactly this rule, from the kept
runs (`runs/*/run.json`) and the gate's own record (`~/.local/state/octo-feather/check-runs.jsonl`). It makes no
hand judgment. Rerun with the same main: `--main e8f98031`, main's head when these runs were made. A later main
can reach more gate heads, so it can widen the window.

What the rule cannot read: "nothing shared" in the sense of a resource the two sides both claim. That comes from
reading the tests (Resources, below). The run shows the observable side: both sides green while they overlap.

## The proof-run script

`evidence/gh1393/beside.py`: one stdlib Python script, run from the repo root of the tree under test. It replaces
gh1343's uncommitted beside.sh, more-gates.sh, sampler and table.py. Modes and options: its `--help`. In short:

- `run CASE...`:
  - Refuses a case already recorded not runnable.
  - Holds the heavy slot for its whole life (`octo-feather-slot hold --kind heavy`). Each gate runs nested under it.
  - Runs the missing same-tree alone controls (`just check`, default 2).
  - Runs full `just check` back to back.
  - Runs each CASE as `tests/parity/lever.py --background CASE` in a `systemd-run --user --scope -p
    MemoryAccounting=yes` scope. The scope's memory.peak and cpu.stat are read as the lever exits.
  - Samples every 1 s for overlap. Each test process (an argv ending in the case's old test path) is told to the
    gate's side or the lever's side by its ancestors.
  - Snapshots before and after for leftovers: scratch dirs, slot records, user units, processes.
  - Writes `runs/<UTC stamp>/run.json` with the logs, then prints the verdict.
- `verdict CASE...`: the rule above, from the kept runs.
- The case must carry `e2e_family` while it runs. Unmarked, the lever exits 3. Uncommitted is enough, as the lever
  reads the tree.
- Edges: check-runs.jsonl, case.toml and run.json go through typed, checked parsers that refuse unknown keys. The
  checks are stdlib, because the kit has no schema library (AGENTS.md).

Rerun for the next families, no edit: `evidence/gh1393/beside.py run CASE...` with the cases marked in the tree.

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

- Box: 8 vCPU, 15 GiB, idle from other lanes (load 1 to 6 at each start).
- Head e8f98031 plus the uncommitted marker. The heavy slot was self-granted to gh1393 each time.
- Five beside runs, 13:25Z to 14:42Z (`runs/`). Run 1 (13:25Z) was the smoke: one gate, one lever.
- Two same-tree alone controls (`just check`, no lever) at 14:08Z and 14:18Z.
- Each run's own table.md judged it by an earlier, superseded window: the 12 newest full green gates on any
  branch. Their verdict lines are not the test. The verdict below is.
- Leftovers: none in any run.
  - Not counted: the lever's own log dir /tmp/parity-spend-ledger-*, kept by design (lever --help).
  - Already there before and untouched: parity-kit-* in the common dir and lever-old-* in /tmp.
- Lowest MemAvailable seen: 8540 MiB.

## Verdict: `beside.py verdict --main e8f98031 spend-ledger` (exit 1)

### spend-ledger (family (unmarked)): not proved beside a full gate: runs only with the heavy slot free: item beside 20261201T143211Z try 1 gate 1: 48.8 s outside the window 24.5 to 41.3 s

`beside.py verdict` prints this case's class under the fixed test's name, "not runnable in the background"; the
test, its window and its numbers are unchanged. What the class means for the weekly pass now (#1399): the case
is not proved beside a full gate, so its lever starts it only while no run holds the heavy slot.

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T13:25:23Z, plus 2 same-tree controls; range 24.5 to 41.3 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 29.4, max 41.3 | median 33.2, max 48.8 |
| item cpu s | median 21.3, max 34.6 | median 28.3, max 39.6 |
| gate wall s | median 559.7, max 700.9 | median 560.1, max 622.9 |

Beside tries:
- 20261201T132523Z try 1: lever exit 0, 2026-12-01T13:25:23Z to 2026-12-01T13:31:09Z, cpu 192.1 s, peak 288 MiB, overlap 16 ticks; gate 1 exit 0, item 27.9 s, cpu 22.6 s, wall 538 s
- 20261201T133505Z try 1: lever exit 0, 2026-12-01T13:35:05Z to 2026-12-01T13:41:48Z, cpu 209.6 s, peak 281 MiB, overlap 28 ticks; gate 1 exit 0, item 33.2 s, cpu 28.3 s, wall 560 s
- 20261201T134525Z try 1: lever exit 0, 2026-12-01T13:45:25Z to 2026-12-01T13:51:18Z, cpu 192.5 s, peak 272 MiB, overlap 21 ticks; gate 1 exit 0, item 29.2 s, cpu 26.8 s, wall 511 s
- 20261201T135829Z try 1: lever exit 0, 2026-12-01T13:58:30Z to 2026-12-01T14:04:31Z, cpu 203.2 s, peak 274 MiB, overlap 30 ticks; gate 1 exit 0, item 38.0 s, cpu 29.7 s, wall 561 s
- 20261201T143211Z try 1: lever exit 0, 2026-12-01T14:32:12Z to 2026-12-01T14:40:26Z, cpu 246.5 s, peak 276 MiB, overlap 28 ticks; gate 1 exit 0, item 48.8 s, cpu 39.6 s, wall 623 s

Window gates (start, repo, head, item s, item cpu s):
- main 2026-12-01T10:45:37Z octo-feather-gh1384 3211de48 29.0 22.4
- main 2026-12-01T10:02:59Z octo-feather-gh1384-1385 250554e8 33.9 21.4
- main 2026-12-01T09:47:56Z octo-feather-gh1384-1385 250554e8 27.1 19.2
- main 2026-12-01T04:15:17Z octo-feather-gh1345 ce16bca1 35.7 26.4
- main 2026-12-01T02:39:38Z octo-feather-gh1343 bf19ddd0 38.6 25.4
- main 2026-12-01T01:09:34Z octo-feather-gh842 4fc7f801 41.3 34.6
- main 2026-11-28T21:26:09Z octo-feather-gh1343 dd42edd9 24.5 22.2
- main 2026-11-28T19:46:25Z octo-feather-gh1343 adcc975e 32.6 20.8
- main 2026-11-28T18:21:19Z octo-feather-gh1370 f9fe4bca 28.2 24.1
- main 2026-11-28T17:59:35Z octo-feather-gh1343-1363 97adff38 29.3 23.1
- main 2026-11-28T17:50:00Z octo-feather-gh1343-1363 97adff38 35.7 22.7
- main 2026-11-28T16:36:17Z octo-feather-gh1343-1369 31c7109e 29.4 20.8
- main 2026-11-28T16:27:09Z octo-feather-gh1343-1369 31c7109e 28.2 20.1
- main 2026-11-28T16:18:00Z octo-feather-gh1343-1369 31c7109e 32.3 21.1
- main 2026-11-28T16:08:09Z octo-feather-gh1343-1369 31c7109e 34.5 23.7
- main 2026-11-28T15:58:47Z octo-feather-gh1343-1369 31c7109e 27.5 19.4
- main 2026-11-28T15:50:16Z octo-feather-gh1343-1369 31c7109e 28.4 18.2
- main 2026-11-28T15:40:51Z octo-feather-gh1343-1369 31c7109e 29.8 22.1
- main 2026-11-28T15:31:44Z octo-feather-gh1343-1369 31c7109e 26.5 17.8
- main 2026-11-28T15:21:31Z octo-feather-gh1343-1369 31c7109e 27.8 19.0
- main 2026-11-28T13:20:59Z octo-feather-gh1345 31c4dc0b 31.1 20.7
- main 2026-11-28T12:17:44Z octo-feather-gh1345 5b6e8c91 29.1 20.4
- main 2026-11-28T12:05:36Z octo-feather-gh1343 d9b53f6b 34.4 21.5
- main 2026-11-28T11:54:40Z octo-feather-gh1343 d9b53f6b 26.2 18.4
- main 2026-11-28T11:24:16Z octo-feather-gh1345 7a5fad8d 31.0 23.7
- main 2026-11-28T11:05:00Z octo-feather-gh1345 593fe3df 31.9 21.7
- main 2026-11-28T10:52:27Z octo-feather-gh1337 9c5f4e4d 27.2 20.4
- main 2026-11-28T10:42:50Z octo-feather-gh1349 9bc76384 26.2 19.6
- main 2026-11-28T10:09:55Z octo-feather-gh1345 e56cdc48 26.7 19.2
- main 2026-11-28T09:15:28Z octo-feather-gh1349 7cff49fa 31.8 19.4
- control 2026-12-01T14:18:51Z octo-feather-gh1393-1394 e8f98031 29.4 28.4
- control 2026-12-01T14:08:55Z octo-feather-gh1393-1394 e8f98031 35.4 30.2

## Effect seen

Beside the lever, the gate's spend-ledger item ran:
- time: median 33.2 s, max 48.8 s, against 29.4 s and 41.3 s alone (the window);
- its own CPU: median 28.3 s, max 39.6 s, against 21.3 s and 34.6 s alone.

Gate wall did not move: median 560 s beside, 560 s alone.

Runs 4 and 5 show the item's own CPU up: 29.7 s and 39.6 s, against 23 to 28 s in runs 1 to 3 and 28 to 30 s in
the controls. The item burned more CPU for the same work. The lever runs at the idle class, SCHED_IDLE, so it gets
a core only when no normal task wants it. But it still shares SMT siblings, caches and memory bandwidth with the
gate's work. That slows the gate's item even though the lever takes no CPU share from it. The spec promises "idle
class, a gate runs first", not "time unchanged".

Spread on main alone is wide too: 24.5 to 41.3 s across the 30 gates.

Of the 30 window gates, 9 are lane gh1343's own beside gates of 2026-11-28 (gh1343-1369, 15:21Z to 16:36Z), which
ran beside its levers. The rule counts every full green gate on main, so they stay in. Left out, the window is the
30 before them, 24.5 to 42.8 s, and the verdict is the same.

Correction: my first report said 30 prior gates gave 22.8 to 49.3 s. Those were gates on any branch, not on main.
On main the maximum is 41.3 s.

## Status

spend-ledger is **not proved beside a full gate: runs only with the heavy slot free**. Run 5's 48.8 s is outside
the window, 24.5 to 41.3 s.

- No `e2e_family` marker. `lever.py --background spend-ledger` no longer refuses it (exit 3 is gone, #1399): it
  starts the case only while no run holds the heavy slot, read under the slot's files lock, and waits while one
  does, printing the wait. The weekly pass holds the case back while the slot is held, runs the cases after it,
  then tries it again; one held back at the pass's cap stays owed and runs first in the next pass.
- `beside.py run spend-ledger` refuses it from now on.

### Overlap bound, per case

A case of a family not proved beside a full gate starts only with the heavy slot free, so a full gate overlaps
it only by taking the slot after the case started: for at most that case's one lever run.

| case | its lever run alone | its lever run beside a full gate (`--background`) | overlap bound |
| --- | --- | --- | --- |
| spend-ledger | 104 s (`lever.py spend-ledger`, e8f98031, above); 166 s (evidence/gh1343/survey.md, batch, no --background) | 346 to 494 s (the five beside tries above: 13:25:23 to 13:31:09, 14:32:12 to 14:40:26) | one lever run: at most 494 s seen |

The new start condition, run (#1399, branch gh1393-1399, 2026-12-01): `tests/parity/lever.py --background
spend-ledger` with a full gate's run holding the heavy slot printed `lever: heavy slot: waiting from
2026-12-01T15:44:33+0000: held by pid 3215057 of lane gh1393 since 2026-12-01T15:37:57Z, 999 items`, then `wait
ended 2026-12-01T15:46:54+0000 after 141 s: no run holds it`, then ran the case: parity holds, exit 0, 321 s wall
in all, so 180 s of lever run after the wait (beside a `just fast` of this branch).
