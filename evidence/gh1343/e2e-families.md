# E2e families beside a full gate (#1369)

Ticket #1369 rule: under `--background` an e2e parity case skips the heavy slot only when its family was shown to
share nothing with a full gate running the same test (owner ruling 2026-11-28 #1343; director's ruling #1343
issuecomment-7241141982). Supervisor's option (2): the lever is the gate. Under `--background` it refuses an
unmarked e2e case with exit 3 (`lever: refused: e2e family not proved beside a full gate`). A case whose
case.toml names `e2e_family` runs. Rule and mechanism: `tests/parity/lever.py --help`, E2e families.

## Why a single e2e item asks the heavy slot, and what it gets

- **The plugin.** In `tests/gate/heavy_slot.py`, `_counted` treats a run selecting any e2e item as no fast-tier
  run. Such a run calls `_ask`, which runs `octo-feather-slot hold --kind heavy --items N`.
- **The rule it cites** (`octo-feather-slot --help`, The rule; `scripts/slot_queue.py` `take`). A heavy run is a
  gate run selecting more than heavy_items (30, `gate-budget.toml`) items. With N <= 30 the slot answers
  `free: N items, heavy_items 30: no heavy slot needed`, before any grant, lock or nested check.
- **What a lever run selects.** Every lever run selects 1 item (a gate script) or one kit file (14 items at most).
  So the slot never isolated an e2e lever run from a full gate.
- **Checked 2026-11-28, this agent** (lane gh1343, no grant, gh1229 holding):
  - `octo-feather-slot hold --kind heavy --items 1 </dev/null`: free, exit 0.
  - `--items 31`: refused, exit 75.

## How it was run

Head: gh1343-1369 at 31c7109e, the five chosen cases marked uncommitted. Box: 8 vCPU, 15 GiB, load 26 to 30
throughout from other lanes. Heavy slot granted to lane gh1343 until 17:21Z.

The scripts live in `.git/worktrees/octo-feather-gh1343-1369/1369/`. Output: its `run-20261128T152129Z/`.

- `beside.sh`: `just check` back to back. Beside it, one lever at a time:

      systemd-run --user --scope -q -p MemoryAccounting=yes --unit=lever-1369-CASE-PID -- sh -c \
        'tests/parity/lever.py --background "$1"; rc=$?; cat "/sys/fs/cgroup$(cut -d: -f3 /proc/self/cgroup)/memory.peak" >"$2"; exit $rc' \
        _ CASE OUT/CASE.peak

  The cases ran in this order: install-check, qa, qc-creds, template-languages, lane-judge-real-exact-or-proxy,
  slot-follow-up. A sampler wrote every process of the measured tests every 2 s (`sampler.log`).
- `more-gates.sh` chained gates 4 to 9 without a gap until the last lever ended. `sampler2.sh` wrote each test's
  scenario process every 1 s (`sampler2.log`), from 15:47Z.
- `qc-escapes.sh` ran qc-escapes after the others, because qc-creds refused itself.
- `table.py RUN` computed the numbers below.
- `levers.log` "exit" fields are wrong: they hold `$?` of `date`. Results come from each `CASE.lever.log`.
- Gates: 9 full `just check`, 15:21:29Z to 16:45:06Z, every one exit 0 (593 passed, 5 skipped each).
- **Alone and noise.** "Alone" is the item's time in the 12 full green kit gates before the run, 10:42Z to 14:39Z
  (`~/.local/state/octo-feather/check-runs.jsonl`). The noise is their min to max. "Beside" is the item's time in
  each beside gate overlapping the lever.
- **Overlap.** A sampler tick shows the test's own process running both under the gate's tree
  (`octo-feather-gh1343-1369/tests/...`) and under the lever's copy (`.git/octo-feather/parity-kit-*`).

## Resources each test claims (read from the tests, then the beside run)

**install-check** (`tests/user-mise-ic.sh`, `tests/lib/user-mise.sh`)
- Network: its own user, mount and network namespace (`unshare -rmn`), so no shared port.
- State: the fixture HOME is a mktemp dir mounted over HOME; mise's state dir is a mktemp dir per run.
- Herdr: session `fixture` is the testkit's fake herdr, its socket under the fixture HOME.
- systemd: no unit; systemctl and busctl are the testkit stand-in.
- Time limit: USER_MISE_TIMEOUT 1200 s.
- Shared read-only binds: mise installs, uv cache, pnpm store. The box's slots dir is bound only under `--gate`
  (`just check-user-mise`), never as a gate item.

**qa** (`tests/qa.sh`, `qa_sections.py`, `testkit/qa_box.py`)
- State: Scratch HOME, TMPDIR and OCTO_FEATHER_QA_DIR per item; the qa-kit is prepared in GATE_RUN_DIR (pytest's
  basetemp under each run's own TMPDIR /tmp/gate.XXXXXX).
- Herdr: the fake herdr's socket is a file in the scratch config.
- Network: each case runs in the qc sandbox (srt: its own network namespace), so no fixed port.
- systemd: no unit.
- Time limits: `timeout -k 5 240` per run; suites' timeout_s 8 to 60 s.
- Shared, read offline: uv cache and Pythons.

**template-languages** (`test_template_languages.py`, `testkit/template.py`)
- State: Scratch per item; template installs prepared in GATE_RUN_DIR (per run, as above).
- Tools: the real ruff, basedpyright, scc, shellcheck and import-linter.
- Network: claims_gate in the qc sandbox (its own network namespace); no port.
- Herdr and systemd: no session, no unit.
- Time limits: claims_gate's qc runs QC_TEST_RUN_TIMEOUT 90 s and QC_TEST_TIMEOUT 600 s.
- Shared: pnpm store (hard links, read), uv cache read offline.

**qc** (`testkit/qc_box.py`)
- Network: `unshare -cn`, its own user and network namespace.
- State: a throwaway HOME, with a fake "live" Herdr session in it.
- Time limits: QC_TEST_TIMEOUT 600 s, QC_TEST_RUN_TIMEOUT 90 s.

**lane-judge** (`lane_judge.py`)
- State: Scratch; "base" and "judged" prepared in GATE_RUN_DIR; fake gh.
- Sandbox: the real qa sandbox (srt).

**slot-** (`tests/gate/kit/slot.py` at ea1a922e)
- State: a scratch slots dir under the Scratch HOME.
- Time limit: a wall-clock grace inside the test (OCTO_FEATHER_SLOT_GRACE, a few seconds).

Across all of them: no fixed port, no systemd unit name and no real Herdr session; every state dir is per run. The
shared caches are read-only or content-addressed (uv, pnpm, mise installs).

## The family table

Item time is in seconds. "Gates beside" lists each beside gate's number, its exit, and the item's time in it.

| family | case run | shared resources found | lever result | gates beside (n, exit, item s) | item alone: median, noise | overlap seen | peak memory | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| install-check | install-check | none | parity holds, 15:21:29Z to 15:40:39Z | 1 (0, 118.2); 2 (0, 116.1) | 137.7; 122.4 to 172.2 | 15:29:39Z to 15:34:06Z, 84 ticks | 821 MiB | **pass** |
| qa | qa | none | parity holds (6 defects), 15:40:39Z to 16:17:18Z | 2 (0, 44.1); 3 (0, 48.5); 4 (0, 45.0); 5 (0, 53.0); 6 (0, 50.5) | 49.8; 44.4 to 59.5 | 15:50:41Z to 16:10:28Z, 87 ticks | 286 MiB | **pass** |
| template-languages | template-languages | none | parity holds, 16:19:43Z to 16:39:13Z | 7 (0, 45.3); 8 (0, 41.3); 9 (0, 34.2) | 43.0; 39.0 to 52.3 | 16:29:26Z to 16:29:34Z, 6 ticks | 572 MiB | **pass** |
| qc | qc-creds, then qc-escapes | none found | both refused, also alone (below) | 6 (0, 23.1); 7 (0, 20.7) for qc-creds | 23.2; 18.8 to 39.6 | none | 253 MiB, 240 MiB | **stays on the heavy slot** (no green lever run) |
| lane-judge | lane-judge-real-exact-or-proxy | none found | parity FAILS, also alone (below) | 9 (0, 17.6) | 15.2; 11.2 to 18.6 | 16:41:00Z to 16:41:03Z | 237 MiB | **stays on the heavy slot** (no green lever run) |
| slot- | slot-follow-up | in-test time limit (grace) | alone (before the run, no gate) parity holds; beside refused | 9 (0, 0.0) | 0.0 | none | 234 MiB (237 MiB alone) | **not e2e**: the rule does not apply (below) |

Notes:
- Item time beside is within the alone noise for every family, or below its minimum: install-check 116 to 118 s
  against 122 to 172 s, template-languages 34.2 s against 39.0 s. The box is busy from other lanes, so the beside
  gates ran no slower than alone.
- The levers at nice 19 went slowly beside the gates: install-check took 19 min, qa 37 min, template-languages
  19 min.

**qc.**
- qc-creds refused (a): its coverage fact cannot be measured in the qc sandbox (coverage.py SQLITE_CANTOPEN; the
  lever's --help names this limit). This is the case's own defect, not a collision.
- qc-escapes refused (a): the old test at 6af9ea37 now gets "insufficient evidence, nothing run" (exit 2, want 66).
  The qc rule changed after old_at (ADR 0035). Alone, 16:52:21Z to 16:53:04Z: refused the same way.
- Both are stale cases, owed to their re-anchoring (lever --help, Re-anchoring). No qc case ran green, so qc is
  not proved.

**lane-judge.** The old test_real_suite[exact-or-proxy] at a00d2e09 fails clean: `octo-feather-lane verdict`
wants a `Range:` line its fixture lacks. Alone, 16:53:04Z to 16:55:33Z: parity FAILS the same way. A stale case,
not a collision. Not proved.

**slot-.**
- Neither side carries the e2e marker: old `test_slot.py::test_follow_up` at ea1a922e, new
  `test_slot_queue.py::test_follow_up`. The lever does not refuse it. Its runs are fast tier.
- Alone it holds parity (52 s).
- Beside gate 9, at nice 19 the old scenario's follow-up run came after its in-test grace. The slot passed to the
  queued lane: "lane gh7 holds no heavy grant; current holder: gh8".
- This is a wall-clock limit inside a test, beaten by the lowest priority. It is a finding for #1368's background
  runs of non-e2e cases, not for this rule.

**Memory floor.** The heaviest peak is 821 MiB (install-check). A 3 GiB start then leaves about 2.2 GiB, near
three times earlyoom's 0.8 GiB line. The floor stays 3 GiB, and --help names the peaks.

**Marked** (`e2e_family` in case.toml):
- install-check: install-check, -box, -browser, -mise, -models.
- qa: qa, qa-bench, qa-fixture-base, qa-isolation, qa-kit-ref, qa-ran.
- template-languages: template-languages, -typescript.

Left unmarked, so refused under `--background`: the qc and lane-judge families, and the e2e qa-* cases outside the
brief's list.
