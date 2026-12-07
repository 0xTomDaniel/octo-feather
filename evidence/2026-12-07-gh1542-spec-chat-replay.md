# gh1542 / #1555: Spec Chat replay, read-only

Status: DONE. Run 1 on the box's real slot was red on one file (a kit defect, fixed in da016f21, and a Spec Chat pin);
run 2, the one rerun, passed all 90 files in the capture, and `octo-feather-qc` judged the claimed criteria from its
records, not rerun.

Kit under test: worktree gh1542-w7: b854f747 (#1580, the lane's final capture behaviour), 97be1129 (qc.toml covers)
and da016f21 (the fix run 1 found, below); run 2 also had 953feb73 and 19f31512 (two kit tests' CPU, no command
changed). Spec Chat: `git clone https://github.com/0xTomDaniel/spec-chat
/tmp/replay1555b/repo` at origin/main dcd23ae, its remote then removed (nothing fetched into, committed to or pushed
to 0xTomDaniel/spec-chat or ~/src/spec-chat). Scratch layout under /tmp/replay1555b: `repo` (main), lane worktree
`lane` on branch `gh1542`, worker `w1` (the additions below); `smoke` (a second clone: the smoke and the scratch
examples, its own lane `smoke-lane`, scratch state `smoke-state`).

## What Spec Chat would add (branch w1: 4672ec8 + 059a882)

qc.toml (after `format = 2`, and at its end):

```toml
# The tagged test files (`Criterion: <spec>#<anchor>` header lines, AGENTS.md Tests as proof), listed by
# scripts/test-tags, running none; the kit's QC names the file to write.
tags = 'sh scripts/test-tags > "$OCTO_FEATHER_QC_TAGS"'

# The two hooks of scripts/run-tests (its header) under the names it reads: the kit's full gate runs each claimed
# tagged file through the prefix and reads every file's outcome from the results file.
[capture]
prefix_env = "SPEC_CHAT_TEST_WRAP"
results_env = "SPEC_CHAT_TEST_RESULTS"
# The browser tests drive Playwright's headless Chromium shell at the [browser] pin, which the capture gives them.
browser = true

# The headless browser the browser tests drive: Playwright's Chromium shell at this release (PLAYWRIGHT_CORE's).
[browser]
playwright = "1.64.1"

# The code each tagged criterion's test covers (a tagged criterion's pass needs its covered paths).
[demo."jev-suggestions#acceptance-pin-clear"]
covers = ["docs/specs/.viz/runtime.js", "skill/review-spec/assets/viz/runtime.js"]

[demo."review-service#acceptance-restart"]
covers = ["skill/review-spec/assets/review-serve.py"]

[demo."prompt-first-shaping#acceptance-directions-seed"]
covers = ["skill/shape-spec"]

[demo."review-index#acceptance-index-find-title"]
covers = ["skill/review-spec/assets"]
```

The `covers` entries are needed: `octo-feather-integrate` refuses a hand-in whose new tagged criterion has no covered
path (`octo-feather-qc --covers`), and a pass without one is insufficient evidence (quality
#acceptance-built-needs-paths). `octo-feather-contract .`: `./qc.toml: ok (format 2)`.

mise.toml (new): the qc sandbox resolves tools only from the worktree's own pins (mise offline, no system fallback),
so node (every .mjs test) and just (tests/install-spec-chat.py runs `just --dry-run check`) are pinned:

```toml
[tools]
node = "22.23.3"
just = "1.21.0"
```

scripts/run-tests (no kit name; the results line is written after the leftover check, so a file that leaves a
process is `failed` in the results too):

```diff
+# Two hooks for a caller that records each file's run: SPEC_CHAT_TEST_WRAP, set and not empty, goes before each file's
+# command, then the file's path as one word; SPEC_CHAT_TEST_RESULTS names a file this appends one JSON line to per
+# file run: {"case": <path>, "outcome": "passed"|"failed", "seconds": <whole seconds>}, failed also when it left a process.
@@
-  if $run; then echo "ok $f"; else fail "$f"; fi
-  sh tests/leftover-processes || fail "$f" "left processes running"
+  w=""; [ -z "${SPEC_CHAT_TEST_WRAP:-}" ] || w="$SPEC_CHAT_TEST_WRAP $f"
+  t0=$(date +%s); o=passed
+  if $w $run; then echo "ok $f"; else o=failed; fail "$f"; fi
+  sh tests/leftover-processes || { o=failed; fail "$f" "left processes running"; }
+  [ -z "${SPEC_CHAT_TEST_RESULTS:-}" ] \
+    || printf '{"case":"%s","outcome":"%s","seconds":%s}\n' "$f" "$o" "$(($(date +%s) - t0))" >>"$SPEC_CHAT_TEST_RESULTS"
```

scripts/test-tags (new, the `tags` collector, runs no test):

```sh
#!/bin/sh
# Usage: scripts/test-tags   (from the repo root)
# Lists the tagged test files, running none: one JSON object {path: ["<spec>#<anchor>", ...]} on stdout, from each
# tests/*.py, tests/*.sh, tests/*.mjs header line `# Criterion: <spec>#<anchor>` (`// Criterion: ...` in .mjs), one
# line per criterion the file proves.
set -u
printf '{'; sep=''
for f in tests/*.py tests/*.sh tests/*.mjs; do
  ids=$(sed -n 's,^\(#\|//\) Criterion: \([^ ]*\)$,"\2",p' "$f" | paste -sd, -)
  [ -z "$ids" ] || { printf '%s"%s":[%s]' "$sep" "$f" "$ids"; sep=','; }
done
printf '}\n'
```

The `Criterion:` header: one line per criterion, after any shebang, Spec Chat's own spec slugs and anchors:

| file | header | kind |
| --- | --- | --- |
| tests/runtime-pin-marker.mjs | `// Criterion: jev-suggestions#acceptance-pin-clear` | browser, no server |
| tests/runtime-review-index.mjs | `// Criterion: review-index#acceptance-index-find-title` | browser, QA fixture review services |
| tests/review-serve-startup.py | `# Criterion: review-service#acceptance-restart` | python, starts the review server |
| tests/skill-directions.sh | `# Criterion: prompt-first-shaping#acceptance-directions-seed` (line 2) | sh |

Replay only (condition (a)), not a Spec Chat addition: a scratch criterion `review-service#acceptance-replay-whole-suite`
(a paragraph in review-service.spec.html, its status row planned, an `adds` call in review-service.calls.jsonl so
`octo-feather-spec-status check` is ok, `[demo] covers = ["scripts/run-tests", "skill", "docs/specs/.viz"]`), and
its header on every one of the 90 test files, so the whole suite runs in the capture.
`sh scripts/test-tags`: 90 files, 94 tags.

Spec Chat's AGENTS.md would say how a test declares its criteria (the header line) and point at the hooks. The only
caller variable is Spec Chat's own `PLAYWRIGHT_CORE` (its AGENTS.md: install playwright-core once per box and point
`PLAYWRIGHT_CORE` at it), here `~/.npm/_npx/13ab0715f9f30c2e/node_modules/playwright-core` (1.64.1). No
`PLAYWRIGHT_BROWSERS_PATH`, `OCTO_FEATHER_QC_PATH` or `PATH` was passed by the caller in any run below.

## Smoke (the pipeline, before the full run)

`smoke` clone, scratch `XDG_STATE_HOME`, `check` running four files (two browser):

```
$ OCTO_FEATHER_QC_CLAIMS="review-service#acceptance-replay-whole-suite jev-suggestions#acceptance-pin-clear review-index#acceptance-index-find-title review-service#acceptance-restart prompt-first-shaping#acceptance-directions-seed" \
    octo-feather-integrate --full 1542 w1s
heavy slot: held: the heavy slot for lane gh1542, ..., a whole full gate (granted at once: the heavy slot free, queue empty)
runtime pin marker tests passed
ok tests/runtime-pin-marker.mjs
ok runtime review index
ok tests/runtime-review-index.mjs
ok tests/review-serve-startup.py
ok tests/skill-directions.sh
qc capture: jev-suggestions#acceptance-pin-clear: record 20261207T095508Z-0578821d, 1 case(s): tests/runtime-pin-marker.mjs passed
qc capture: review-index#acceptance-index-find-title: record 20261207T095508Z-2a5fe1f1, 1 case(s): tests/runtime-review-index.mjs passed
...
integrated=1 branch=gh1542 head=3395d1b8d959 tier=full
exit 0 (57 s)
```

Browser tests reach the browser from the contract alone (node from mise.toml). pin-marker's sandbox killed one
process, `8 herdr --session qc-3395d1b8d959-13cbfa-t server`, listed as `session_server`, so not the case's: passed.

## Condition 2

### (a) the private /tmp per case: the whole suite (run 1, below) and a two-file shared-state example

Run 1 captured all 90 files, each in its own qc sandbox (its proof: `/tmp is private (nothing the judge writes
there outlives the run)`): 89 passed, among them all 17 browser files; the one failure, tests/install-spec-chat.py,
was not a shared-state failure (a kit defect and a missing pin, below). Run 2: 90 of 90 passed, each in its own
private /tmp, so no Spec Chat test depends on another file's leftovers in the run dir.

A target whose cases share run-dir state: scratch branch w2, `check` runs two files tagged
`review-service#acceptance-replay-share`: zz-share-a.sh writes `$SPEC_CHAT_TEST_TMP/share-note`, zz-share-b.sh reads it.

```
$ just check   # plain
share-a: wrote /tmp/spec-chat-tests.lx6n9P/share-note
ok tests/zz-share-a.sh
from zz-share-a
ok tests/zz-share-b.sh
exit 0
$ OCTO_FEATHER_QC_CLAIMS=review-service#acceptance-replay-share octo-feather-integrate --full 1542 w2
tests/zz-share-a.sh: 5: cannot create /tmp/spec-chat-tests.9SzJ22/share-note: Directory nonexistent
FAIL tests/zz-share-a.sh
cat: /tmp/spec-chat-tests.9SzJ22/share-note: No such file or directory
FAIL tests/zz-share-b.sh
qc capture: review-service#acceptance-replay-share: record 20261207T095614Z-d2c0312b, 2 case(s): tests/zz-share-a.sh failed, tests/zz-share-b.sh failed
octo-feather-integrate: gh1542 reset to 3395d1b8d959
red: just check, the full tier (...), failed after integrating w2
exit 2
```

The same through `$TMPDIR` (w2b): the writer passes into its own private /tmp, the reader misses it:

```
share-a: wrote /tmp/share-note
ok tests/zz-share-a.sh
cat: /tmp/share-note: No such file or directory
FAIL tests/zz-share-b.sh
qc capture: review-service#acceptance-replay-share: record 20261207T095636Z-04cf3bd4, 2 case(s): tests/zz-share-a.sh passed, tests/zz-share-b.sh failed
red: ... failed after integrating w2b
exit 2
```

So such a target's full gate goes red on the reading file, named, never a silent pass (quality #qc-capture: not
supported, stated limit).

### (b) a file that leaves a process: insufficient evidence naming it

Scratch branch w3: tests/zz-leak.sh, tagged `review-service#acceptance-replay-leak`, starts
`python3 -m http.server 0 --bind 127.0.0.1 --directory "$TMPDIR"` and never stops it (as Spec Chat's server tests
start servers on the run dir).

```
$ just check   # plain: Spec Chat's own check fails it
ok tests/zz-leak.sh
left running by the test run:
2818382 python3 -m http.server 0 --bind 127.0.0.1 --directory /tmp/spec-chat-tests.xGvdoW
FAIL tests/zz-leak.sh left processes running
$ OCTO_FEATHER_QC_CLAIMS=review-service#acceptance-replay-leak octo-feather-integrate --full 1542 w3
leak: left http.server pid 68
ok tests/zz-leak.sh
qc capture: review-service#acceptance-replay-leak: record 20261207T095645Z-d39c0539, 1 case(s): tests/zz-leak.sh error
integrated=1 branch=gh1542 head=2bf17207f632 tier=full
$ octo-feather-qc docs/specs/review-service.status.json 1556 acceptance-replay-leak   # pi stubbed: none called
qc: tagged test review-service#acceptance-replay-leak: judged from the gate's record 20261207T095645Z-d39c0539 at 2bf17207f632, not rerun
INSUFFICIENT EVIDENCE acceptance-replay-leak: $ the gate's run of tests/zz-leak.sh
  missing: case tests/zz-leak.sh (tests/zz-leak.sh) error: left running when it ended, killed by the qc sandbox: 68 python3 -m http.server 0 --bind 127.0.0.1 --directory /tmp
  evidence incomplete; decision tagged test assertions; record 20261207T095645Z-d39c0539
exit 2
```

### (c) the browser tests through the contract only

No `PLAYWRIGHT_BROWSERS_PATH`, `OCTO_FEATHER_QC_PATH` or `PATH` passed. Runs 1 and 2: all 17 files that read
`PLAYWRIGHT_CORE` passed in the capture (`ok tests/<file>` each, record c3acb732 `passed`); the browser came from
`[capture] browser = true` + `[browser] playwright = "1.64.1"`, node from mise.toml.

## Run 1: the full gate on the box's real slot (09:59:14Z, red, a kit defect found)

Preconditions: `free -m` available 12492 MB; `df -h /tmp` 11G free. The first ask (09:58:33Z) was refused, gh1527
holding (exit 75, queued position 1); the slot passed to gh1542 at 09:58:38Z and the run started then.

```
$ OCTO_FEATHER_QC_CLAIMS="review-service#acceptance-replay-whole-suite jev-suggestions#acceptance-pin-clear review-index#acceptance-index-find-title review-service#acceptance-restart prompt-first-shaping#acceptance-directions-seed" \
    octo-feather-integrate --full 1542 w1
octo-feather-qc: covers: each of 5 criteria a test carries at the worktree has a covered path in qc.toml
heavy slot: held: the heavy slot for lane gh1542, run pid 2884277 of lane gh1542 since 2026-12-07T09:59:14Z, a whole full gate
ok tests/design-set.py
FAIL tests/install-spec-chat.py
... (88 more ok)
qc capture: review-service#acceptance-replay-whole-suite: record 20261207T102805Z-c3acb732, 90 case(s): ... tests/install-spec-chat.py failed, (89 passed)
qc capture: jev-suggestions#acceptance-pin-clear: record 20261207T102806Z-5860c121, 1 case(s): tests/runtime-pin-marker.mjs passed
qc capture: review-index#acceptance-index-find-title: record 20261207T102806Z-fcec272e, 1 case(s): tests/runtime-review-index.mjs passed
qc capture: review-service#acceptance-restart: record 20261207T102807Z-f806c3dc, 1 case(s): tests/review-serve-startup.py passed
qc capture: prompt-first-shaping#acceptance-directions-seed: record 20261207T102807Z-484e563a, 1 case(s): tests/skill-directions.sh passed
octo-feather-integrate: gh1542 reset to dcd23ae4b96c
red: just check, the full tier (...), failed after integrating w1
exit 2   wall 28:57 (integrate), gate line 1729.248 s
```

During it:

```
--- 10:00:15 $ octo-feather-slot status
heavy (1 slot(s), over heavy_items 30 items; gate runs over heavy_items items, timing):
  holder: gh1542 (granted 2026-12-07T09:58:38Z by queue, expires 2026-12-07T11:58:38Z)
  run holding it now: pid 2884277 of lane gh1542 since 2026-12-07T09:59:14Z, a whole full gate
  queue: none
```

Peak /tmp (10 s samples): on disk, run dirs 4 KB and the gate's capture dir 800 KB; each case's private /tmp is a
tmpfs, peak Shmem 878 MB (one sandbox at a time); MemAvailable never below 8373 MB. Slowest cases:
qa-fixture-review-state.py 228 s, review-spec-scripts.sh 202 s, install-spec-chat.py 149 s, review-host.py 91 s.
Leftovers: only two sandboxes' own Herdr session servers were killed, both listed `session_server`: no case error.

The failure, two of install-spec-chat.py's 56 tests:
1. `test_ci_runs_the_full_suite_alone...`: `just --dry-run check` -> `mise ERROR No version is set for shim: just`.
   Spec Chat side: the sandbox resolves only the worktree's pins; mise.toml now pins just (059a882).
2. `test_run_tests_runs_each_file_and_fails_on_failure_or_leak` (Spec Chat's runner self-test): every inner file
   `FAIL`. The case inherited `SPEC_CHAT_TEST_WRAP`/`SPEC_CHAT_TEST_RESULTS` from the gate, so the inner
   `scripts/run-tests` wrapped its scratch files in `octo-feather-qc --capture-case-in /tmp/qc-capture-...`, a dir
   out of sight in the sandbox's private /tmp. Kit defect: the hooks are the runner's, never a case's (the kit's own
   pytest runner already strips them from nested runs, tests/gate/conftest.py). Fix da016f21: `capture_case_in`
   drops the contract's prefix_env and results_env before the case's command; test capture_any_runner any_runner
   red first (`runner hooks: FX_TEST_WRAP FX_TEST_RESULTS`), green after.

Proof of both, scratch state, `check` running install-spec-chat.py alone at w1 + 059a882 with the fix: the runner
self-test passed and `just` resolved; the one remaining failure asserted `just --dry-run check` prints
`sh scripts/run-tests`, which only the scratch `check` edit changed (`Ran 56 tests`, `FAILED (failures=1)`, that
test only).

Lane report on run 1's gate-time line (scratch lane record, PR stand-in 943 from the testkit tape, as
tests/gate/kit/gate_any_runner.py does; /tmp/replay1555b/report.py):

```
  gate time: lane 1729.248s exit 1, 90 steps, head 6f48fa199bd1, started 2026-12-07T09:59:14Z (1h6m ago)
```

## Run 2: the one rerun after the fix (12:23:39Z, green)

Attempts at 10:36:02Z and 11:33:22Z were refused (exit 75, nothing ran, the lane queued); the slot passed to gh1542 at
12:23:18Z. Preconditions: `free -m` available 12602 MB; `df -h /tmp` 12G free. Same command as run 1, lane at
dcd23ae, w1 at 059a882 (the just pin added).

```
octo-feather-qc: covers: each of 5 criteria a test carries at the worktree has a covered path in qc.toml
tier: full (forced (--full); no fast recipe in this repo: its one gate is the full tier; pilot: no full pass recorded on gh1542)
heavy slot: held: the heavy slot for lane gh1542, run pid 1262578 of lane gh1542 since 2026-12-07T12:23:39Z, a whole full gate
ok tests/design-set.py
ok tests/install-spec-chat.py
... (88 more ok, 90 of 90)
qc capture: review-service#acceptance-replay-whole-suite: record 20261207T125601Z-1e4f3bde, 90 case(s): (each) passed
qc capture: jev-suggestions#acceptance-pin-clear: record 20261207T125601Z-9f26004d, 1 case(s): tests/runtime-pin-marker.mjs passed
qc capture: review-index#acceptance-index-find-title: record 20261207T125601Z-390dce5d, 1 case(s): tests/runtime-review-index.mjs passed
qc capture: review-service#acceptance-restart: record 20261207T125602Z-145c2fea, 1 case(s): tests/review-serve-startup.py passed
qc capture: prompt-first-shaping#acceptance-directions-seed: record 20261207T125603Z-d46895c8, 1 case(s): tests/skill-directions.sh passed
recorded: full pass of 98dde9e22a05 (refs/notes/octo-feather-gate)
integrated=1 branch=gh1542 head=98dde9e22a05 tier=full
exit 0   wall 32:28.56 (integrate), gate line 1940.543 s
```

During it:

```
--- 12:24:19 $ octo-feather-slot status
heavy (1 slot(s), over heavy_items 30 items; gate runs over heavy_items items, timing):
  holder: gh1542 (granted 2026-12-07T12:23:18Z by queue, expires 2026-12-07T14:23:18Z)
  run holding it now: pid 1262578 of lane gh1542 since 2026-12-07T12:23:39Z, a whole full gate
  queue: 1. gh1566 (queued 2026-12-07T12:04:52Z by w2:p27)
```

Record 1e4f3bde: gate exit 0, 90 cases passed. The one process a sandbox killed was its own Herdr session server
(tests/runtime-thread-model.mjs, listed `session_server`): no case error. All 17 browser files ok.
Peak /tmp (10 s samples, /tmp/replay1555b/sample.sh): on disk, run dirs 4 KB and the gate's capture dir 796 KB; the
cases' private /tmp is tmpfs, peak Shmem 1387 MB; MemAvailable never below 7327 MB. (The df figure of /tmp's
filesystem moved 1.2 GB over the run, other lanes' work included.) Slowest: qa-fixture-review-state.py 300 s,
review-spec-scripts.sh 192 s, install-spec-chat.py 137 s, review-host.py 93 s, runtime-mockup-settle.mjs 68 s.
Captured wall about 2x Spec Chat's ~16 minutes plain (each case its own sandbox, its pre-run proof and cleanup).

The demo: `octo-feather-qc` at the lane head, from the gate's records (pi stubbed to exit 2 so no model is called; the
advisory is then unavailable, nothing else changes):

```
$ octo-feather-qc docs/specs/review-service.status.json docs/specs/jev-suggestions.status.json docs/specs/review-index.status.json docs/specs/prompt-first-shaping.status.json 1556 acceptance-replay-whole-suite acceptance-restart acceptance-pin-clear acceptance-index-find-title acceptance-directions-seed
qc: tagged test review-service#acceptance-replay-whole-suite: judged from the gate's record 20261207T125601Z-1e4f3bde at 98dde9e22a05, not rerun
qc: tagged test review-service#acceptance-restart: judged from the gate's record 20261207T125602Z-145c2fea at 98dde9e22a05, not rerun
qc: tagged test jev-suggestions#acceptance-pin-clear: judged from the gate's record 20261207T125601Z-9f26004d at 98dde9e22a05, not rerun
qc: tagged test review-index#acceptance-index-find-title: judged from the gate's record 20261207T125601Z-390dce5d at 98dde9e22a05, not rerun
qc: tagged test prompt-first-shaping#acceptance-directions-seed: judged from the gate's record 20261207T125603Z-d46895c8 at 98dde9e22a05, not rerun
PASS acceptance-replay-whole-suite: $ python3 tests/design-set.py; python3 tests/install-spec-chat.py; ... (all 90 files)
  90/90 tagged cases passed in the gate's run at 98dde9e22a05, not rerun
  evidence complete; decision tagged test assertions; record 20261207T125601Z-1e4f3bde
PASS acceptance-restart: $ python3 tests/review-serve-startup.py
  1/1 tagged cases passed in the gate's run at 98dde9e22a05, not rerun
  evidence complete; decision tagged test assertions; record 20261207T125602Z-145c2fea
qc: 2/2 passed at 98dde9e22a05; head now 5b2129a16377
PASS acceptance-pin-clear: $ node tests/runtime-pin-marker.mjs
  1/1 tagged cases passed in the gate's run at 98dde9e22a05, not rerun
  evidence complete; decision tagged test assertions; record 20261207T125601Z-9f26004d
PASS acceptance-index-find-title: $ node tests/runtime-review-index.mjs
  1/1 tagged cases passed in the gate's run at 98dde9e22a05, not rerun
  evidence complete; decision tagged test assertions; record 20261207T125601Z-390dce5d
PASS acceptance-directions-seed: $ sh tests/skill-directions.sh
  1/1 tagged cases passed in the gate's run at 98dde9e22a05, not rerun
  evidence complete; decision tagged test assertions; record 20261207T125603Z-d46895c8
exit 0
```

(each PASS also printed `advisory model judgment unavailable (...) (pi exit 2); the result stands as decided`.) Its
status commit in the scratch lane: 5b2129a `qc: built acceptance-replay-whole-suite acceptance-restart
acceptance-pin-clear acceptance-index-find-title acceptance-directions-seed (judged 98dde9e22a05)`.

Lane report on run 2's gate-time line (as for run 1):

```
$ octo-feather-lane report   (scratch state, lane gh1542, PR stand-in 943)
  gate time: lane 1940.543s exit 0, 90 steps, head 6f48fa199bd1, started 2026-12-07T12:23:39Z (33m ago)
  slowest: tests/qa-fixture-review-state.py 300s, tests/review-spec-scripts.sh 192s, tests/install-spec-chat.py 137s, tests/review-host.py 93s, tests/runtime-mockup-settle.mjs 68s
```

## Scratch kept

/tmp/replay1555b keeps only: report.py (the lane report on a gate-time line), sample.sh (the /tmp and slot sampler),
cpu_tree.py (the per-process CPU sample used for 953feb73), qc-demo.txt (the demo's full output) and run2-line.json
(run 2's gate-time line). Everything else there (the Spec Chat clones, worktrees, scratch state) was removed.

## What lane #56 can then do

With #1542 on main (capture, b854f747's leftover and browser rules, da016f21), #56's items map as:
- header form, `tags` the contract accepts, a full gate capturing each tagged case once and qc judging from it: the
  additions above (plus AGENTS.md text), shown on real criteria, python, sh and browser.
- browser tests: from the contract alone, no box env but Spec Chat's own `PLAYWRIGHT_CORE`.
- the whole suite through the capture: 90 of 90 in run 2, about 32 minutes on this box, so tagging every file is
  possible; tagging only the files that prove a criterion leaves the others unwrapped, outside the sandbox.
- a leaking tagged file: insufficient evidence naming the process, as Spec Chat's own check would fail it.
- `just check` and CI unchanged when the two variables are unset (the hooks add nothing then).
Still for #56: mise.toml with the node and just pins; a test
that reads another file's leftovers in the shared run dir is not supported (none in the suite: run 1, 89 of 89
non-defect files passed; run 2, 90 of 90). Blocking: #1542 not yet on main (gh1542-w6 refused by main's covers check, fixed in
97be1129).
