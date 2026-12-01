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
| qa-history | 10.9, 16.2 | 11.8, 14.2 | 6.8, 13.0 | 8.6, 9.4 | 559.7, 700.9 | 542.6, 613.5 |
| qc-gh-snapshot | 44.7, 64.2 | 37.5, 40.5 | 26.7, 40.4 | 30.0, 32.4 | 559.7, 700.9 | 508.5, 526.6 |

Peak memory per lever run: skills-loaded 252 to 267 MiB, qa-history 279 to 291 MiB, qc-gh-snapshot 371 to 372
MiB.

**skills-loaded and qc-gh-snapshot are out of the window because they ran faster beside:**
- skills-loaded's gate item took 18.6 s beside, against a window of 18.8 to 34.0 s;
- qc-gh-snapshot's took 35.3 s, against 36.9 to 64.2 s.

The fixed test counts below the range as outside it, the same as above it, so `run` refuses both cases from now
on. Every gate beside ran faster than the alone median. While these runs held the heavy slot, no other lane's
gate could run, whereas the window's gates ran on a box shared with other lanes.

### Verdict: skills-loaded (exit 1)

#### skills-loaded (family (unmarked)): not proved beside a full gate: runs only with the heavy slot free: item beside 20261201T155225Z try 1 gate 1: 18.6 s outside the window 18.8 to 34.0 s

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T15:37:57Z, plus 2 same-tree controls; range 18.8 to 34.0 s.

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

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T16:20:14Z, plus 2 same-tree controls; range 8.0 to 16.2 s.

| measure | alone (window): median, max | beside: median, max |
| --- | --- | --- |
| item s | median 10.9, max 16.2 | median 11.8, max 14.2 |
| item cpu s | median 6.8, max 13.0 | median 8.6, max 9.4 |
| gate wall s | median 559.7, max 700.9 | median 542.6, max 613.5 |

Beside tries:
- 20261201T162014Z try 1: lever exit 0, 2026-12-01T16:20:18Z to 2026-12-01T16:22:59Z, cpu 57.0 s, peak 279 MiB, overlap 0 ticks; gate 1 exit 0, item 10.8 s, cpu 8.6 s, wall 497 s
- 20261201T162014Z try 2: lever exit 0, 2026-12-01T16:22:59Z to 2026-12-01T16:25:09Z, cpu 57.9 s, peak 281 MiB, overlap 0 ticks; gate 1 exit 0, item 10.8 s, cpu 8.6 s, wall 497 s
- 20261201T162014Z try 3: lever exit 0, 2026-12-01T16:25:09Z to 2026-12-01T16:27:41Z, cpu 58.9 s, peak 281 MiB, overlap 0 ticks; gate 1 exit 0, item 10.8 s, cpu 8.6 s, wall 497 s
- 20261201T162852Z try 1: lever exit 0, 2026-12-01T16:28:55Z to 2026-12-01T16:31:21Z, cpu 65.3 s, peak 284 MiB, overlap 0 ticks; gate 1 exit 0, item 9.8 s, cpu 7.5 s, wall 543 s
- 20261201T162852Z try 2: lever exit 0, 2026-12-01T16:31:21Z to 2026-12-01T16:34:00Z, cpu 70.0 s, peak 285 MiB, overlap 0 ticks; gate 1 exit 0, item 9.8 s, cpu 7.5 s, wall 543 s
- 20261201T162852Z try 3: lever exit 0, 2026-12-01T16:34:00Z to 2026-12-01T16:36:52Z, cpu 62.5 s, peak 280 MiB, overlap 0 ticks; gate 1 exit 0, item 9.8 s, cpu 7.5 s, wall 543 s
- 20261201T163815Z try 1: lever exit 0, 2026-12-01T16:38:18Z to 2026-12-01T16:40:42Z, cpu 63.1 s, peak 283 MiB, overlap 0 ticks; gate 1 exit 0, item 11.9 s, cpu 8.6 s, wall 525 s
- 20261201T163815Z try 2: lever exit 0, 2026-12-01T16:40:42Z to 2026-12-01T16:43:22Z, cpu 66.8 s, peak 282 MiB, overlap 0 ticks; gate 1 exit 0, item 11.9 s, cpu 8.6 s, wall 525 s
- 20261201T163815Z try 3: lever exit 0, 2026-12-01T16:43:22Z to 2026-12-01T16:45:50Z, cpu 56.8 s, peak 283 MiB, overlap 0 ticks; gate 1 exit 0, item 11.9 s, cpu 8.6 s, wall 525 s
- 20261201T164720Z try 1: lever exit 0, 2026-12-01T16:47:23Z to 2026-12-01T16:50:08Z, cpu 72.0 s, peak 288 MiB, overlap 0 ticks; gate 1 exit 0, item 14.2 s, cpu 6.7 s, wall 554 s
- 20261201T164720Z try 2: lever exit 0, 2026-12-01T16:50:08Z to 2026-12-01T16:52:59Z, cpu 65.5 s, peak 282 MiB, overlap 0 ticks; gate 1 exit 0, item 14.2 s, cpu 6.7 s, wall 554 s
- 20261201T164720Z try 3: lever exit 0, 2026-12-01T16:52:59Z to 2026-12-01T16:55:56Z, cpu 65.9 s, peak 285 MiB, overlap 0 ticks; gate 1 exit 0, item 14.2 s, cpu 6.7 s, wall 554 s
- 20261201T172343Z try 1: lever exit 0, 2026-12-01T17:23:46Z to 2026-12-01T17:26:08Z, cpu 66.5 s, peak 284 MiB, overlap 0 ticks; gate 1 exit 0, item 13.3 s, cpu 9.2 s, wall 524 s
- 20261201T172343Z try 2: lever exit 0, 2026-12-01T17:26:08Z to 2026-12-01T17:28:25Z, cpu 60.1 s, peak 291 MiB, overlap 0 ticks; gate 1 exit 0, item 13.3 s, cpu 9.2 s, wall 524 s
- 20261201T172343Z try 3: lever exit 0, 2026-12-01T17:28:25Z to 2026-12-01T17:31:13Z, cpu 63.5 s, peak 287 MiB, overlap 0 ticks; gate 1 exit 0, item 13.3 s, cpu 9.2 s, wall 524 s
- 20261201T173247Z try 1: lever exit 0, 2026-12-01T17:32:49Z to 2026-12-01T17:35:24Z, cpu 68.4 s, peak 288 MiB, overlap 0 ticks; gate 1 exit 0, item 10.7 s, cpu 8.8 s, wall 530 s
- 20261201T173247Z try 2: lever exit 0, 2026-12-01T17:35:24Z to 2026-12-01T17:37:31Z, cpu 60.4 s, peak 284 MiB, overlap 10 ticks; gate 1 exit 0, item 10.7 s, cpu 8.8 s, wall 530 s
- 20261201T174157Z try 1: lever exit 0, 2026-12-01T17:42:00Z to 2026-12-01T17:45:08Z, cpu 71.7 s, peak 286 MiB, overlap 0 ticks; gate 1 exit 0, item 9.2 s, cpu 7.2 s, wall 597 s
- 20261201T174157Z try 2: lever exit 0, 2026-12-01T17:45:08Z to 2026-12-01T17:47:31Z, cpu 67.4 s, peak 287 MiB, overlap 0 ticks; gate 1 exit 0, item 9.2 s, cpu 7.2 s, wall 597 s
- 20261201T174157Z try 3: lever exit 0, 2026-12-01T17:47:31Z to 2026-12-01T17:50:42Z, cpu 67.8 s, peak 288 MiB, overlap 0 ticks; gate 1 exit 0, item 9.2 s, cpu 7.2 s, wall 597 s
- 20261201T175215Z try 1: lever exit 0, 2026-12-01T17:52:18Z to 2026-12-01T17:55:31Z, cpu 75.4 s, peak 289 MiB, overlap 0 ticks; gate 1 exit 0, item 12.7 s, cpu 9.4 s, wall 613 s
- 20261201T175215Z try 2: lever exit 0, 2026-12-01T17:55:31Z to 2026-12-01T17:58:29Z, cpu 74.1 s, peak 287 MiB, overlap 0 ticks; gate 1 exit 0, item 12.7 s, cpu 9.4 s, wall 613 s
- 20261201T175215Z try 3: lever exit 0, 2026-12-01T17:58:29Z to 2026-12-01T18:01:46Z, cpu 69.9 s, peak 288 MiB, overlap 9 ticks; gate 1 exit 0, item 12.7 s, cpu 9.4 s, wall 613 s
- 20261201T180249Z try 1: lever exit 0, 2026-12-01T18:02:52Z to 2026-12-01T18:05:44Z, cpu 71.2 s, peak 289 MiB, overlap 0 ticks; gate 1 exit 0, item 11.8 s, cpu 8.8 s, wall 560 s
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


### Verdict: qc-gh-snapshot (exit 1)

#### qc-gh-snapshot (family (unmarked)): not proved beside a full gate: runs only with the heavy slot free: item beside 20261201T171447Z try 1 gate 1: 35.3 s outside the window 36.9 to 64.2 s

Window: 30 full green gates on e8f98031 (e8f98031) before 2026-12-01T16:56:52Z, plus 2 same-tree controls; range 36.9 to 64.2 s.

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


### Overlap bound for the two cases not proved

Neither case is proved beside a full gate, so its lever starts it only while no run holds the heavy slot. A full
gate overlaps it only by taking the slot after the case has started, so for at most that case's one lever run.

| case | its lever run alone | its lever run beside a full gate (`--background`) | overlap bound |
| --- | --- | --- | --- |
| skills-loaded | 88 s (`lever.py skills-loaded`, 891ba686, above); 126 s (evidence/gh1343/survey.md) | 298 to 503 s (the two beside tries above) | one lever run: at most 503 s seen |
| qc-gh-snapshot | 55 s (`lever.py qc-gh-snapshot`, 891ba686, above); 90 s (evidence/gh1343/survey.md) | 239 to 264 s (the three beside tries above) | one lever run: at most 264 s seen |

### Status (#1395)

- **qa-history: pass.** `e2e_family = "qa-history"` is set in tests/parity/qa-history/case.toml.
- **skills-loaded: not proved beside a full gate: runs only with the heavy slot free.** Run 20261201T155225Z's gate
  item ran faster beside (18.6 s) than every alone gate in the window. No marker. `beside.py run` refuses it. Runs
  3 to 5 were refused (exit 2) and never ran.
- **qc-gh-snapshot: not proved beside a full gate: runs only with the heavy slot free.** Run 20261201T171447Z's gate
  item ran faster beside (35.3 s) than every alone gate in the window. No marker. `beside.py run` refuses it. Runs
  4 and 5 were refused (exit 2) and never ran.
- `beside.py verdict` prints this class as "not proved beside a full gate: runs only with the heavy slot free"
  (#1399's route). It used to print "not runnable in the background".

### Demo (#1395, head 3ee0e5b6 with gh1393 merged, 2026-12-01 18:2xZ)

- `scripts/check-parity`: exit 0 (`parity: ok (156 patches)`).
- `tests/parity/lever.py --background qa-history`: marked; parity holds, exit 0.
- `tests/parity/lever.py --background skills-loaded`: unmarked, so it waited for the heavy slot (`lever: heavy slot:
  no run holds it: no wait`); parity holds, exit 0.
- `tests/parity/lever.py --background qc-gh-snapshot`: the same route; parity holds, exit 0.
