# E2e families beside a full gate, lane gh1393 (#1394)

Rule: owner ruling #1369, `tests/parity/lever.py --help` (Background, E2e families). Method and table shape:
evidence/gh1343/e2e-families.md. Brief: #1394, lane brief on #1393. The test below: director's ruling on #1394.

## The test (fixed before any further family run; the same for every family)

- **Window.** The family's gate item time (`new` in its case.toml) in the 30 newest full green gates on main started
  before the family's first kept beside run, plus the two newest same-tree alone controls. "On main": the gate's
  head is reachable from main. "Same tree": the repo path and head of the newest kept run; no kept run's own gate
  counts. The range is their min to max. Each gate is named: its start, repo, head and item time. The item is an
  exact pytest id, or a file or a parametrized function (`::test_no_pi`), its items summed.
- **Beside measurement** (director's terms on #1396). A try is a beside measurement only when overlap was seen
  in it, whatever its time. A try with none is excluded: it stays listed with its time and `no overlap: excluded`,
  and gives no beside time. Its lever and gate exits, leftovers and peak memory still count.
- **Pass.** Every beside run is green: the lever exits 0 (parity holds) and every gate overlapping it exits 0.
  Nothing is shared and nothing is left behind (no leftover in any kept run, peak memory recorded). The window is
  whole. No beside time of the item is above the range's max. One below its min passes, reported as `faster
  beside`: it is no failure on its own account.
- **No verdict yet.** No try with overlap seen: no beside measurement at all.
- **A real red try** (director's word on #1396; #1402). A lever try not exiting 0, or a gate beside it not green,
  in a run not void: the case is not proved and runs only with the heavy slot free, unless three clean
  overlapping tries (overlap seen, the lever and every gate beside green) pass under the rest of this test.
- **Minimum of three overlapping tries** (stated addition, 2026-12-03; owner ruling 2026-12-02 on #1404, director's
  lane brief on #1404, item 2). Applied to every family alike: a family is proved only on at least three
  overlapping tries (overlap seen, the lever and every gate beside green). On fewer, passing every other condition,
  it is not proved, its count named against the three wanted. Window and pass rule otherwise unchanged; a red
  try's rule above unchanged.
- **Not proved beside a full gate: runs only with the heavy slot free** (#1399's route; named "not runnable in
  the background" until #1395). Any beside time of the item above the range's max. The family is never rerun
  until it fits: `beside.py run` refuses it (exit 2).
- **Not proved.** Any other condition failing, each named.
- **Void.** A kept run whose dir holds `void.txt` is judged by nothing and listed as `void: <cause>` with its
  times. Only for a red gate shown caused outside the lever and the case, and only on the director's word with
  the failing item's output (#1396). A run is never deleted or moved. A `not void: try N` line keeps try N's
  lever judged (a real red stays red), its gates void.
- **Raw logs** (director's word on #1396). Never committed: each run's stay in
  `${XDG_STATE_HOME:-~/.local/state}/octo-feather/beside-runs/<stamp>/`; the committed `runs/<stamp>/run.json`
  holds the numbers and, under `logs`, that dir and each file's sha256.
- **Proof tree** (director's terms on #1396). Proof runs only in a detached worktree at the head under test that
  nobody edits while they run: `beside.py run` creates or takes it, refuses to start when it is dirty, and fails
  a try when it is dirty at the try's end, printing the diff.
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
  - Refuses a case already recorded outside the window.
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
- The case must carry `e2e_family` while it runs. Uncommitted is enough, as the lever reads the tree. Unmarked,
  the lever starts the case only while no run holds the heavy slot (#1399; lever.py --help, E2e families). This
  run holds that slot throughout, so an unmarked case never starts.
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

`beside.py verdict` printed this case's class as "not runnable in the background" until #1395, and now prints the
route; the test, its window and its numbers are unchanged. What the class means for the weekly pass now (#1399): the case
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

## Families of #1395: skills-loaded, qa-history, qc-gh-snapshot

Brief: #1395. The same fixed test and the same script as spend-ledger, above. Each verdict below comes from
`beside.py verdict --main e8f98031 CASE`, pasted as it prints. None is written by hand. Each family is one case.

### Clean tree first

`tests/parity/lever.py CASE` alone at 891ba686, clean tree (2026-12-01 15:33Z to 15:36Z). Parity holds for all
three, exit 0:

| case | wall | user CPU |
| --- | --- | --- |
| qa-history | 43 s | 37 s |
| qc-gh-snapshot | 55 s | 100 s |
| skills-loaded | 88 s | 88 s |

### Resources claimed (from reading the tests)

- skills-loaded (tests/skills-loaded.sh): the testkit provider on an ephemeral 127.0.0.1 port, read from its own
  output. `mktemp -d` for HOME, the Pi agent dir, the caches and TMPDIR. The testkit's Herdr stand-in, with its
  world in that dir. PI_OFFLINE=1, and the test fails if the provider sees a request. No systemd unit, no fixed
  port.
- qa-history (tests/qa-history.sh execs tests/gate/kit/qa_sections.py history): a Scratch dir. A stub `pi` and a
  fake `herdr` first on PATH: no model and no live Herdr (testkit/qa_box.py). Reads the kit's git history read
  only. `unshare -rm` namespaces. Its own time limit of 240 s per command.
- qc-gh-snapshot (tests/gate/kit/test_qc_gh.py, each item runs tests/gate/kit/qc_gh.py SCENARIO): a Scratch dir.
  The offline gh, on a snapshot that octo-feather-qc-ghsnap writes there. qc under `unshare -cn timeout 180`, so
  no network route. No model.
- None starts a systemd unit or a Herdr session, or claims a fixed port. No model was called in any run.

### Runs

- Box: 8 vCPU, 15 GiB. Lowest MemAvailable seen: 7751 MiB.
- Head 891ba686 plus the uncommitted marker of the case running, in every run.
- The heavy slot was self-granted to gh1393 each time.
- One case per run. With several cases in one run, a try's overlap would count any case's probe.
- Two same-tree alone controls (`just check`, no lever) ran at the start of run 20261201T155225Z.
- Leftovers: none of a run's own lever in any run.

#### Leftover attribution (a fix in beside.py, not a rule change)

The fixed test (window, pass rule) is untouched. Only the reading of "left behind" changed, by the director's
answer on #1395.

- Before the fix: everything new in the box-wide snapshot counted as a leftover.
- So the smoke run (20261201T153757Z) counted #1399's live background lever as its own leftover:
  - parity-kit-a4yicelu and /tmp/parity-mise-state-atlfhmk5, both born 15:44:06Z;
  - slots/lever-3323753.run.json (cwd octo-feather-gh1393-1399, case spend-ledger).
- My lever had ended at 15:42:58Z. That lever only waited for my heavy slot until 15:46:54Z, as #1399's run, above,
  records.
- After the fix: a leftover is what outlives the run and belongs to its own lever. That means:
  - a scratch path used by its process tree (cwd, argv or environment, every sampler tick), or named in its lever
    log or kept log dir;
  - a slot record or process of a pid in that tree;
  - its own scope unit.
- Anything else new is load: another lane's or worker's live run, recorded as `load` in run.json.
- `verdict` recomputes each kept run's leftovers this way from what the run recorded. The smoke run was
  recomputed, not rerun: it has none of its own, and spend-ledger's verdict is unchanged.

#### Probes (what the sampler counts as the test running)

- qc-gh-snapshot: `--probe /tests/gate/kit/qc_gh.py`. The default probe, /tests/gate/kit/test_qc_gh.py, never
  shows on the gate's side, because its items are pytest-native and run inside pytest's workers. Each item runs
  qc_gh.py as a command (tests/gate/kit/conftest.py, case), and no other gate item runs that file, so this probe
  is exact.
- qa-history, measurement fix, not a rerun to fit:
  - The first four runs (20261201T162014Z to 20261201T164720Z, 12 tries) used the default probe,
    /tests/qa-history.sh. They saw no overlap.
  - The cause: tests/qa-history.sh now execs `python3 tests/gate/kit/qa_sections.py history`, so no gate process
    keeps its path in argv.
  - Those runs proved no coexistence either way, and they stay recorded.
  - beside.py gained a probe form `PATH ARG`: an argument ending in PATH followed by ARG. qa_sections.py is shared
    by tests/qa.sh and every qa-*.sh, and the section name tells them apart.
  - Five new runs (20261201T172343Z to 20261201T180249Z) used `--probe /tests/qa-history.sh --probe
    "/tests/gate/kit/qa_sections.py history"`. Three of them saw overlap: 10, 9 and 8 ticks.

### Effect seen

| case | item s alone: median, max | item s beside: median, max | item CPU s alone | item CPU s beside | gate wall s alone | gate wall s beside |
| --- | --- | --- | --- | --- | --- | --- |
| skills-loaded | 23.5, 34.0 | 19.1, 19.6 | 17.7, 30.1 | 19.0, 20.9 | 559.7, 700.9 | 522.7, 525.6 |
| qa-history | 10.9, 16.2 | 11.8, 12.7 | 6.8, 13.0 | 8.8, 9.4 | 559.7, 700.9 | 560.4, 613.5 |
| qc-gh-snapshot | 44.7, 64.2 | 37.5, 40.5 | 26.7, 40.4 | 30.0, 32.4 | 559.7, 700.9 | 508.5, 526.6 |

Beside columns: overlapping tries only (#1396's beside.py).

Peak memory per lever run: skills-loaded 252 to 267 MiB, qa-history 279 to 291 MiB, qc-gh-snapshot 371 to 372
MiB.

**skills-loaded and qc-gh-snapshot ran faster beside:**
- skills-loaded's gate item took 18.6 s beside, against a window of 18.8 to 34.0 s;
- qc-gh-snapshot's took 35.3 s, against 36.9 to 64.2 s.

The first verdict (#1395) counted below the range as outside it. Under #1396's beside.py, below the window is a
pass, "faster beside", so both now pass (Verdicts, below). Every gate beside ran faster than the alone median.
While these runs held the heavy slot, no other lane's gate could run, whereas the window's gates ran on a box
shared with other lanes.

### Verdict: skills-loaded (exit 0)

#### skills-loaded (family skills-loaded): pass; faster beside: 20261201T155225Z try 1 gate 1: 18.6 s below the window's min 18.8 s

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T15:37:57Z, plus 2 same-tree controls; tries with overlap 2; range 18.8 to 34.0 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 23.5, max 34.0 | median 19.1, max 19.6 |
| item cpu s | median 17.7, max 30.1 | median 19.0, max 20.9 |
| gate wall s | median 559.7, max 700.9 | median 522.7, max 525.6 |

Beside tries:
- 20261201T153757Z try 1: lever exit 0, 2026-12-01T15:38:00Z to 2026-12-01T15:42:58Z, cpu 147.4 s, peak 252 MiB, overlap 13 ticks; gate 1 exit 0, item 19.6 s, cpu 20.9 s, wall 520 s
- 20261201T155225Z try 1: lever exit 0, 2026-12-01T16:10:57Z to 2026-12-01T16:19:20Z, cpu 137.8 s, peak 267 MiB, overlap 19 ticks; gate 1 exit 0, item 18.6 s, cpu 17.0 s, wall 526 s

Window gates (start, repo, head, item s, item cpu s):
- main 2026-12-01T14:18:51Z octo-feather-gh1393-1394 e8f98031 23.4 21.6
- main 2026-12-01T14:08:55Z octo-feather-gh1393-1394 e8f98031 23.8 23.8
- main 2026-12-01T10:45:37Z octo-feather-gh1384 3211de48 22.5 17.9
- main 2026-12-01T10:02:59Z octo-feather-gh1384-1385 250554e8 21.2 15.3
- main 2026-12-01T09:47:56Z octo-feather-gh1384-1385 250554e8 22.1 15.9
- main 2026-12-01T04:15:17Z octo-feather-gh1345 ce16bca1 23.7 18.1
- main 2026-12-01T02:39:38Z octo-feather-gh1343 bf19ddd0 28.9 16.6
- main 2026-12-01T01:09:34Z octo-feather-gh842 4fc7f801 34.0 30.1
- main 2026-11-28T21:26:09Z octo-feather-gh1343 dd42edd9 19.7 17.9
- main 2026-11-28T19:46:25Z octo-feather-gh1343 adcc975e 23.9 18.5
- main 2026-11-28T18:21:19Z octo-feather-gh1370 f9fe4bca 21.3 20.8
- main 2026-11-28T17:59:35Z octo-feather-gh1343-1363 97adff38 22.4 16.8
- main 2026-11-28T17:50:00Z octo-feather-gh1343-1363 97adff38 21.7 17.7
- main 2026-11-28T16:36:17Z octo-feather-gh1343-1369 31c7109e 20.6 15.5
- main 2026-11-28T16:27:09Z octo-feather-gh1343-1369 31c7109e 25.3 18.0
- main 2026-11-28T16:18:00Z octo-feather-gh1343-1369 31c7109e 25.3 18.9
- main 2026-11-28T16:08:09Z octo-feather-gh1343-1369 31c7109e 27.0 17.5
- main 2026-11-28T15:58:47Z octo-feather-gh1343-1369 31c7109e 20.6 15.4
- main 2026-11-28T15:50:16Z octo-feather-gh1343-1369 31c7109e 24.6 15.7
- main 2026-11-28T15:40:51Z octo-feather-gh1343-1369 31c7109e 26.2 17.4
- main 2026-11-28T15:31:44Z octo-feather-gh1343-1369 31c7109e 20.6 15.4
- main 2026-11-28T15:21:31Z octo-feather-gh1343-1369 31c7109e 22.3 16.3
- main 2026-11-28T13:20:59Z octo-feather-gh1345 31c4dc0b 28.3 20.2
- main 2026-11-28T12:17:44Z octo-feather-gh1345 5b6e8c91 20.7 16.4
- main 2026-11-28T12:05:36Z octo-feather-gh1343 d9b53f6b 25.8 16.6
- main 2026-11-28T11:54:40Z octo-feather-gh1343 d9b53f6b 21.8 17.6
- main 2026-11-28T11:24:16Z octo-feather-gh1345 7a5fad8d 26.0 20.2
- main 2026-11-28T11:05:00Z octo-feather-gh1345 593fe3df 25.2 17.7
- main 2026-11-28T10:52:27Z octo-feather-gh1337 9c5f4e4d 19.3 16.7
- main 2026-11-28T10:42:50Z octo-feather-gh1349 9bc76384 25.4 17.6
- control 2026-12-01T16:01:37Z octo-feather-gh1393-1395 891ba686 18.8 18.0
- control 2026-12-01T15:52:32Z octo-feather-gh1393-1395 891ba686 23.8 20.4

### Verdict: qa-history (exit 0)

#### qa-history (family qa-history): pass

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T16:20:14Z, plus 2 same-tree controls; tries with overlap 3; range 8.0 to 16.2 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 10.9, max 16.2 | median 11.8, max 12.7 |
| item cpu s | median 6.8, max 13.0 | median 8.8, max 9.4 |
| gate wall s | median 559.7, max 700.9 | median 560.4, max 613.5 |

Beside tries:
- 20261201T162014Z try 1: lever exit 0, 2026-12-01T16:20:18Z to 2026-12-01T16:22:59Z, cpu 57.0 s, peak 279 MiB, overlap 0 ticks; gate 1 exit 0, item 10.8 s, cpu 8.6 s, wall 497 s; no overlap: excluded, no beside measurement
- 20261201T162014Z try 2: lever exit 0, 2026-12-01T16:22:59Z to 2026-12-01T16:25:09Z, cpu 57.9 s, peak 281 MiB, overlap 0 ticks; gate 1 exit 0, item 10.8 s, cpu 8.6 s, wall 497 s; no overlap: excluded, no beside measurement
- 20261201T162014Z try 3: lever exit 0, 2026-12-01T16:25:09Z to 2026-12-01T16:27:41Z, cpu 58.9 s, peak 281 MiB, overlap 0 ticks; gate 1 exit 0, item 10.8 s, cpu 8.6 s, wall 497 s; no overlap: excluded, no beside measurement
- 20261201T162852Z try 1: lever exit 0, 2026-12-01T16:28:55Z to 2026-12-01T16:31:21Z, cpu 65.3 s, peak 284 MiB, overlap 0 ticks; gate 1 exit 0, item 9.8 s, cpu 7.5 s, wall 543 s; no overlap: excluded, no beside measurement
- 20261201T162852Z try 2: lever exit 0, 2026-12-01T16:31:21Z to 2026-12-01T16:34:00Z, cpu 70.0 s, peak 285 MiB, overlap 0 ticks; gate 1 exit 0, item 9.8 s, cpu 7.5 s, wall 543 s; no overlap: excluded, no beside measurement
- 20261201T162852Z try 3: lever exit 0, 2026-12-01T16:34:00Z to 2026-12-01T16:36:52Z, cpu 62.5 s, peak 280 MiB, overlap 0 ticks; gate 1 exit 0, item 9.8 s, cpu 7.5 s, wall 543 s; no overlap: excluded, no beside measurement
- 20261201T163815Z try 1: lever exit 0, 2026-12-01T16:38:18Z to 2026-12-01T16:40:42Z, cpu 63.1 s, peak 283 MiB, overlap 0 ticks; gate 1 exit 0, item 11.9 s, cpu 8.6 s, wall 525 s; no overlap: excluded, no beside measurement
- 20261201T163815Z try 2: lever exit 0, 2026-12-01T16:40:42Z to 2026-12-01T16:43:22Z, cpu 66.8 s, peak 282 MiB, overlap 0 ticks; gate 1 exit 0, item 11.9 s, cpu 8.6 s, wall 525 s; no overlap: excluded, no beside measurement
- 20261201T163815Z try 3: lever exit 0, 2026-12-01T16:43:22Z to 2026-12-01T16:45:50Z, cpu 56.8 s, peak 283 MiB, overlap 0 ticks; gate 1 exit 0, item 11.9 s, cpu 8.6 s, wall 525 s; no overlap: excluded, no beside measurement
- 20261201T164720Z try 1: lever exit 0, 2026-12-01T16:47:23Z to 2026-12-01T16:50:08Z, cpu 72.0 s, peak 288 MiB, overlap 0 ticks; gate 1 exit 0, item 14.2 s, cpu 6.7 s, wall 554 s; no overlap: excluded, no beside measurement
- 20261201T164720Z try 2: lever exit 0, 2026-12-01T16:50:08Z to 2026-12-01T16:52:59Z, cpu 65.5 s, peak 282 MiB, overlap 0 ticks; gate 1 exit 0, item 14.2 s, cpu 6.7 s, wall 554 s; no overlap: excluded, no beside measurement
- 20261201T164720Z try 3: lever exit 0, 2026-12-01T16:52:59Z to 2026-12-01T16:55:56Z, cpu 65.9 s, peak 285 MiB, overlap 0 ticks; gate 1 exit 0, item 14.2 s, cpu 6.7 s, wall 554 s; no overlap: excluded, no beside measurement
- 20261201T172343Z try 1: lever exit 0, 2026-12-01T17:23:46Z to 2026-12-01T17:26:08Z, cpu 66.5 s, peak 284 MiB, overlap 0 ticks; gate 1 exit 0, item 13.3 s, cpu 9.2 s, wall 524 s; no overlap: excluded, no beside measurement
- 20261201T172343Z try 2: lever exit 0, 2026-12-01T17:26:08Z to 2026-12-01T17:28:25Z, cpu 60.1 s, peak 291 MiB, overlap 0 ticks; gate 1 exit 0, item 13.3 s, cpu 9.2 s, wall 524 s; no overlap: excluded, no beside measurement
- 20261201T172343Z try 3: lever exit 0, 2026-12-01T17:28:25Z to 2026-12-01T17:31:13Z, cpu 63.5 s, peak 287 MiB, overlap 0 ticks; gate 1 exit 0, item 13.3 s, cpu 9.2 s, wall 524 s; no overlap: excluded, no beside measurement
- 20261201T173247Z try 1: lever exit 0, 2026-12-01T17:32:49Z to 2026-12-01T17:35:24Z, cpu 68.4 s, peak 288 MiB, overlap 0 ticks; gate 1 exit 0, item 10.7 s, cpu 8.8 s, wall 530 s; no overlap: excluded, no beside measurement
- 20261201T173247Z try 2: lever exit 0, 2026-12-01T17:35:24Z to 2026-12-01T17:37:31Z, cpu 60.4 s, peak 284 MiB, overlap 10 ticks; gate 1 exit 0, item 10.7 s, cpu 8.8 s, wall 530 s
- 20261201T174157Z try 1: lever exit 0, 2026-12-01T17:42:00Z to 2026-12-01T17:45:08Z, cpu 71.7 s, peak 286 MiB, overlap 0 ticks; gate 1 exit 0, item 9.2 s, cpu 7.2 s, wall 597 s; no overlap: excluded, no beside measurement
- 20261201T174157Z try 2: lever exit 0, 2026-12-01T17:45:08Z to 2026-12-01T17:47:31Z, cpu 67.4 s, peak 287 MiB, overlap 0 ticks; gate 1 exit 0, item 9.2 s, cpu 7.2 s, wall 597 s; no overlap: excluded, no beside measurement
- 20261201T174157Z try 3: lever exit 0, 2026-12-01T17:47:31Z to 2026-12-01T17:50:42Z, cpu 67.8 s, peak 288 MiB, overlap 0 ticks; gate 1 exit 0, item 9.2 s, cpu 7.2 s, wall 597 s; no overlap: excluded, no beside measurement
- 20261201T175215Z try 1: lever exit 0, 2026-12-01T17:52:18Z to 2026-12-01T17:55:31Z, cpu 75.4 s, peak 289 MiB, overlap 0 ticks; gate 1 exit 0, item 12.7 s, cpu 9.4 s, wall 613 s; no overlap: excluded, no beside measurement
- 20261201T175215Z try 2: lever exit 0, 2026-12-01T17:55:31Z to 2026-12-01T17:58:29Z, cpu 74.1 s, peak 287 MiB, overlap 0 ticks; gate 1 exit 0, item 12.7 s, cpu 9.4 s, wall 613 s; no overlap: excluded, no beside measurement
- 20261201T175215Z try 3: lever exit 0, 2026-12-01T17:58:29Z to 2026-12-01T18:01:46Z, cpu 69.9 s, peak 288 MiB, overlap 9 ticks; gate 1 exit 0, item 12.7 s, cpu 9.4 s, wall 613 s
- 20261201T180249Z try 1: lever exit 0, 2026-12-01T18:02:52Z to 2026-12-01T18:05:44Z, cpu 71.2 s, peak 289 MiB, overlap 0 ticks; gate 1 exit 0, item 11.8 s, cpu 8.8 s, wall 560 s; no overlap: excluded, no beside measurement
- 20261201T180249Z try 2: lever exit 0, 2026-12-01T18:05:44Z to 2026-12-01T18:08:19Z, cpu 67.3 s, peak 286 MiB, overlap 8 ticks; gate 1 exit 0, item 11.8 s, cpu 8.8 s, wall 560 s

Window gates (start, repo, head, item s, item cpu s):
- main 2026-12-01T14:18:51Z octo-feather-gh1393-1394 e8f98031 8.0 6.8
- main 2026-12-01T14:08:55Z octo-feather-gh1393-1394 e8f98031 11.3 9.1
- main 2026-12-01T10:45:37Z octo-feather-gh1384 3211de48 9.6 6.7
- main 2026-12-01T10:02:59Z octo-feather-gh1384-1385 250554e8 10.8 5.6
- main 2026-12-01T09:47:56Z octo-feather-gh1384-1385 250554e8 11.0 6.4
- main 2026-12-01T04:15:17Z octo-feather-gh1345 ce16bca1 12.6 7.8
- main 2026-12-01T02:39:38Z octo-feather-gh1343 bf19ddd0 14.6 6.8
- main 2026-12-01T01:09:34Z octo-feather-gh842 4fc7f801 12.3 8.9
- main 2026-11-28T21:26:09Z octo-feather-gh1343 dd42edd9 16.2 13.0
- main 2026-11-28T19:46:25Z octo-feather-gh1343 adcc975e 9.1 6.8
- main 2026-11-28T18:21:19Z octo-feather-gh1370 f9fe4bca 9.5 7.2
- main 2026-11-28T17:59:35Z octo-feather-gh1343-1363 97adff38 10.9 5.8
- main 2026-11-28T17:50:00Z octo-feather-gh1343-1363 97adff38 10.5 6.5
- main 2026-11-28T16:36:17Z octo-feather-gh1343-1369 31c7109e 11.4 6.7
- main 2026-11-28T16:27:09Z octo-feather-gh1343-1369 31c7109e 9.3 5.9
- main 2026-11-28T16:18:00Z octo-feather-gh1343-1369 31c7109e 9.7 6.0
- main 2026-11-28T16:08:09Z octo-feather-gh1343-1369 31c7109e 12.7 7.2
- main 2026-11-28T15:58:47Z octo-feather-gh1343-1369 31c7109e 11.1 6.7
- main 2026-11-28T15:50:16Z octo-feather-gh1343-1369 31c7109e 12.3 7.3
- main 2026-11-28T15:40:51Z octo-feather-gh1343-1369 31c7109e 12.9 7.8
- main 2026-11-28T15:31:44Z octo-feather-gh1343-1369 31c7109e 12.9 7.8
- main 2026-11-28T15:21:31Z octo-feather-gh1343-1369 31c7109e 10.7 6.9
- main 2026-11-28T13:20:59Z octo-feather-gh1345 31c4dc0b 10.6 6.0
- main 2026-11-28T12:17:44Z octo-feather-gh1345 5b6e8c91 12.5 6.9
- main 2026-11-28T12:05:36Z octo-feather-gh1343 d9b53f6b 10.6 5.7
- main 2026-11-28T11:54:40Z octo-feather-gh1343 d9b53f6b 15.0 6.0
- main 2026-11-28T11:24:16Z octo-feather-gh1345 7a5fad8d 10.6 7.2
- main 2026-11-28T11:05:00Z octo-feather-gh1345 593fe3df 11.0 7.0
- main 2026-11-28T10:52:27Z octo-feather-gh1337 9c5f4e4d 9.6 6.2
- main 2026-11-28T10:42:50Z octo-feather-gh1349 9bc76384 8.5 5.6
- control 2026-12-01T16:01:37Z octo-feather-gh1393-1395 891ba686 12.2 8.5
- control 2026-12-01T15:52:32Z octo-feather-gh1393-1395 891ba686 9.1 6.6

### Verdict: qc-gh-snapshot (exit 0)

#### qc-gh-snapshot (family qc-gh-snapshot): pass; faster beside: 20261201T171447Z try 1 gate 1: 35.3 s below the window's min 36.9 s

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T16:56:52Z, plus 2 same-tree controls; tries with overlap 3; range 36.9 to 64.2 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 44.7, max 64.2 | median 37.5, max 40.5 |
| item cpu s | median 26.7, max 40.4 | median 30.0, max 32.4 |
| gate wall s | median 559.7, max 700.9 | median 508.5, max 526.6 |

Beside tries:
- 20261201T165652Z try 1: lever exit 0, 2026-12-01T16:56:56Z to 2026-12-01T17:01:20Z, cpu 155.7 s, peak 372 MiB, overlap 20 ticks; gate 1 exit 0, item 40.5 s, cpu 32.4 s, wall 527 s
- 20261201T170559Z try 1: lever exit 0, 2026-12-01T17:06:02Z to 2026-12-01T17:10:01Z, cpu 145.7 s, peak 371 MiB, overlap 16 ticks; gate 1 exit 0, item 37.5 s, cpu 30.0 s, wall 509 s
- 20261201T171447Z try 1: lever exit 0, 2026-12-01T17:14:50Z to 2026-12-01T17:18:49Z, cpu 138.4 s, peak 372 MiB, overlap 6 ticks; gate 1 exit 0, item 35.3 s, cpu 27.3 s, wall 508 s

Window gates (start, repo, head, item s, item cpu s):
- main 2026-12-01T14:18:51Z octo-feather-gh1393-1394 e8f98031 45.7 34.0
- main 2026-12-01T14:08:55Z octo-feather-gh1393-1394 e8f98031 48.8 38.3
- main 2026-12-01T10:45:37Z octo-feather-gh1384 3211de48 37.2 27.0
- main 2026-12-01T10:02:59Z octo-feather-gh1384-1385 250554e8 46.8 26.9
- main 2026-12-01T09:47:56Z octo-feather-gh1384-1385 250554e8 49.7 22.3
- main 2026-12-01T04:15:17Z octo-feather-gh1345 ce16bca1 45.1 28.9
- main 2026-12-01T02:39:38Z octo-feather-gh1343 bf19ddd0 56.0 26.3
- main 2026-12-01T01:09:34Z octo-feather-gh842 4fc7f801 46.5 40.4
- main 2026-11-28T21:26:09Z octo-feather-gh1343 dd42edd9 46.6 37.8
- main 2026-11-28T19:46:25Z octo-feather-gh1343 adcc975e 42.3 27.6
- main 2026-11-28T18:21:19Z octo-feather-gh1370 f9fe4bca 39.6 30.5
- main 2026-11-28T17:59:35Z octo-feather-gh1343-1363 97adff38 50.1 25.1
- main 2026-11-28T17:50:00Z octo-feather-gh1343-1363 97adff38 50.3 28.1
- main 2026-11-28T16:36:17Z octo-feather-gh1343-1369 31c7109e 36.9 23.2
- main 2026-11-28T16:27:09Z octo-feather-gh1343-1369 31c7109e 44.9 24.3
- main 2026-11-28T16:18:00Z octo-feather-gh1343-1369 31c7109e 37.8 23.9
- main 2026-11-28T16:08:09Z octo-feather-gh1343-1369 31c7109e 50.0 28.1
- main 2026-11-28T15:58:47Z octo-feather-gh1343-1369 31c7109e 43.7 26.8
- main 2026-11-28T15:50:16Z octo-feather-gh1343-1369 31c7109e 39.5 24.2
- main 2026-11-28T15:40:51Z octo-feather-gh1343-1369 31c7109e 46.6 26.6
- main 2026-11-28T15:31:44Z octo-feather-gh1343-1369 31c7109e 43.3 26.6
- main 2026-11-28T15:21:31Z octo-feather-gh1343-1369 31c7109e 64.2 27.3
- main 2026-11-28T13:20:59Z octo-feather-gh1345 31c4dc0b 42.4 26.4
- main 2026-11-28T12:17:44Z octo-feather-gh1345 5b6e8c91 42.5 25.2
- main 2026-11-28T12:05:36Z octo-feather-gh1343 d9b53f6b 44.5 24.3
- main 2026-11-28T11:54:40Z octo-feather-gh1343 d9b53f6b 42.4 25.9
- main 2026-11-28T11:24:16Z octo-feather-gh1345 7a5fad8d 47.3 27.0
- main 2026-11-28T11:05:00Z octo-feather-gh1345 593fe3df 44.9 25.3
- main 2026-11-28T10:52:27Z octo-feather-gh1337 9c5f4e4d 39.4 25.8
- main 2026-11-28T10:42:50Z octo-feather-gh1349 9bc76384 38.5 24.3
- control 2026-12-01T16:01:37Z octo-feather-gh1393-1395 891ba686 42.7 29.7
- control 2026-12-01T15:52:32Z octo-feather-gh1393-1395 891ba686 44.3 31.9

### Status (#1395)

- **qa-history, skills-loaded, qc-gh-snapshot: pass** (`beside.py verdict --main e8f98031`, exit 0 each, #1396's
  beside.py). `e2e_family` set to the case's own name in each case.toml.
- skills-loaded and qc-gh-snapshot pass "faster beside". No new runs: their kept runs (2 and 3) are those above.
  Runs 3 to 5 of skills-loaded and 4 and 5 of qc-gh-snapshot were refused under the first verdict and never ran.
- Superseded: the first verdict's status of these two, "not proved beside a full gate: runs only with the heavy
  slot free", and its overlap bound rows (lever run alone 88 s and 55 s, beside 298 to 503 s and 239 to 264 s).

### Demo (#1395, gh1393 tip 16f5490e merged, the three markers in the tree, 2026-12-01 23:02Z)

- `scripts/check-parity`: exit 0 (`parity: ok (156 patches)`).
- `tests/parity/lever.py --background skills-loaded`: marked; parity holds, exit 0, 84 s.
- `tests/parity/lever.py --background qa-history`: marked; parity holds, exit 0, 46 s.
- `tests/parity/lever.py --background qc-gh-snapshot`: marked; parity holds, exit 0, 92 s.
- None printed the unproved e2e line or a heavy slot wait: each case names its family.

## Family of #1396: qc-advisory (qc-advisory, -loop, -node-shim, -shows)

Brief: #1396. The fixed test above, with #1396's measurement fixes, void runs, raw logs out of git and the proof
tree (The test). Every verdict below is `beside.py verdict --main e8f98031 CASE`, pasted as printed; none by hand.
One family, four cases; one case per run (their probes share qc_advisory.py, so two cases in one run would see
each other's overlap).

### Clean tree first

`tests/parity/lever.py CASE` alone at 5737e2f9, clean tree (2026-12-01 19:09Z to 19:13Z). Parity holds, exit 0:

| case | wall | user CPU |
| --- | --- | --- |
| qc-advisory | 145 s | 223 s |
| qc-advisory-loop | 43 s | 44 s |
| qc-advisory-node-shim | 34 s | 40 s |
| qc-advisory-shows | 49 s | 52 s |

Alone in evidence/gh1343/survey.md (batch, no --background): 216, 60, 55 and 70 s.

### No model (checked before the batch)

- Lever side: every old and new run under `bwrap --unshare-net` (tests/parity/lever.py OFFLINE), so no network.
- Both sides: the stub classifier pi (tests/fixtures/classify-stub/pi) first on PATH; the old shell test checks
  that the recipe's pi is the stub before anything runs; the scenario module asserts the same
  (tests/gate/kit/qc_advisory.py no_pi). The fake herdr. qc's sandbox (srt) around the judge.
- A gate's `503 model ... unreachable` (run 20261201T203553Z) is test_director_reflect's own stand-in reflector
  in another network namespace (MODEL_DOWN): no model either.

### Resources claimed (from reading the tests)

- tests/gate/kit/qc_advisory.py, each scenario its own command: a Scratch dir (mkdtemp); the scratch target
  prepared once per gate run (shared set-up `shared-qc-advisory` in the gate's run dir; the lever's runs have
  their own copy and run dir); `octo-feather-qc` under `timeout -k 5 180`; a qc sandbox (srt) per demo and one
  for the advice; the refused-pi runs bounded by LIMIT_S 90.
- The old tests (tests/qc-advisory.sh at 3e8c414; the a00d2e09 items): the same, through `just qc`, with `unshare -rm`.
- No fixed port, no systemd unit, no Herdr session. Shared read only: the pi, mise and node installs.

### Probes (gate side: the scenario module run as a command)

The items are pytest-native and run in xdist workers, so the default probe (the test file) never shows on the gate's
side. Each item runs `python3 .../tests/gate/kit/qc_advisory.py SCENARIO [ARG]` (conftest `case`), and no other gate
item runs that file:

| case | its `new` | probe |
| --- | --- | --- |
| qc-advisory | test_qc_advisory.py (the file) | `/tests/gate/kit/qc_advisory.py` |
| qc-advisory-loop | `::test_no_pi` (both params) | `/tests/gate/kit/qc_advisory.py no_pi` |
| qc-advisory-node-shim | `::test_shows` | `/tests/gate/kit/qc_advisory.py shows` |
| qc-advisory-shows | `::test_shows` | `/tests/gate/kit/qc_advisory.py shows` |

Seen on both sides (sampler.log): e.g. run 20261201T191411Z, lever side 19:15:02Z to 19:17:41Z (107 ticks), gate
side 19:20:49Z to 19:20:55Z (7 ticks). The gate reaches these items 5 to 6 min in, so a short case needs several
tries (`--tries 6` from 20:49Z) for one to overlap.

### Measurement fixes made on the way (#1396; window and pass rule otherwise as ruled)

- loop's `new` is a parametrized function; beside.py read no item time for it (window 0 gates). It now sums
  `new[...]` items, as for a file.
- A try with no overlap is no beside measurement (excluded, listed). A beside time below the window's min passes
  as `faster beside`; only above the max fails. No overlapping try: `no verdict yet`.
- A real red try: not proved unless 3 clean overlapping tries (#1402).

### Runs

- Box: 8 vCPU, 15 GiB. Lowest MemAvailable seen: 7350 MiB. The heavy slot self-granted to gh1393 each time.
- Head 5737e2f9 plus the uncommitted marker of the case running (runs 19:14Z to 20:49Z), then the proof tree
  (`<worktree>-proof`, detached, proof commit 6ca028ea marking loop and node-shim) from 21:56Z.
- Peak memory per lever try: qc-advisory 268 MiB, -loop 245 to 254, -node-shim 247 to 256, -shows 251 to 256.
- Leftovers: none of a run's own lever in any kept run (the verdict's leftover rule).
- Void (judged by nothing, each with void.txt and its evidence; director's word on #1396):
  - 20261201T203553Z (loop): gate 1 red because I edited beside.py in the tree under test during it.
  - 20261201T204544Z (node-shim): gate 1 red because my basedpyright call rewrote .basedpyright/baseline.json; I
    stopped the run.
  - 20261201T210357Z (node-shim, try 1 not void) and 20261201T211108Z (loop): every gate red at static checks from
    my first proof-tree build (check-owner-field: the proof commit had no Owner field; check-refs: a raw gate log
    committed with a retired word). Nothing measured.
- The first proof tree (under .git/octo-feather/, an 85-char path) failed a smoke gate in test_qa_rt: its want
  quotes a kit path cut at 120 characters (scripts/eval_grading.py show). It now sits beside the worktree; smoke
  gate there green (614 passed, 6ca028ea, 21:47Z), and it counts as a same-tree control.

### Effect seen

| case | item s alone: median, max | item s beside: median, max | item CPU s alone | item CPU s beside | gate wall s alone | gate wall s beside |
| --- | --- | --- | --- | --- | --- | --- |
| qc-advisory | 66.2, 82.9 | 63.1, 63.1 | 37.8, 60.7 | 46.9, 46.9 | 565.6, 700.9 | 573.8, 573.8 |
| qc-advisory-loop | 17.9, 24.9 | 17.9, 20.1 | 10.4, 18.5 | 12.8, 14.2 | 563.8, 700.9 | 570.5, 593.2 |
| qc-advisory-node-shim | 7.6, 12.9 | 7.4, 7.4 | 4.3, 8.5 | 5.5, 5.5 | 563.8, 700.9 | 507.7, 507.7 |
| qc-advisory-shows | 7.5, 12.9 | 7.6, 7.8 | 4.3, 8.5 | 5.5, 5.8 | 565.6, 700.9 | 541.1, 552.2 |

As for spend-ledger: the item's own CPU is up beside (the lever at SCHED_IDLE still shares caches and SMT
siblings), its time within the window. Overlapping tries per case: qc-advisory 1, -loop 2, -node-shim 1,
-shows 2 (the rule wants overlap seen, so at least 1; 3 clean after a real red).

### node-shim's real reds (#1402, not fixed here)

Two lever tries failed parity on the old side only (a00d2e09 test_node_shim), each with qc's sandbox not starting:
- 20261201T210357Z try 1: `Error: Sandbox dependencies not available: socat not installed` / `qc sandbox: FAIL srt
  sandbox did not start the inner (srt exit 1)` (socat is /bin/socat).
- 20261201T215641Z try 2: `advisory model judgment unavailable (...): sandbox: proof failed, bench not run: qc
  sandbox: FAIL srt sandbox did not start the inner (srt exit 1)`.
Raw logs: each run.json's `logs`. Per the director, node-shim was stopped at its first red in the proof tree.

### Verdicts (`beside.py verdict --main e8f98031 CASE`; window gates: rerun it)

#### qc-advisory (family (unmarked)): pass

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T20:16:47Z, plus 2 same-tree controls; tries with overlap 1; range 53.6 to 82.9 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 66.2, max 82.9 | median 63.1, max 63.1 |
| item cpu s | median 37.8, max 60.7 | median 46.9, max 46.9 |
| gate wall s | median 565.6, max 700.9 | median 573.8, max 573.8 |

Beside tries:
- 20261201T201647Z try 1: lever exit 0, 2026-12-01T20:16:51Z to 2026-12-01T20:23:43Z, cpu 213.8 s, peak 268 MiB, overlap 13 ticks; gate 1 exit 0, item 63.1 s, cpu 46.9 s, wall 574 s

#### qc-advisory-loop (family (unmarked)): pass

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T19:58:24Z, plus 2 same-tree controls; tries with overlap 2; range 14.2 to 24.9 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 17.9, max 24.9 | median 17.9, max 20.1 |
| item cpu s | median 10.4, max 18.5 | median 12.8, max 14.2 |
| gate wall s | median 563.8, max 700.9 | median 570.5, max 593.2 |

Beside tries:
- 20261201T195824Z try 1: lever exit 0, 2026-12-01T19:58:28Z to 2026-12-01T20:01:19Z, cpu 75.3 s, peak 254 MiB, overlap 0 ticks; gate 1 exit 0, item 15.7 s, cpu 11.3 s, wall 548 s; no overlap: excluded, no beside measurement
- 20261201T195824Z try 2: lever exit 0, 2026-12-01T20:01:19Z to 2026-12-01T20:04:10Z, cpu 76.7 s, peak 254 MiB, overlap 3 ticks; gate 1 exit 0, item 15.7 s, cpu 11.3 s, wall 548 s
- 20261201T222941Z try 1: lever exit 0, 2026-12-01T22:29:45Z to 2026-12-01T22:32:43Z, cpu 72.7 s, peak 245 MiB, overlap 0 ticks; gate 1 exit 0, item 20.1 s, cpu 14.2 s, wall 593 s; no overlap: excluded, no beside measurement
- 20261201T222941Z try 2: lever exit 0, 2026-12-01T22:32:43Z to 2026-12-01T22:35:32Z, cpu 76.2 s, peak 246 MiB, overlap 2 ticks; gate 1 exit 0, item 20.1 s, cpu 14.2 s, wall 593 s
- 20261201T203553Z try 1: void: gate 1 red from my own edit of beside.py in the tree under test during the gate, not the lever or the case (director's ruling on #1396); lever exit 0, 2026-12-01T20:35:56Z to 2026-12-01T20:38:48Z, overlap 0 ticks; gate 1 exit 1
- 20261201T203553Z try 2: void: gate 1 red from my own edit of beside.py in the tree under test during the gate, not the lever or the case (director's ruling on #1396); lever exit 0, 2026-12-01T20:38:48Z to 2026-12-01T20:41:19Z, overlap 10 ticks; gate 1 exit 1
- 20261201T211108Z try 1: void: every control and gate red at static checks from my own build of the proof tree: no test reached, nothing measured (director's word on #1396); lever exit 0, 2026-12-01T21:12:04Z to 2026-12-01T21:15:27Z, overlap 0 ticks; gate 1 exit 1; gate 2 exit 1; gate 3 exit 1; gate 4 exit 1; gate 5 exit 1; gate 6 exit 1; gate 7 exit 1; gate 8 exit 1; gate 9 exit 1; gate 10 exit 1; gate 11 exit 1; gate 12 exit 1
- 20261201T211108Z try 2: void: every control and gate red at static checks from my own build of the proof tree: no test reached, nothing measured (director's word on #1396); lever exit 0, 2026-12-01T21:15:27Z to 2026-12-01T21:18:12Z, overlap 0 ticks; gate 1 exit 1; gate 2 exit 1; gate 3 exit 1; gate 4 exit 1; gate 5 exit 1; gate 6 exit 1; gate 7 exit 1; gate 8 exit 1; gate 9 exit 1; gate 10 exit 1; gate 11 exit 1; gate 12 exit 1

#### qc-advisory-node-shim (family (unmarked)): not proved: a red try (20261201T215641Z try 2: lever exit 1; 20261201T210357Z try 1: lever exit 1): runs only with the heavy slot free unless 3 clean overlapping tries pass (#1402); clean overlapping tries 1

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T20:07:50Z, plus 2 same-tree controls; tries with overlap 1; range 6.0 to 12.9 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 7.6, max 12.9 | median 7.4, max 7.4 |
| item cpu s | median 4.3, max 8.5 | median 5.5, max 5.5 |
| gate wall s | median 563.8, max 700.9 | median 507.7, max 507.7 |

Beside tries:
- 20261201T200750Z try 1: lever exit 0, 2026-12-01T20:07:53Z to 2026-12-01T20:09:46Z, cpu 44.0 s, peak 253 MiB, overlap 0 ticks; gate 1 exit 0, item 5.3 s, cpu 4.0 s, wall 520 s; no overlap: excluded, no beside measurement
- 20261201T200750Z try 2: lever exit 0, 2026-12-01T20:09:46Z to 2026-12-01T20:11:16Z, cpu 46.4 s, peak 254 MiB, overlap 0 ticks; gate 1 exit 0, item 5.3 s, cpu 4.0 s, wall 520 s; no overlap: excluded, no beside measurement
- 20261201T200750Z try 3: lever exit 0, 2026-12-01T20:11:16Z to 2026-12-01T20:12:39Z, cpu 44.8 s, peak 255 MiB, overlap 0 ticks; gate 1 exit 0, item 5.3 s, cpu 4.0 s, wall 520 s; no overlap: excluded, no beside measurement
- 20261201T204904Z try 1: lever exit 0, 2026-12-01T20:49:08Z to 2026-12-01T20:51:05Z, cpu 44.7 s, peak 256 MiB, overlap 0 ticks; gate 1 exit 0, item 7.4 s, cpu 5.5 s, wall 508 s; no overlap: excluded, no beside measurement
- 20261201T204904Z try 2: lever exit 0, 2026-12-01T20:51:05Z to 2026-12-01T20:52:21Z, cpu 43.5 s, peak 254 MiB, overlap 0 ticks; gate 1 exit 0, item 7.4 s, cpu 5.5 s, wall 508 s; no overlap: excluded, no beside measurement
- 20261201T204904Z try 3: lever exit 0, 2026-12-01T20:52:21Z to 2026-12-01T20:53:39Z, cpu 46.0 s, peak 256 MiB, overlap 0 ticks; gate 1 exit 0, item 7.4 s, cpu 5.5 s, wall 508 s; no overlap: excluded, no beside measurement
- 20261201T204904Z try 4: lever exit 0, 2026-12-01T20:53:39Z to 2026-12-01T20:55:29Z, cpu 40.8 s, peak 255 MiB, overlap 4 ticks; gate 1 exit 0, item 7.4 s, cpu 5.5 s, wall 508 s
- 20261201T215641Z try 1: lever exit 0, 2026-12-01T22:07:56Z to 2026-12-01T22:10:20Z, cpu 57.6 s, peak 247 MiB, overlap 0 ticks; gate 1 exit 0, item 9.6 s, cpu 6.5 s, wall 606 s; no overlap: excluded, no beside measurement
- 20261201T215641Z try 2: lever exit 1, 2026-12-01T22:10:21Z to 2026-12-01T22:12:26Z, cpu 60.8 s, peak 247 MiB, overlap 0 ticks; gate 1 exit 0, item 9.6 s, cpu 6.5 s, wall 606 s; no overlap: excluded, no beside measurement
- 20261201T215641Z try 3: lever exit 0, 2026-12-01T22:12:26Z to 2026-12-01T22:14:26Z, cpu 51.6 s, peak 247 MiB, overlap 0 ticks; gate 1 exit 0, item 9.6 s, cpu 6.5 s, wall 606 s; no overlap: excluded, no beside measurement
- 20261201T215641Z try 4: lever exit 0, 2026-12-01T22:14:26Z to 2026-12-01T22:16:38Z, cpu 47.6 s, peak 247 MiB, overlap 0 ticks; gate 1 exit 0, item 9.6 s, cpu 6.5 s, wall 606 s; no overlap: excluded, no beside measurement
- 20261201T215641Z try 5: lever exit 0, 2026-12-01T22:16:38Z to 2026-12-01T22:18:42Z, cpu 43.8 s, peak 247 MiB, overlap 0 ticks; gate 1 exit 0, item 9.6 s, cpu 6.5 s, wall 606 s; gate 2 exit 0, item 7.4 s, cpu 5.4 s, wall 553 s; no overlap: excluded, no beside measurement
- 20261201T215641Z try 6: lever exit 0, 2026-12-01T22:18:42Z to 2026-12-01T22:20:47Z, cpu 53.9 s, peak 248 MiB, overlap 0 ticks; gate 2 exit 0, item 7.4 s, cpu 5.4 s, wall 553 s; no overlap: excluded, no beside measurement
- 20261201T204544Z try 1: void: gates red from my own basedpyright call rewriting .basedpyright/baseline.json in the tree under test, then the run stopped by me; not the lever or the case (director's ruling on #1396); lever exit -15, 2026-12-01T20:45:48Z to 2026-12-01T20:46:47Z, overlap 0 ticks; gate 1 exit 1; gate 2 exit 130
- 20261201T210357Z try 1: not void (lever judged): lever exit 1, 2026-12-01T21:05:04Z to 2026-12-01T21:06:57Z, overlap 0 ticks; gates void (every control and gate red at static checks from my own build of the proof tree: no test reached, nothing measured (director's word on #1396)): gate 1 exit 1; gate 2 exit 1; gate 3 exit 1; gate 4 exit 1; gate 5 exit 1; gate 6 exit 1; gate 7 exit 1; gate 8 exit 1; gate 9 exit 1; gate 10 exit 1; gate 11 exit 1; gate 12 exit 1
- 20261201T210357Z try 2: void: every control and gate red at static checks from my own build of the proof tree: no test reached, nothing measured (director's word on #1396); lever exit 0, 2026-12-01T21:06:57Z to 2026-12-01T21:09:17Z, overlap 0 ticks; gate 1 exit 1; gate 2 exit 1; gate 3 exit 1; gate 4 exit 1; gate 5 exit 1; gate 6 exit 1; gate 7 exit 1; gate 8 exit 1; gate 9 exit 1; gate 10 exit 1; gate 11 exit 1; gate 12 exit 1
- 20261201T210357Z try 3: void: every control and gate red at static checks from my own build of the proof tree: no test reached, nothing measured (director's word on #1396); lever exit 0, 2026-12-01T21:09:17Z to 2026-12-01T21:10:57Z, overlap 0 ticks; gate 1 exit 1; gate 2 exit 1; gate 3 exit 1; gate 4 exit 1; gate 5 exit 1; gate 6 exit 1; gate 7 exit 1; gate 8 exit 1; gate 9 exit 1; gate 10 exit 1; gate 11 exit 1; gate 12 exit 1

#### qc-advisory-shows (family (unmarked)): pass

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T19:14:11Z, plus 2 same-tree controls; tries with overlap 2; range 6.0 to 12.9 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 7.5, max 12.9 | median 7.6, max 7.8 |
| item cpu s | median 4.3, max 8.5 | median 5.5, max 5.8 |
| gate wall s | median 565.6, max 700.9 | median 541.1, max 552.2 |

Beside tries:
- 20261201T191411Z try 1: lever exit 0, 2026-12-01T19:14:15Z to 2026-12-01T19:17:45Z, cpu 87.4 s, peak 253 MiB, overlap 0 ticks; gate 1 exit 0, item 6.8 s, cpu 5.5 s, wall 595 s; no overlap: excluded, no beside measurement
- 20261201T192809Z try 1: lever exit 0, 2026-12-01T19:48:57Z to 2026-12-01T19:52:02Z, cpu 80.2 s, peak 253 MiB, overlap 0 ticks; gate 1 exit 0, item 7.3 s, cpu 5.1 s, wall 552 s; no overlap: excluded, no beside measurement
- 20261201T192809Z try 2: lever exit 0, 2026-12-01T19:52:02Z to 2026-12-01T19:54:23Z, cpu 72.2 s, peak 255 MiB, overlap 0 ticks; gate 1 exit 0, item 7.3 s, cpu 5.1 s, wall 552 s; no overlap: excluded, no beside measurement
- 20261201T192809Z try 3: lever exit 0, 2026-12-01T19:54:23Z to 2026-12-01T19:57:07Z, cpu 69.3 s, peak 251 MiB, overlap 5 ticks; gate 1 exit 0, item 7.3 s, cpu 5.1 s, wall 552 s
- 20261201T202642Z try 1: lever exit 0, 2026-12-01T20:26:46Z to 2026-12-01T20:28:49Z, cpu 63.6 s, peak 256 MiB, overlap 0 ticks; gate 1 exit 0, item 7.8 s, cpu 5.8 s, wall 530 s; no overlap: excluded, no beside measurement
- 20261201T202642Z try 2: lever exit 0, 2026-12-01T20:28:49Z to 2026-12-01T20:31:51Z, cpu 75.5 s, peak 254 MiB, overlap 0 ticks; gate 1 exit 0, item 7.8 s, cpu 5.8 s, wall 530 s; no overlap: excluded, no beside measurement
- 20261201T202642Z try 3: lever exit 0, 2026-12-01T20:31:51Z to 2026-12-01T20:34:23Z, cpu 65.4 s, peak 256 MiB, overlap 8 ticks; gate 1 exit 0, item 7.8 s, cpu 5.8 s, wall 530 s

### Overlap bound

| case | its lever run alone | its lever run beside a full gate (`--background`) | overlap bound |
| --- | --- | --- | --- |
| qc-advisory-node-shim (not proved) | 34 s (`lever.py`, 5737e2f9); 55 s (survey.md) | 76 to 144 s (the tries above) | one lever run: at most 144 s seen |

The three proved cases run under --background beside a full gate; each try overlapped a gate for at most its own
lever run: qc-advisory 412 s, -loop 169 to 178 s, -shows 123 to 211 s.

### Recomputed earlier verdicts (#1396's beside.py, `--main e8f98031`)

- spend-ledger: unchanged, not proved beside a full gate (48.8 s above 41.3 s); 5 overlapping tries.
- qa-history: unchanged, pass; 3 overlapping tries of 24.
- skills-loaded: was outside the window (18.6 s below 18.8 s), now pass, faster beside; 2 overlapping tries.
- qc-gh-snapshot: was outside the window (35.3 s below 36.9 s), now pass, faster beside; 3 overlapping tries.
- No marker changed for them; their tries are the director's to assign.

### Minimum of three (2026-12-03)

The test's addition above (#1433), computed by `beside.py verdict --main e8f98031` (counts: overlapping tries,
overlap seen, lever and every gate beside green). Verdicts it changes, pass to not proved:

- qc-advisory: 1 of the 3 wanted.
- qc-advisory-loop: 2 of the 3 wanted.
- qc-advisory-shows: 2 of the 3 wanted.
- skills-loaded: 2 of the 3 wanted (still reported faster beside).
- install-check, qa, template-languages (evidence/gh1343/e2e-families.md, The family table): proved on 1 lever
  run each under gh1343's rule, not yet run under this test (`beside.py verdict`: no kept run), so not proved
  under it.

Unchanged: qa-history pass (3), qc-gh-snapshot pass (3, faster beside), spend-ledger not proved beside a full gate
(above the window), qc-advisory-node-shim not proved (a red try, 1 clean overlapping try of 3).

Markers unchanged: the top-up ticket #1436 decides them.

### Status (#1396)

- **qc-advisory, qc-advisory-loop, qc-advisory-shows: pass.** `e2e_family = "qc-advisory"` set in each case.toml.
- **qc-advisory-node-shim: not proved**, a real red try (#1402): runs only with the heavy slot free unless 3 clean
  overlapping tries pass; 1 so far. No marker.

### Demo (#1396, head bdb1a9b3, 2026-12-01 22:43Z)

- `scripts/check-parity`: exit 0 (`parity: ok (156 patches)`).
- `tests/parity/lever.py --background qc-advisory-shows`: marked (`e2e_family = "qc-advisory"`, its proof runs
  20261201T192809Z and 20261201T202642Z above); parity holds, exit 0, 45 s.

## Family of #1435: lane-ci-start

Brief: #1435 (parent #1404, director's lane brief on #1404, item 1). The fixed test above with its minimum of three
overlapping tries (#1433). One case, its family its own name. The verdict below is `beside.py verdict
lane-ci-start` at the default `--main`, origin/main, read as e34dde8d; pasted as printed, none by hand.

### Clean tree first

`tests/parity/lever.py lane-ci-start` alone at ec9ebedf, clean tree (2026-12-03 08:19Z to 08:21Z): parity holds,
exit 0, 95 s wall, 78 s user CPU (both seeded defects fail old and new). Alone in evidence/gh1343/survey.md
(#1434): 90 s, 249 MiB.

### Resources claimed (from reading the tests)

- New, tests/gate/kit/lane_ci_start.py (each item its own command through conftest `case`): a Scratch dir; HOME,
  TMPDIR and the caches in it; XDG_STATE_HOME set to its own `xdg`; HERDR_SESSION dropped. The lane repo built
  once per gate run (`prepare("lane-ci-start")` under the run's GATE_RUN_DIR, the lever's runs their own copy and
  run dir), copied into each scratch. The testkit's gh answers only the recorded tape (testkit/recordings/
  lane-ci-start.json), no network. `octo-feather-gate record` writes its git note in the scratch repo and its
  record under the scratch state dir. Time limits: ci-start's own `--wait` 30, 0 and 1 s, polling the tape.
- Old, tests/lane-ci-start.sh at b20ee656: `mktemp -d` for HOME, XDG_STATE_HOME, the fake gh (inline, python
  over JSON files there) and the repo; a trap removes it. `--wait 30` and `--wait 1`.
- No fixed port, no systemd unit, no Herdr session, no model. Shared read only: the kit's scripts, the kit venv.

### Probes (gate side: the scenario module run as a command)

The items are pytest-native, so the default probe (the old test path) never shows on the gate's side. Each item
runs `python3 .../tests/gate/kit/lane_ci_start.py SCENARIO` (bare, or after `octo-feather-qc --capture-case ...
--`); tests/gate/kit/lane_review_resolution.py only imports it, so no other gate item has that file in argv.
Probes: `--probe /tests/lane-ci-start.sh --probe /tests/gate/kit/lane_ci_start.py` (the old path as the default,
plus the module). Proved in the smoke before the first full run: its sampler.log shows the probe on the gate's
side in 58 ticks (08:22:13Z to 08:31:49Z), 14 of them under the lever too.

### Runs

- Box: 8 vCPU, 15 GiB. Load 3.6 to 20.9 (sampler). Lowest MemAvailable seen: 7624 MiB.
- Head ec9ebedf, in the proof tree (`<worktree>-proof`, detached, proof commit 6d6ebc96 marking lane-ci-start).
- The heavy slot self-granted to gh1404; runs 2 and 3 queued behind #1436's run (08:33Z to 08:44Z, 09:21Z to
  09:43Z) as beside.py asks every 60 s.
- 20261203T082157Z: the smoke (`--controls 0 --max-gates 1 --tries 1`): green, overlap 14 ticks.
- 20261203T083348Z: two same-tree alone controls (08:45Z, 08:54Z), then gate 1 and try 1: green, overlap 20 ticks.
- 20261203T092145Z: gate 1 and try 1: green, overlap 18 ticks.
- Every try overlapped on its first go, so each run had one try. No red, no void.
- Leftovers: none (only the lever's own log dirs, /tmp/parity-lane-ci-start-*, kept by design).
- run.json home paths generalized by evidence/gh237/generalize_paths.py (as fdb6b243); the verdict is the same
  before and after.

### Effect seen

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | 32.9, 45.3 | 37.9, 38.0 |
| item cpu s | 8.9, 16.3 | 11.8, 12.4 |
| gate wall s | 577.3, 790.8 | 585.0, 627.4 |

Beside, the item ran 36.6 to 38.0 s, inside the window (28.2 to 45.3 s), above its median: the same direction as
spend-ledger and qc-advisory (its own CPU up, the lever at SCHED_IDLE still sharing caches and SMT siblings). The
two same-tree controls alone took 36.6 and 36.8 s, so most of the move is this tree, not the lever. Peak memory
per lever try: 246 to 250 MiB.

### Verdict: `beside.py verdict lane-ci-start` (origin/main e34dde8d; exit 0)

#### lane-ci-start (family lane-ci-start): pass on 3 overlapping tries

Window: 30 full green gates on origin/main (e34dde8d) before 2026-12-03T08:21:57Z, plus 2 same-tree controls; tries with overlap 3; range 28.2 to 45.3 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 32.9, max 45.3 | median 37.9, max 38.0 |
| item cpu s | median 8.9, max 16.3 | median 11.8, max 12.4 |
| gate wall s | median 577.3, max 790.8 | median 585.0, max 627.4 |

Beside tries:
- 20261203T082157Z try 1: lever exit 0, 2026-12-03T08:22:03Z to 2026-12-03T08:26:11Z, cpu 88.8 s, peak 250 MiB, overlap 14 ticks; gate 1 exit 0, item 36.6 s, cpu 11.8 s, wall 627 s
- 20261203T083348Z try 1: lever exit 0, 2026-12-03T09:05:12Z to 2026-12-03T09:08:59Z, cpu 88.5 s, peak 246 MiB, overlap 20 ticks; gate 1 exit 0, item 37.9 s, cpu 11.8 s, wall 585 s
- 20261203T092145Z try 1: lever exit 0, 2026-12-03T09:44:00Z to 2026-12-03T09:47:11Z, cpu 79.6 s, peak 250 MiB, overlap 18 ticks; gate 1 exit 0, item 38.0 s, cpu 12.4 s, wall 550 s

Window gates (start, repo, head, item s, item cpu s):
- main 2026-12-03T02:17:58Z octo-feather-gh1411 426697f5 40.8 13.2
- main 2026-12-03T01:28:40Z octo-feather-gh1411 1ca7a780 40.5 10.9
- main 2026-12-03T01:06:31Z octo-feather-gh1406 e84c25c2 31.4 5.7
- main 2026-12-02T08:01:41Z octo-feather-gh1411 b86efb87 34.3 11.4
- main 2026-12-02T07:48:07Z octo-feather-gh1411 7e6e5b76 34.9 10.2
- main 2026-12-02T07:17:41Z octo-feather-gh1411 5b3e51a8 33.8 8.9
- main 2026-12-02T06:48:26Z octo-feather-gh1411 6a88acc6 31.5 8.9
- main 2026-12-02T05:10:53Z octo-feather-gh237 cafce8e4 28.2 6.2
- main 2026-12-02T04:35:20Z octo-feather-gh237 daa55b06 29.2 7.1
- main 2026-12-02T04:17:09Z octo-feather-gh237 013ebc46 31.7 8.9
- main 2026-12-02T04:02:26Z octo-feather-gh1393 9a7abee6 45.3 16.3
- main 2026-12-02T03:22:37Z octo-feather-gh237 bb3e1ef7 37.4 11.0
- main 2026-12-02T02:57:31Z octo-feather-gh275 2868f0df 33.2 7.5
- main 2026-12-02T02:16:51Z octo-feather-gh1274 7c1ef2bc 32.9 7.7
- main 2026-12-02T02:05:12Z octo-feather-gh1406 7c07308e 33.0 9.3
- main 2026-12-01T23:14:59Z octo-feather-gh1393 985bf2fe 30.8 7.9
- main 2026-12-01T19:38:53Z octo-feather-gh1393-1396 5737e2f9 32.5 9.8
- main 2026-12-01T19:28:15Z octo-feather-gh1393-1396 5737e2f9 34.5 10.4
- main 2026-12-01T16:01:37Z octo-feather-gh1393-1395 891ba686 30.1 7.0
- main 2026-12-01T15:52:32Z octo-feather-gh1393-1395 891ba686 30.6 7.2
- main 2026-12-01T15:19:28Z octo-feather-gh1393 bf479e84 29.2 7.1
- main 2026-12-01T14:59:49Z octo-feather-gh1393-1394 55f6e483 29.3 7.2
- main 2026-12-01T14:18:51Z octo-feather-gh1393-1394 e8f98031 33.1 9.3
- main 2026-12-01T14:08:55Z octo-feather-gh1393-1394 e8f98031 33.2 9.0
- main 2026-12-01T12:14:21Z octo-feather-gh237 1127f5ac 30.9 8.2
- main 2026-12-01T11:44:31Z octo-feather-gh237 2bd86564 31.4 8.8
- main 2026-12-01T11:01:07Z octo-feather-gh237 9feba3f9 31.0 8.6
- main 2026-12-01T10:45:37Z octo-feather-gh1384 3211de48 33.1 9.7
- main 2026-12-01T10:36:17Z octo-feather-gh237 4e12bae5 30.8 7.2
- main 2026-12-01T10:02:59Z octo-feather-gh1384-1385 250554e8 33.2 7.0
- control 2026-12-03T08:54:39Z octo-feather-gh1404-1435-proof 6d6ebc96 36.6 11.7
- control 2026-12-03T08:45:00Z octo-feather-gh1404-1435-proof 6d6ebc96 36.8 12.9


### Status (#1435)

- **lane-ci-start: pass on 3 overlapping tries.** `e2e_family = "lane-ci-start"` set in its case.toml.

### Demo (#1435, head ec9ebedf plus the marker, 2026-12-03 09:54Z)

- `tests/parity/lever.py --background lane-ci-start`: marked; parity holds, exit 0, 184 s, started at once while
  #1436's run held the heavy slot (no unproved e2e line, no heavy slot wait).
- `evidence/gh1393/beside.py verdict lane-ci-start`: exit 0, the verdict above.

## Top-up to three (#1436)

Brief: #1436 (parent #1404, director's lane brief of 2026-12-03, item 2). Each family marked proved beside a full gate
on fewer than three overlapping tries, topped up to three under the fixed test above with its minimum of three
(#1433). The test, its window and its pass rule unchanged; beside.py unchanged. Every verdict below is `beside.py
verdict`, pasted as printed (headings one level down); none by hand. One case per run.

### Cases and probes

| family | case run | overlapping tries before | probe |
| --- | --- | --- | --- |
| qc-advisory | qc-advisory | 1 | `/tests/gate/kit/qc_advisory.py` |
| qc-advisory | qc-advisory-loop | 2 | `/tests/gate/kit/qc_advisory.py no_pi` |
| qc-advisory | qc-advisory-shows | 2 | `/tests/gate/kit/qc_advisory.py shows` |
| skills-loaded | skills-loaded | 2 | `/tests/skills-loaded.sh` (the default) |
| template-languages | template-languages | 0 (gh1343: 1 lever run, earlier rule) | `/tests/gate/kit/template_languages.py` |
| install-check | install-check | 0 (gh1343: 1 lever run, earlier rule) | `/tests/gate/kit/install_check.py tracker` |
| qa | qa | 0 (gh1343: 1 lever run, earlier rule) | `/tests/gate/kit/qa_sections.py qa` |

The qc-advisory cases are judged alone (as in #1396). install-check, qa and template-languages are each run through
the case gh1343 ran (evidence/gh1343/e2e-families.md, The family table).

Probes proved before the first full run: each case's gate item run alone (`just test ITEM`) while a sampler walked
every probe-matching process's ancestors to the run's root; every probe above was seen under the root (qc_advisory.py
20 ticks, `no_pi` 18, `shows` 14, skills-loaded.sh 21, template_languages.py 51, `qa_sections.py qa` 84,
`install_check.py tracker` 42). Why not the default probe for the last three:
- tests/qa.sh and tests/install-check.sh exec `python3 tests/gate/kit/qa_sections.py qa` and `.../install_check.py
  tracker`, so no process keeps the .sh in argv (tests/qa.sh: 0 ticks under the root);
- install-check's gate item is tests/user-mise-ic.sh, which runs install-check.sh inside the user-mise fixture.
  Section `tracker` is install-check.sh's only (install-check-box, -browser, -mise, -models run other sections);
- template-languages' items are pytest-native, each running template_languages.py as a command (conftest `case`).
  The suffix match leaves out template_languages_typescript.py.

### Runs

- Box: 8 vCPU, 15 GiB. The heavy slot taken by beside.py itself (lane gh1404), queued while #1435's and gh1428's
  runs held it.
- Proof tree `<worktree>-proof` of gh1404-1436, detached, no proof commit (every case marked at the head):
  - ec9ebedf (gh1404's base) for the runs from 08:26Z to 15:28Z;
  - 31f3e4da (origin/main 9aadb251 merged in, #1431's fix) for template-languages' last run (15:40Z), by the
    director's term (below). Each head got its 2 same-tree alone controls (09:16Z, 09:24Z; 15:40Z, 15:49Z),
    all green.
- Smoke 20261203T082631Z (qc-advisory, `--controls 0 --max-gates 1 --tries 1`): lever exit 0, 448 s, overlap 4
  ticks, peak 264 MiB; gate 1 exit 0, 616 s. It is a kept run.
- `--tries 6` for the short items (-loop, -shows: the gate reaches them 5 to 6 min in); the default 3 for the others.
  Default `--max-gates 12` throughout: a long lever (qa 1306 to 1508 s) spanned 3 gates.
- Load: #1435's `just integrate` (fast tier, on gh1404, 10:20Z to 10:39Z) overlapped run 20261203T101954Z
  (qc-advisory-shows: gate 1 10:32Z to 10:43Z, its two tries 10:32Z to 10:42Z). Both stayed green.
- Leftovers: none of a run's own lever in any kept run (the verdict's rule).

| run | case | lever tries (exit, overlap ticks) | gates (exit) |
| --- | --- | --- | --- |
| 20261203T082631Z | qc-advisory (smoke) | 0, 4 | 0 |
| 20261203T085246Z | qc-advisory | 0, 10 | 0 |
| 20261203T095249Z | qc-advisory-loop | 0, 0; 0, 0; **1**, 0; **1**, 0; **1**, 0; -15 (stopped), 0 | 0; 0; 130 (stopped) |
| 20261203T101954Z | qc-advisory-shows | 0, 0; 0, 7 | 0 |
| 20261203T104510Z | skills-loaded | 0, 19 | 0 |
| 20261203T110549Z | template-languages | 0, 58 | 0; 0 |
| 20261203T113106Z | template-languages | 0, 55 | 0; 0 |
| 20261203T115609Z | template-languages | 0, 57 | **1** (void); 0 |
| 20261203T122125Z | install-check | 0, 11 | 0; 0 |
| 20261203T124959Z | install-check | 0, 8 | 0; 0 |
| 20261203T131516Z | install-check | 0, 5 | 0; 0 |
| 20261203T134019Z | qa | 0, 136 | 0; 0; 0 |
| 20261203T141740Z | qa | 0, 161 | 0; 0; 0 |
| 20261203T145728Z | qa | 0, 104 | 0; 0; 0 |
| 20261203T154006Z | template-languages | 0, 41 | 0; 0 |

### qc-advisory-loop's real red (#1402; stays red)

Tries 3, 4 and 5 of 20261203T095249Z failed parity on the old side only (a00d2e09 test_no_pi[loop], defect none: old
FAIL, new pass). The old test's own time limit: `AssertionError: loop: qc took 122 s (limit 90)` (try 3), 100 s
(try 4), 112 s (try 5), at item cpu 8 to 9 s, the lever at SCHED_IDLE beside gates 1 and 2. The case's own in-test
limit, not a cause outside the lever and the case: no void (supervisor on #1436). The case was stopped at that red
(try 6 and gate 3 ended by SIGTERM). No more loop runs: more tries now would be a rerun to fit.

### template-languages' void gate (director's word on #1436)

20261203T115609Z gate 1 failed one item outside the case: tests/gate/test_gate.py::test_script[tests/results-on-wake.sh].
Every case printed ok, then its cleanup failed: `rm: cannot remove '/tmp/gate.0XCcKQ/tmp.hgaLkR4qeL': Directory not
empty`. That is the results-on-wake.sh cleanup race with the spend-ledger writer (#1428), fixed on main by PR #1431
at 9aadb251, after this proof tree. The flake was seen in a real gate beside the lever; it did not reproduce in
gh1428's ten alone runs. void.txt: gate 1 void, `not void: try 1` (its lever judged: exit 0, 57 ticks). By the
director's term, template-languages' further tries ran on a proof tree at main 9aadb251 or later (31f3e4da, above).

### Effect seen

| family | case | overlapping tries | item s alone (window): median, max (range) | item s beside: median, max | peak memory |
| --- | --- | --- | --- | --- | --- |
| qc-advisory | qc-advisory | 3 | 65.4, 82.9 (53.6 to 82.9) | 63.1, 65.3 | 264 to 268 MiB |
| qc-advisory | qc-advisory-loop | 2 clean, then a red try | 17.7, 24.3 (14.2 to 24.3) | 17.9, 20.1 | 245 to 271 MiB |
| qc-advisory | qc-advisory-shows | 3 | 7.6, 12.9 (6.0 to 12.9) | 7.3, 7.8 | 250 to 256 MiB |
| skills-loaded | skills-loaded | 3 | 23.5, 34.0 (13.7 to 34.0) | 19.6, 22.2 | 252 to 267 MiB |
| template-languages | template-languages | 3 | 80.6, 142.5 (60.7 to 142.5) | 71.5, 88.3 | 554 to 579 MiB (the void run's try: 554) |
| install-check | install-check | 3 | 123.6, 174.6 (76.9 to 174.6) | 129.8, 136.8 | 846 to 850 MiB |
| qa | qa | 3 | 46.9, 70.2 (36.5 to 70.2) | 55.6, 64.5 | 297 to 301 MiB |

### Verdict: `beside.py verdict --main e8f98031 qc-advisory qc-advisory-loop qc-advisory-shows skills-loaded` (exit 1)

#### qc-advisory (family qc-advisory): pass on 3 overlapping tries

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T20:16:47Z, plus 2 same-tree controls; tries with overlap 3; range 53.6 to 82.9 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 65.4, max 82.9 | median 63.1, max 65.3 |
| item cpu s | median 37.8, max 60.7 | median 46.9, max 49.3 |
| gate wall s | median 559.7, max 700.9 | median 573.8, max 609.5 |

Beside tries:
- 20261201T201647Z try 1: lever exit 0, 2026-12-01T20:16:51Z to 2026-12-01T20:23:43Z, cpu 213.8 s, peak 268 MiB, overlap 13 ticks; gate 1 exit 0, item 63.1 s, cpu 46.9 s, wall 574 s
- 20261203T082631Z try 1: lever exit 0, 2026-12-03T08:33:38Z to 2026-12-03T08:41:07Z, cpu 224.7 s, peak 264 MiB, overlap 4 ticks; gate 1 exit 0, item 65.3 s, cpu 49.3 s, wall 609 s
- 20261203T085246Z try 1: lever exit 0, 2026-12-03T09:34:03Z to 2026-12-03T09:40:34Z, cpu 194.4 s, peak 264 MiB, overlap 10 ticks; gate 1 exit 0, item 57.5 s, cpu 41.4 s, wall 546 s

Window gates (start, repo, head, item s, item cpu s):
- main 2026-12-01T14:18:51Z octo-feather-gh1393-1394 e8f98031 70.5 52.8
- main 2026-12-01T14:08:55Z octo-feather-gh1393-1394 e8f98031 65.5 49.4
- main 2026-12-01T10:45:37Z octo-feather-gh1384 3211de48 53.6 35.7
- main 2026-12-01T10:02:59Z octo-feather-gh1384-1385 250554e8 71.8 39.1
- main 2026-12-01T09:47:56Z octo-feather-gh1384-1385 250554e8 63.5 32.1
- main 2026-12-01T04:15:17Z octo-feather-gh1345 ce16bca1 71.9 43.5
- main 2026-12-01T02:39:38Z octo-feather-gh1343 bf19ddd0 82.9 38.8
- main 2026-12-01T01:09:34Z octo-feather-gh842 4fc7f801 80.5 60.7
- main 2026-11-28T21:26:09Z octo-feather-gh1343 dd42edd9 66.1 51.1
- main 2026-11-28T19:46:25Z octo-feather-gh1343 adcc975e 56.1 35.5
- main 2026-11-28T18:21:19Z octo-feather-gh1370 f9fe4bca 78.3 47.9
- main 2026-11-28T17:59:35Z octo-feather-gh1343-1363 97adff38 78.4 36.1
- main 2026-11-28T17:50:00Z octo-feather-gh1343-1363 97adff38 69.7 39.2
- main 2026-11-28T16:36:17Z octo-feather-gh1343-1369 31c7109e 57.9 35.1
- main 2026-11-28T16:27:09Z octo-feather-gh1343-1369 31c7109e 62.4 36.0
- main 2026-11-28T16:18:00Z octo-feather-gh1343-1369 31c7109e 59.9 35.9
- main 2026-11-28T16:08:09Z octo-feather-gh1343-1369 31c7109e 65.1 36.2
- main 2026-11-28T15:58:47Z octo-feather-gh1343-1369 31c7109e 65.3 36.6
- main 2026-11-28T15:50:16Z octo-feather-gh1343-1369 31c7109e 57.1 33.5
- main 2026-11-28T15:40:51Z octo-feather-gh1343-1369 31c7109e 69.4 39.4
- main 2026-11-28T15:31:44Z octo-feather-gh1343-1369 31c7109e 67.1 40.7
- main 2026-11-28T15:21:31Z octo-feather-gh1343-1369 31c7109e 69.3 40.2
- main 2026-11-28T13:20:59Z octo-feather-gh1345 31c4dc0b 66.2 36.7
- main 2026-11-28T12:17:44Z octo-feather-gh1345 5b6e8c91 64.5 34.6
- main 2026-11-28T12:05:36Z octo-feather-gh1343 d9b53f6b 61.5 32.5
- main 2026-11-28T11:54:40Z octo-feather-gh1343 d9b53f6b 74.3 42.2
- main 2026-11-28T11:24:16Z octo-feather-gh1345 7a5fad8d 78.8 47.8
- main 2026-11-28T11:05:00Z octo-feather-gh1345 593fe3df 55.0 30.5
- main 2026-11-28T10:52:27Z octo-feather-gh1337 9c5f4e4d 54.8 31.6
- main 2026-11-28T10:42:50Z octo-feather-gh1349 9bc76384 58.8 35.5
- control 2026-12-03T09:24:52Z octo-feather-gh1404-1436-proof ec9ebedf 60.7 45.8
- control 2026-12-03T09:16:03Z octo-feather-gh1404-1436-proof ec9ebedf 64.3 46.3

#### qc-advisory-loop (family (unmarked)): not proved: a red try (20261203T095249Z try 3: lever exit 1; 20261203T095249Z try 4: lever exit 1; 20261203T095249Z try 5: lever exit 1; 20261203T095249Z try 5: gate 3 exit 130; 20261203T095249Z try 6: lever exit -15; 20261203T095249Z try 6: gate 3 exit 130): runs only with the heavy slot free unless 3 clean overlapping tries pass (#1402); clean overlapping tries 2; 20261203T095249Z try 5: gate 3 holds no time for the item; 20261203T095249Z try 6: no peak memory; 20261203T095249Z try 6: gate 3 holds no time for the item

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T19:58:24Z, plus 2 same-tree controls; tries with overlap 2; range 14.2 to 24.3 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 17.7, max 24.3 | median 17.9, max 20.1 |
| item cpu s | median 10.4, max 16.5 | median 12.8, max 14.2 |
| gate wall s | median 559.7, max 700.9 | median 570.5, max 593.2 |

Beside tries:
- 20261201T195824Z try 1: lever exit 0, 2026-12-01T19:58:28Z to 2026-12-01T20:01:19Z, cpu 75.3 s, peak 254 MiB, overlap 0 ticks; gate 1 exit 0, item 15.7 s, cpu 11.3 s, wall 548 s; no overlap: excluded, no beside measurement
- 20261201T195824Z try 2: lever exit 0, 2026-12-01T20:01:19Z to 2026-12-01T20:04:10Z, cpu 76.7 s, peak 254 MiB, overlap 3 ticks; gate 1 exit 0, item 15.7 s, cpu 11.3 s, wall 548 s
- 20261201T222941Z try 1: lever exit 0, 2026-12-01T22:29:45Z to 2026-12-01T22:32:43Z, cpu 72.7 s, peak 245 MiB, overlap 0 ticks; gate 1 exit 0, item 20.1 s, cpu 14.2 s, wall 593 s; no overlap: excluded, no beside measurement
- 20261201T222941Z try 2: lever exit 0, 2026-12-01T22:32:43Z to 2026-12-01T22:35:32Z, cpu 76.2 s, peak 246 MiB, overlap 2 ticks; gate 1 exit 0, item 20.1 s, cpu 14.2 s, wall 593 s
- 20261203T095249Z try 1: lever exit 0, 2026-12-03T09:53:54Z to 2026-12-03T09:56:38Z, cpu 63.3 s, peak 251 MiB, overlap 0 ticks; gate 1 exit 0, item 20.3 s, cpu 11.4 s, wall 592 s; no overlap: excluded, no beside measurement
- 20261203T095249Z try 2: lever exit 0, 2026-12-03T09:56:38Z to 2026-12-03T09:59:28Z, cpu 69.1 s, peak 251 MiB, overlap 0 ticks; gate 1 exit 0, item 20.3 s, cpu 11.4 s, wall 592 s; no overlap: excluded, no beside measurement
- 20261203T095249Z try 3: lever exit 1, 2026-12-03T09:59:28Z to 2026-12-03T10:05:58Z, cpu 68.8 s, peak 271 MiB, overlap 0 ticks; gate 1 exit 0, item 20.3 s, cpu 11.4 s, wall 592 s; gate 2 exit 0, item 23.1 s, cpu 11.6 s, wall 609 s; no overlap: excluded, no beside measurement
- 20261203T095249Z try 4: lever exit 1, 2026-12-03T10:05:58Z to 2026-12-03T10:10:57Z, cpu 65.2 s, peak 252 MiB, overlap 0 ticks; gate 2 exit 0, item 23.1 s, cpu 11.6 s, wall 609 s; no overlap: excluded, no beside measurement
- 20261203T095249Z try 5: lever exit 1, 2026-12-03T10:10:57Z to 2026-12-03T10:16:31Z, cpu 72.1 s, peak 252 MiB, overlap 0 ticks; gate 2 exit 0, item 23.1 s, cpu 11.6 s, wall 609 s; no overlap: excluded, no beside measurement
- 20261203T095249Z try 6: lever exit -15, 2026-12-03T10:16:31Z to 2026-12-03T10:17:51Z, cpu None s, peak None MiB, overlap 0 ticks; no gate; no overlap: excluded, no beside measurement
- 20261201T203553Z try 1: void: gate 1 red from my own edit of beside.py in the tree under test during the gate, not the lever or the case (director's ruling on #1396); lever exit 0, 2026-12-01T20:35:56Z to 2026-12-01T20:38:48Z, overlap 0 ticks; gate 1 exit 1
- 20261201T203553Z try 2: void: gate 1 red from my own edit of beside.py in the tree under test during the gate, not the lever or the case (director's ruling on #1396); lever exit 0, 2026-12-01T20:38:48Z to 2026-12-01T20:41:19Z, overlap 10 ticks; gate 1 exit 1
- 20261201T211108Z try 1: void: every control and gate red at static checks from my own build of the proof tree: no test reached, nothing measured (director's word on #1396); lever exit 0, 2026-12-01T21:12:04Z to 2026-12-01T21:15:27Z, overlap 0 ticks; gate 1 exit 1; gate 2 exit 1; gate 3 exit 1; gate 4 exit 1; gate 5 exit 1; gate 6 exit 1; gate 7 exit 1; gate 8 exit 1; gate 9 exit 1; gate 10 exit 1; gate 11 exit 1; gate 12 exit 1
- 20261201T211108Z try 2: void: every control and gate red at static checks from my own build of the proof tree: no test reached, nothing measured (director's word on #1396); lever exit 0, 2026-12-01T21:15:27Z to 2026-12-01T21:18:12Z, overlap 0 ticks; gate 1 exit 1; gate 2 exit 1; gate 3 exit 1; gate 4 exit 1; gate 5 exit 1; gate 6 exit 1; gate 7 exit 1; gate 8 exit 1; gate 9 exit 1; gate 10 exit 1; gate 11 exit 1; gate 12 exit 1

Window gates (start, repo, head, item s, item cpu s):
- main 2026-12-01T14:18:51Z octo-feather-gh1393-1394 e8f98031 19.5 14.5
- main 2026-12-01T14:08:55Z octo-feather-gh1393-1394 e8f98031 16.8 12.5
- main 2026-12-01T10:45:37Z octo-feather-gh1384 3211de48 17.2 11.0
- main 2026-12-01T10:02:59Z octo-feather-gh1384-1385 250554e8 18.0 10.3
- main 2026-12-01T09:47:56Z octo-feather-gh1384-1385 250554e8 18.2 8.2
- main 2026-12-01T04:15:17Z octo-feather-gh1345 ce16bca1 21.2 12.0
- main 2026-12-01T02:39:38Z octo-feather-gh1343 bf19ddd0 24.3 11.2
- main 2026-12-01T01:09:34Z octo-feather-gh842 4fc7f801 21.7 16.5
- main 2026-11-28T21:26:09Z octo-feather-gh1343 dd42edd9 16.6 12.4
- main 2026-11-28T19:46:25Z octo-feather-gh1343 adcc975e 15.1 9.5
- main 2026-11-28T18:21:19Z octo-feather-gh1370 f9fe4bca 19.7 12.1
- main 2026-11-28T17:59:35Z octo-feather-gh1343-1363 97adff38 20.2 9.6
- main 2026-11-28T17:50:00Z octo-feather-gh1343-1363 97adff38 17.2 9.9
- main 2026-11-28T16:36:17Z octo-feather-gh1343-1369 31c7109e 15.3 9.5
- main 2026-11-28T16:27:09Z octo-feather-gh1343-1369 31c7109e 16.4 9.2
- main 2026-11-28T16:18:00Z octo-feather-gh1343-1369 31c7109e 15.9 9.8
- main 2026-11-28T16:08:09Z octo-feather-gh1343-1369 31c7109e 18.1 10.2
- main 2026-11-28T15:58:47Z octo-feather-gh1343-1369 31c7109e 17.2 9.6
- main 2026-11-28T15:50:16Z octo-feather-gh1343-1369 31c7109e 15.4 9.3
- main 2026-11-28T15:40:51Z octo-feather-gh1343-1369 31c7109e 20.6 12.1
- main 2026-11-28T15:31:44Z octo-feather-gh1343-1369 31c7109e 18.0 10.5
- main 2026-11-28T15:21:31Z octo-feather-gh1343-1369 31c7109e 18.2 10.8
- main 2026-11-28T13:20:59Z octo-feather-gh1345 31c4dc0b 17.7 9.7
- main 2026-11-28T12:17:44Z octo-feather-gh1345 5b6e8c91 16.2 8.9
- main 2026-11-28T12:05:36Z octo-feather-gh1343 d9b53f6b 17.3 8.7
- main 2026-11-28T11:54:40Z octo-feather-gh1343 d9b53f6b 19.6 11.3
- main 2026-11-28T11:24:16Z octo-feather-gh1345 7a5fad8d 19.7 12.2
- main 2026-11-28T11:05:00Z octo-feather-gh1345 593fe3df 14.2 7.4
- main 2026-11-28T10:52:27Z octo-feather-gh1337 9c5f4e4d 14.7 7.7
- main 2026-11-28T10:42:50Z octo-feather-gh1349 9bc76384 17.8 10.6
- control 2026-12-03T09:24:52Z octo-feather-gh1404-1436-proof ec9ebedf 18.7 13.1
- control 2026-12-03T09:16:03Z octo-feather-gh1404-1436-proof ec9ebedf 15.3 11.1

#### qc-advisory-shows (family qc-advisory): pass on 3 overlapping tries

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T19:14:11Z, plus 2 same-tree controls; tries with overlap 3; range 6.0 to 12.9 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 7.6, max 12.9 | median 7.3, max 7.8 |
| item cpu s | median 4.3, max 8.5 | median 5.1, max 5.8 |
| gate wall s | median 559.7, max 700.9 | median 552.2, max 635.2 |

Beside tries:
- 20261201T191411Z try 1: lever exit 0, 2026-12-01T19:14:15Z to 2026-12-01T19:17:45Z, cpu 87.4 s, peak 253 MiB, overlap 0 ticks; gate 1 exit 0, item 6.8 s, cpu 5.5 s, wall 595 s; no overlap: excluded, no beside measurement
- 20261201T192809Z try 1: lever exit 0, 2026-12-01T19:48:57Z to 2026-12-01T19:52:02Z, cpu 80.2 s, peak 253 MiB, overlap 0 ticks; gate 1 exit 0, item 7.3 s, cpu 5.1 s, wall 552 s; no overlap: excluded, no beside measurement
- 20261201T192809Z try 2: lever exit 0, 2026-12-01T19:52:02Z to 2026-12-01T19:54:23Z, cpu 72.2 s, peak 255 MiB, overlap 0 ticks; gate 1 exit 0, item 7.3 s, cpu 5.1 s, wall 552 s; no overlap: excluded, no beside measurement
- 20261201T192809Z try 3: lever exit 0, 2026-12-01T19:54:23Z to 2026-12-01T19:57:07Z, cpu 69.3 s, peak 251 MiB, overlap 5 ticks; gate 1 exit 0, item 7.3 s, cpu 5.1 s, wall 552 s
- 20261201T202642Z try 1: lever exit 0, 2026-12-01T20:26:46Z to 2026-12-01T20:28:49Z, cpu 63.6 s, peak 256 MiB, overlap 0 ticks; gate 1 exit 0, item 7.8 s, cpu 5.8 s, wall 530 s; no overlap: excluded, no beside measurement
- 20261201T202642Z try 2: lever exit 0, 2026-12-01T20:28:49Z to 2026-12-01T20:31:51Z, cpu 75.5 s, peak 254 MiB, overlap 0 ticks; gate 1 exit 0, item 7.8 s, cpu 5.8 s, wall 530 s; no overlap: excluded, no beside measurement
- 20261201T202642Z try 3: lever exit 0, 2026-12-01T20:31:51Z to 2026-12-01T20:34:23Z, cpu 65.4 s, peak 256 MiB, overlap 8 ticks; gate 1 exit 0, item 7.8 s, cpu 5.8 s, wall 530 s
- 20261203T101954Z try 1: lever exit 0, 2026-12-03T10:32:14Z to 2026-12-03T10:36:57Z, cpu 73.7 s, peak 251 MiB, overlap 0 ticks; gate 1 exit 0, item 7.3 s, cpu 5.1 s, wall 635 s; no overlap: excluded, no beside measurement
- 20261203T101954Z try 2: lever exit 0, 2026-12-03T10:36:58Z to 2026-12-03T10:41:42Z, cpu 84.7 s, peak 250 MiB, overlap 7 ticks; gate 1 exit 0, item 7.3 s, cpu 5.1 s, wall 635 s

Window gates (start, repo, head, item s, item cpu s):
- main 2026-12-01T14:18:51Z octo-feather-gh1393-1394 e8f98031 8.0 5.7
- main 2026-12-01T14:08:55Z octo-feather-gh1393-1394 e8f98031 8.5 6.6
- main 2026-12-01T10:45:37Z octo-feather-gh1384 3211de48 6.4 4.3
- main 2026-12-01T10:02:59Z octo-feather-gh1384-1385 250554e8 8.5 4.2
- main 2026-12-01T09:47:56Z octo-feather-gh1384-1385 250554e8 7.2 3.9
- main 2026-12-01T04:15:17Z octo-feather-gh1345 ce16bca1 8.2 4.9
- main 2026-12-01T02:39:38Z octo-feather-gh1343 bf19ddd0 8.1 4.5
- main 2026-12-01T01:09:34Z octo-feather-gh842 4fc7f801 11.3 8.5
- main 2026-11-28T21:26:09Z octo-feather-gh1343 dd42edd9 9.2 7.2
- main 2026-11-28T19:46:25Z octo-feather-gh1343 adcc975e 6.3 3.9
- main 2026-11-28T18:21:19Z octo-feather-gh1370 f9fe4bca 8.2 5.9
- main 2026-11-28T17:59:35Z octo-feather-gh1343-1363 97adff38 12.9 4.3
- main 2026-11-28T17:50:00Z octo-feather-gh1343-1363 97adff38 8.0 4.8
- main 2026-11-28T16:36:17Z octo-feather-gh1343-1369 31c7109e 7.5 4.0
- main 2026-11-28T16:27:09Z octo-feather-gh1343-1369 31c7109e 7.0 4.2
- main 2026-11-28T16:18:00Z octo-feather-gh1343-1369 31c7109e 7.6 4.1
- main 2026-11-28T16:08:09Z octo-feather-gh1343-1369 31c7109e 6.6 3.9
- main 2026-11-28T15:58:47Z octo-feather-gh1343-1369 31c7109e 7.2 3.9
- main 2026-11-28T15:50:16Z octo-feather-gh1343-1369 31c7109e 7.1 4.1
- main 2026-11-28T15:40:51Z octo-feather-gh1343-1369 31c7109e 7.5 3.8
- main 2026-11-28T15:31:44Z octo-feather-gh1343-1369 31c7109e 8.3 4.9
- main 2026-11-28T15:21:31Z octo-feather-gh1343-1369 31c7109e 8.5 5.1
- main 2026-11-28T13:20:59Z octo-feather-gh1345 31c4dc0b 7.4 4.5
- main 2026-11-28T12:17:44Z octo-feather-gh1345 5b6e8c91 8.3 4.6
- main 2026-11-28T12:05:36Z octo-feather-gh1343 d9b53f6b 7.0 3.6
- main 2026-11-28T11:54:40Z octo-feather-gh1343 d9b53f6b 7.6 4.3
- main 2026-11-28T11:24:16Z octo-feather-gh1345 7a5fad8d 12.3 7.0
- main 2026-11-28T11:05:00Z octo-feather-gh1345 593fe3df 6.0 3.2
- main 2026-11-28T10:52:27Z octo-feather-gh1337 9c5f4e4d 7.4 4.2
- main 2026-11-28T10:42:50Z octo-feather-gh1349 9bc76384 6.5 3.6
- control 2026-12-03T09:24:52Z octo-feather-gh1404-1436-proof ec9ebedf 7.3 5.5
- control 2026-12-03T09:16:03Z octo-feather-gh1404-1436-proof ec9ebedf 8.4 6.3

#### skills-loaded (family skills-loaded): pass on 3 overlapping tries

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T15:37:57Z, plus 2 same-tree controls; tries with overlap 3; range 13.7 to 34.0 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 23.5, max 34.0 | median 19.6, max 22.2 |
| item cpu s | median 17.6, max 30.1 | median 20.9, max 21.1 |
| gate wall s | median 559.7, max 700.9 | median 525.6, max 638.2 |

Beside tries:
- 20261201T153757Z try 1: lever exit 0, 2026-12-01T15:38:00Z to 2026-12-01T15:42:58Z, cpu 147.4 s, peak 252 MiB, overlap 13 ticks; gate 1 exit 0, item 19.6 s, cpu 20.9 s, wall 520 s
- 20261201T155225Z try 1: lever exit 0, 2026-12-01T16:10:57Z to 2026-12-01T16:19:20Z, cpu 137.8 s, peak 267 MiB, overlap 19 ticks; gate 1 exit 0, item 18.6 s, cpu 17.0 s, wall 526 s
- 20261203T104510Z try 1: lever exit 0, 2026-12-03T10:45:14Z to 2026-12-03T10:51:40Z, cpu 180.4 s, peak 257 MiB, overlap 19 ticks; gate 1 exit 0, item 22.2 s, cpu 21.1 s, wall 638 s

Window gates (start, repo, head, item s, item cpu s):
- main 2026-12-01T14:18:51Z octo-feather-gh1393-1394 e8f98031 23.4 21.6
- main 2026-12-01T14:08:55Z octo-feather-gh1393-1394 e8f98031 23.8 23.8
- main 2026-12-01T10:45:37Z octo-feather-gh1384 3211de48 22.5 17.9
- main 2026-12-01T10:02:59Z octo-feather-gh1384-1385 250554e8 21.2 15.3
- main 2026-12-01T09:47:56Z octo-feather-gh1384-1385 250554e8 22.1 15.9
- main 2026-12-01T04:15:17Z octo-feather-gh1345 ce16bca1 23.7 18.1
- main 2026-12-01T02:39:38Z octo-feather-gh1343 bf19ddd0 28.9 16.6
- main 2026-12-01T01:09:34Z octo-feather-gh842 4fc7f801 34.0 30.1
- main 2026-11-28T21:26:09Z octo-feather-gh1343 dd42edd9 19.7 17.9
- main 2026-11-28T19:46:25Z octo-feather-gh1343 adcc975e 23.9 18.5
- main 2026-11-28T18:21:19Z octo-feather-gh1370 f9fe4bca 21.3 20.8
- main 2026-11-28T17:59:35Z octo-feather-gh1343-1363 97adff38 22.4 16.8
- main 2026-11-28T17:50:00Z octo-feather-gh1343-1363 97adff38 21.7 17.7
- main 2026-11-28T16:36:17Z octo-feather-gh1343-1369 31c7109e 20.6 15.5
- main 2026-11-28T16:27:09Z octo-feather-gh1343-1369 31c7109e 25.3 18.0
- main 2026-11-28T16:18:00Z octo-feather-gh1343-1369 31c7109e 25.3 18.9
- main 2026-11-28T16:08:09Z octo-feather-gh1343-1369 31c7109e 27.0 17.5
- main 2026-11-28T15:58:47Z octo-feather-gh1343-1369 31c7109e 20.6 15.4
- main 2026-11-28T15:50:16Z octo-feather-gh1343-1369 31c7109e 24.6 15.7
- main 2026-11-28T15:40:51Z octo-feather-gh1343-1369 31c7109e 26.2 17.4
- main 2026-11-28T15:31:44Z octo-feather-gh1343-1369 31c7109e 20.6 15.4
- main 2026-11-28T15:21:31Z octo-feather-gh1343-1369 31c7109e 22.3 16.3
- main 2026-11-28T13:20:59Z octo-feather-gh1345 31c4dc0b 28.3 20.2
- main 2026-11-28T12:17:44Z octo-feather-gh1345 5b6e8c91 20.7 16.4
- main 2026-11-28T12:05:36Z octo-feather-gh1343 d9b53f6b 25.8 16.6
- main 2026-11-28T11:54:40Z octo-feather-gh1343 d9b53f6b 21.8 17.6
- main 2026-11-28T11:24:16Z octo-feather-gh1345 7a5fad8d 26.0 20.2
- main 2026-11-28T11:05:00Z octo-feather-gh1345 593fe3df 25.2 17.7
- main 2026-11-28T10:52:27Z octo-feather-gh1337 9c5f4e4d 19.3 16.7
- main 2026-11-28T10:42:50Z octo-feather-gh1349 9bc76384 25.4 17.6
- control 2026-12-03T09:24:52Z octo-feather-gh1404-1436-proof ec9ebedf 25.6 20.3
- control 2026-12-03T09:16:03Z octo-feather-gh1404-1436-proof ec9ebedf 13.7 14.5

### Verdict: `beside.py verdict template-languages install-check qa` (default `--main`: origin/main at 9aadb251; exit 0)

#### template-languages (family template-languages): pass on 3 overlapping tries

Window: 30 full green gates on origin/main (9aadb251) before 2026-12-03T11:05:49Z, plus 2 same-tree controls; tries with overlap 3; range 60.7 to 142.5 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 80.6, max 142.5 | median 71.5, max 88.3 |
| item cpu s | median 62.5, max 107.7 | median 62.8, max 75.2 |
| gate wall s | median 578.0, max 790.8 | median 548.7, max 567.5 |

Beside tries:
- 20261203T110549Z try 1: lever exit 0, 2026-12-03T11:05:55Z to 2026-12-03T11:22:25Z, cpu 330.9 s, peak 571 MiB, overlap 58 ticks; gate 1 exit 0, item 66.6 s, cpu 52.9 s, wall 529 s; gate 2 exit 0, item 71.7 s, cpu 60.2 s, wall 546 s
- 20261203T113106Z try 1: lever exit 0, 2026-12-03T11:31:10Z to 2026-12-03T11:42:09Z, cpu 336.6 s, peak 579 MiB, overlap 55 ticks; gate 1 exit 0, item 76.2 s, cpu 65.7 s, wall 562 s; gate 2 exit 0, item 71.3 s, cpu 65.4 s, wall 512 s
- 20261203T154006Z try 1: lever exit 0, 2026-12-03T15:58:13Z to 2026-12-03T16:09:10Z, cpu 322.5 s, peak 570 MiB, overlap 41 ticks; gate 1 exit 0, item 88.3 s, cpu 75.2 s, wall 568 s; gate 2 exit 0, item 68.6 s, cpu 58.8 s, wall 551 s
- 20261203T115609Z try 1: not void (lever judged): lever exit 0, 2026-12-03T11:56:13Z to 2026-12-03T12:06:06Z, overlap 57 ticks; gates void (results-on-wake.sh cleanup race with the spend-ledger writer (#1428), fixed on main by PR #1431 at 9aadb251, after this proof tree (director's word on #1436)): gate 1 exit 1; gate 2 exit 0

Window gates (start, repo, head, item s, item cpu s):
- main 2026-12-03T10:20:04Z octo-feather-gh1428 0a451ae2 82.7 66.0
- main 2026-12-03T03:48:16Z octo-feather-gh1428 fc28d43c 75.4 61.3
- main 2026-12-03T03:12:03Z octo-feather-gh1428 f4fb8aa7 64.2 57.8
- main 2026-12-03T03:01:09Z octo-feather-gh1428-1429 4c2d69ee 84.8 64.1
- main 2026-12-03T02:17:58Z octo-feather-gh1411 426697f5 104.0 68.0
- main 2026-12-03T01:28:40Z octo-feather-gh1411 1ca7a780 83.5 51.0
- main 2026-12-03T01:06:31Z octo-feather-gh1406 e84c25c2 84.3 57.2
- main 2026-12-02T08:01:41Z octo-feather-gh1411 b86efb87 73.8 67.6
- main 2026-12-02T07:48:07Z octo-feather-gh1411 7e6e5b76 74.9 58.3
- main 2026-12-02T07:17:41Z octo-feather-gh1411 5b3e51a8 65.9 49.1
- main 2026-12-02T06:48:26Z octo-feather-gh1411 6a88acc6 76.0 62.2
- main 2026-12-02T05:10:53Z octo-feather-gh237 cafce8e4 60.9 56.2
- main 2026-12-02T04:35:20Z octo-feather-gh237 daa55b06 100.0 84.9
- main 2026-12-02T04:17:09Z octo-feather-gh237 013ebc46 84.9 75.1
- main 2026-12-02T04:02:26Z octo-feather-gh1393 9a7abee6 142.5 107.7
- main 2026-12-02T03:22:37Z octo-feather-gh237 bb3e1ef7 113.8 84.7
- main 2026-12-02T02:57:31Z octo-feather-gh275 2868f0df 87.1 57.3
- main 2026-12-02T02:16:51Z octo-feather-gh1274 7c1ef2bc 77.1 62.2
- main 2026-12-02T02:05:12Z octo-feather-gh1406 7c07308e 81.5 65.6
- main 2026-12-01T23:14:59Z octo-feather-gh1393 985bf2fe 79.8 68.7
- main 2026-12-01T19:38:53Z octo-feather-gh1393-1396 5737e2f9 73.9 66.6
- main 2026-12-01T19:28:15Z octo-feather-gh1393-1396 5737e2f9 81.4 71.4
- main 2026-12-01T16:01:37Z octo-feather-gh1393-1395 891ba686 87.0 59.6
- main 2026-12-01T15:52:32Z octo-feather-gh1393-1395 891ba686 77.2 59.1
- main 2026-12-01T15:19:28Z octo-feather-gh1393 bf479e84 62.0 55.5
- main 2026-12-01T14:59:49Z octo-feather-gh1393-1394 55f6e483 60.7 54.3
- main 2026-12-01T14:18:51Z octo-feather-gh1393-1394 e8f98031 85.4 71.2
- main 2026-12-01T14:08:55Z octo-feather-gh1393-1394 e8f98031 82.8 68.3
- main 2026-12-01T12:14:21Z octo-feather-gh237 1127f5ac 61.3 58.2
- main 2026-12-01T11:44:31Z octo-feather-gh237 2bd86564 71.2 60.9
- control 2026-12-03T15:49:26Z octo-feather-gh1404-1436-proof 31f3e4da 83.6 66.3
- control 2026-12-03T15:40:12Z octo-feather-gh1404-1436-proof 31f3e4da 70.7 62.8

#### install-check (family install-check): pass on 3 overlapping tries

Window: 30 full green gates on origin/main (9aadb251) before 2026-12-03T12:21:25Z, plus 2 same-tree controls; tries with overlap 3; range 76.9 to 174.6 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 123.6, max 174.6 | median 129.8, max 136.8 |
| item cpu s | median 93.1, max 132.0 | median 103.8, max 109.5 |
| gate wall s | median 578.0, max 790.8 | median 596.7, max 638.6 |

Beside tries:
- 20261203T122125Z try 1: lever exit 0, 2026-12-03T12:21:29Z to 2026-12-03T12:36:00Z, cpu 400.9 s, peak 846 MiB, overlap 11 ticks; gate 1 exit 0, item 136.8 s, cpu 108.5 s, wall 639 s; gate 2 exit 0, item 126.4 s, cpu 99.7 s, wall 612 s
- 20261203T124959Z try 1: lever exit 0, 2026-12-03T12:50:03Z to 2026-12-03T13:02:18Z, cpu 355.2 s, peak 848 MiB, overlap 8 ticks; gate 1 exit 0, item 133.8 s, cpu 109.5 s, wall 551 s; gate 2 exit 0, item 127.2 s, cpu 101.7 s, wall 576 s
- 20261203T131516Z try 1: lever exit 0, 2026-12-03T13:15:20Z to 2026-12-03T13:29:09Z, cpu 392.3 s, peak 850 MiB, overlap 5 ticks; gate 1 exit 0, item 120.6 s, cpu 100.9 s, wall 620 s; gate 2 exit 0, item 132.3 s, cpu 105.9 s, wall 581 s

Window gates (start, repo, head, item s, item cpu s):
- main 2026-12-03T10:20:04Z octo-feather-gh1428 0a451ae2 137.8 95.5
- main 2026-12-03T03:48:16Z octo-feather-gh1428 fc28d43c 123.5 106.4
- main 2026-12-03T03:12:03Z octo-feather-gh1428 f4fb8aa7 102.4 88.9
- main 2026-12-03T03:01:09Z octo-feather-gh1428-1429 4c2d69ee 135.5 93.8
- main 2026-12-03T02:17:58Z octo-feather-gh1411 426697f5 174.6 97.1
- main 2026-12-03T01:28:40Z octo-feather-gh1411 1ca7a780 123.9 74.4
- main 2026-12-03T01:06:31Z octo-feather-gh1406 e84c25c2 155.5 72.2
- main 2026-12-02T08:01:41Z octo-feather-gh1411 b86efb87 117.5 102.6
- main 2026-12-02T07:48:07Z octo-feather-gh1411 7e6e5b76 125.3 92.8
- main 2026-12-02T07:17:41Z octo-feather-gh1411 5b3e51a8 99.7 73.4
- main 2026-12-02T06:48:26Z octo-feather-gh1411 6a88acc6 76.9 72.4
- main 2026-12-02T05:10:53Z octo-feather-gh237 cafce8e4 90.1 83.8
- main 2026-12-02T04:35:20Z octo-feather-gh237 daa55b06 154.9 132.0
- main 2026-12-02T04:17:09Z octo-feather-gh237 013ebc46 123.9 107.3
- main 2026-12-02T04:02:26Z octo-feather-gh1393 9a7abee6 115.1 82.7
- main 2026-12-02T03:22:37Z octo-feather-gh237 bb3e1ef7 122.8 88.2
- main 2026-12-02T02:57:31Z octo-feather-gh275 2868f0df 119.2 81.0
- main 2026-12-02T02:16:51Z octo-feather-gh1274 7c1ef2bc 140.4 93.4
- main 2026-12-02T02:05:12Z octo-feather-gh1406 7c07308e 144.2 95.4
- main 2026-12-01T23:14:59Z octo-feather-gh1393 985bf2fe 123.7 105.6
- main 2026-12-01T19:38:53Z octo-feather-gh1393-1396 5737e2f9 138.2 111.4
- main 2026-12-01T19:28:15Z octo-feather-gh1393-1396 5737e2f9 163.2 131.8
- main 2026-12-01T16:01:37Z octo-feather-gh1393-1395 891ba686 126.7 91.4
- main 2026-12-01T15:52:32Z octo-feather-gh1393-1395 891ba686 108.5 86.8
- main 2026-12-01T15:19:28Z octo-feather-gh1393 bf479e84 96.9 86.9
- main 2026-12-01T14:59:49Z octo-feather-gh1393-1394 55f6e483 116.0 97.5
- main 2026-12-01T14:18:51Z octo-feather-gh1393-1394 e8f98031 141.8 112.5
- main 2026-12-01T14:08:55Z octo-feather-gh1393-1394 e8f98031 134.2 112.1
- main 2026-12-01T12:14:21Z octo-feather-gh237 1127f5ac 107.6 93.7
- main 2026-12-01T11:44:31Z octo-feather-gh237 2bd86564 91.5 83.1
- control 2026-12-03T09:24:52Z octo-feather-gh1404-1436-proof ec9ebedf 111.3 92.9
- control 2026-12-03T09:16:03Z octo-feather-gh1404-1436-proof ec9ebedf 100.9 84.8

#### qa (family qa): pass on 3 overlapping tries

Window: 30 full green gates on origin/main (9aadb251) before 2026-12-03T13:40:19Z, plus 2 same-tree controls; tries with overlap 3; range 36.5 to 70.2 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 46.9, max 70.2 | median 55.6, max 64.5 |
| item cpu s | median 33.8, max 48.5 | median 40.1, max 43.4 |
| gate wall s | median 578.0, max 790.8 | median 623.0, max 711.8 |

Beside tries:
- 20261203T134019Z try 1: lever exit 0, 2026-12-03T13:40:24Z to 2026-12-03T14:02:10Z, cpu 647.4 s, peak 297 MiB, overlap 136 ticks; gate 1 exit 0, item 44.5 s, cpu 33.8 s, wall 586 s; gate 2 exit 0, item 46.2 s, cpu 35.9 s, wall 557 s; gate 3 exit 0, item 57.1 s, cpu 41.3 s, wall 596 s
- 20261203T141740Z try 1: lever exit 0, 2026-12-03T14:17:44Z to 2026-12-03T14:42:52Z, cpu 740.3 s, peak 298 MiB, overlap 161 ticks; gate 1 exit 0, item 51.6 s, cpu 38.1 s, wall 625 s; gate 2 exit 0, item 64.5 s, cpu 43.3 s, wall 712 s; gate 3 exit 0, item 61.0 s, cpu 43.4 s, wall 658 s
- 20261203T145728Z try 1: lever exit 0, 2026-12-03T14:57:32Z to 2026-12-03T15:21:11Z, cpu 707.5 s, peak 301 MiB, overlap 104 ticks; gate 1 exit 0, item 59.9 s, cpu 43.3 s, wall 659 s; gate 2 exit 0, item 55.6 s, cpu 40.1 s, wall 623 s; gate 3 exit 0, item 44.9 s, cpu 34.9 s, wall 554 s

Window gates (start, repo, head, item s, item cpu s):
- main 2026-12-03T10:20:04Z octo-feather-gh1428 0a451ae2 50.7 33.1
- main 2026-12-03T03:48:16Z octo-feather-gh1428 fc28d43c 50.5 40.1
- main 2026-12-03T03:12:03Z octo-feather-gh1428 f4fb8aa7 45.9 36.5
- main 2026-12-03T03:01:09Z octo-feather-gh1428-1429 4c2d69ee 55.9 35.0
- main 2026-12-03T02:17:58Z octo-feather-gh1411 426697f5 55.0 38.1
- main 2026-12-03T01:28:40Z octo-feather-gh1411 1ca7a780 49.6 28.1
- main 2026-12-03T01:06:31Z octo-feather-gh1406 e84c25c2 70.2 30.8
- main 2026-12-02T08:01:41Z octo-feather-gh1411 b86efb87 46.9 37.0
- main 2026-12-02T07:48:07Z octo-feather-gh1411 7e6e5b76 48.4 38.1
- main 2026-12-02T07:17:41Z octo-feather-gh1411 5b3e51a8 40.6 27.5
- main 2026-12-02T06:48:26Z octo-feather-gh1411 6a88acc6 36.7 28.2
- main 2026-12-02T05:10:53Z octo-feather-gh237 cafce8e4 39.9 31.8
- main 2026-12-02T04:35:20Z octo-feather-gh237 daa55b06 63.0 48.5
- main 2026-12-02T04:17:09Z octo-feather-gh237 013ebc46 42.3 33.8
- main 2026-12-02T04:02:26Z octo-feather-gh1393 9a7abee6 44.0 29.5
- main 2026-12-02T03:22:37Z octo-feather-gh237 bb3e1ef7 46.2 31.2
- main 2026-12-02T02:57:31Z octo-feather-gh275 2868f0df 46.5 30.7
- main 2026-12-02T02:16:51Z octo-feather-gh1274 7c1ef2bc 53.4 33.9
- main 2026-12-02T02:05:12Z octo-feather-gh1406 7c07308e 49.1 34.5
- main 2026-12-01T23:14:59Z octo-feather-gh1393 985bf2fe 46.2 36.5
- main 2026-12-01T19:38:53Z octo-feather-gh1393-1396 5737e2f9 50.8 39.5
- main 2026-12-01T19:28:15Z octo-feather-gh1393-1396 5737e2f9 55.3 42.0
- main 2026-12-01T16:01:37Z octo-feather-gh1393-1395 891ba686 46.9 34.7
- main 2026-12-01T15:52:32Z octo-feather-gh1393-1395 891ba686 47.7 31.8
- main 2026-12-01T15:19:28Z octo-feather-gh1393 bf479e84 40.6 31.4
- main 2026-12-01T14:59:49Z octo-feather-gh1393-1394 55f6e483 46.3 35.3
- main 2026-12-01T14:18:51Z octo-feather-gh1393-1394 e8f98031 60.9 42.6
- main 2026-12-01T14:08:55Z octo-feather-gh1393-1394 e8f98031 56.2 43.0
- main 2026-12-01T12:14:21Z octo-feather-gh237 1127f5ac 42.9 33.4
- main 2026-12-01T11:44:31Z octo-feather-gh237 2bd86564 38.0 29.1
- control 2026-12-03T09:24:52Z octo-feather-gh1404-1436-proof ec9ebedf 36.5 30.6
- control 2026-12-03T09:16:03Z octo-feather-gh1404-1436-proof ec9ebedf 45.5 31.5

### Status (#1436)

- **qc-advisory, qc-advisory-shows: pass on 3 overlapping tries.** `e2e_family = "qc-advisory"` kept.
- **qc-advisory-loop: not proved**, a real red try (#1402); clean overlapping tries 2. Its `e2e_family` removed
  (supervisor's ruling on #1436: cases judged alone, as node-shim in #1396). Its lever starts it only while no run
  holds the heavy slot (#1399).
- **skills-loaded: pass on 3 overlapping tries.** Marker kept.
- **template-languages, install-check, qa: pass on 3 overlapping tries** under this test (no longer resting on
  gh1343's one lever run). Markers kept: install-check (5 cases), qa (5), template-languages (2).
- Superseded: "Minimum of three (2026-12-03)" above, its pass-to-not-proved list, for all but qc-advisory-loop.

### Demo (#1436, gh1404-1436 at 31f3e4da plus this section, 2026-12-03 16:20Z)

- `beside.py verdict --main e8f98031 qc-advisory qc-advisory-loop qc-advisory-shows skills-loaded`: above, exit 1
  (qc-advisory-loop not proved; the other three pass on 3 overlapping tries).
- `tests/parity/lever.py --background qc-advisory-shows`: marked; parity holds, exit 0, 44 s.
- `scripts/check-parity`: `parity: ok (146 patches)`.
