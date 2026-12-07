# gh1542 / #1555: Spec Chat replay, read-only

Status: PARTIAL. The full gate on the box's real slot was refused (lane gh1542 queued, position 1, behind gh1541's
735-item run); per the brief the worker stopped there. Sections marked PENDING need that one run.

Kit under test: worktree gh1542-w5 at 4c7478c8 (the lane head 20638af4 plus the slot-refusal repair). Spec Chat:
`git clone https://github.com/0xTomDaniel/spec-chat /tmp/replay1555/repo` at origin/main dcd23ae, its remote then
removed (nothing fetched into, committed to or pushed to 0xTomDaniel/spec-chat or /home/exedev/src/spec-chat).
Scratch layout: `/tmp/replay1555/repo` (main = origin/main), lane worktree `lane` on branch `gh1542`, worker
`w1` (commit 2db22a8: the additions below), `probe` (w1 plus two probe files, condition 2), `smoke` (a copy whose
`check` runs four files).

## What Spec Chat would add (commit w1, 7 files, +48 -2)

qc.toml (top level, after `format = 2`, and at its end):

```toml
tags = 'sh scripts/test-tags > "$OCTO_FEATHER_QC_TAGS"'

[capture]
prefix_env = "SPEC_CHAT_TEST_WRAP"
results_env = "SPEC_CHAT_TEST_RESULTS"

[demo."jev-suggestions#acceptance-pin-clear"]
covers = ["docs/specs/.viz/runtime.js", "skill/review-spec/assets/viz/runtime.js"]
# ... one [demo."<spec>#<anchor>"] covers = [...] per tagged criterion
```

The `covers` entries are needed beside `tags` and `[capture]`: `octo-feather-integrate` refuses a hand-in whose new
tagged criterion has no covered path (`octo-feather-qc --covers`), and a pass without one is insufficient evidence
(quality #acceptance-built-needs-paths). `octo-feather-contract .` (this kit): `./qc.toml: ok (format 2)`.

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

Headers, one line each, Spec Chat's own spec slugs and anchors (all four rows `planned` in their status files):

| file | header | kind |
| --- | --- | --- |
| tests/runtime-pin-marker.mjs | `// Criterion: jev-suggestions#acceptance-pin-clear` | browser, no server |
| tests/runtime-review-index.mjs | `// Criterion: review-index#acceptance-index-find-title` | browser, QA fixture review services |
| tests/review-serve-startup.py | `# Criterion: review-service#acceptance-restart` | python, starts the review server |
| tests/skill-directions.sh | `# Criterion: prompt-first-shaping#acceptance-directions-seed` (line 2) | sh |

`sh scripts/test-tags`:
`{"tests/review-serve-startup.py":["review-service#acceptance-restart"],"tests/skill-directions.sh":["prompt-first-shaping#acceptance-directions-seed"],"tests/runtime-pin-marker.mjs":["jev-suggestions#acceptance-pin-clear"],"tests/runtime-review-index.mjs":["review-index#acceptance-index-find-title"]}`

Spec Chat's AGENTS.md would say how a test declares its criteria (the header line) and point at the hooks.

## Caller environment the capture needs on this box (no Spec Chat or kit change)

```sh
export PLAYWRIGHT_CORE=/home/exedev/.npm/_npx/13ab0715f9f30c2e/node_modules/playwright-core   # 1.64.1
export PLAYWRIGHT_BROWSERS_PATH=/home/exedev/.local/share/octo-feather/ms-playwright/1.64.1   # outside ~/.cache
export OCTO_FEATHER_QC_PATH=/home/exedev/.local/share/mise/installs/node/22.23.3/bin          # node in the sandbox
```

Why each: condition 2 (c) below.

## Condition 2: exercised

(a) and (b): probe `tests/zz-probe.sh` (prints TMPDIR and SPEC_CHAT_TEST_TMP, checks the run dir, writes
`$TMPDIR/probe-written`, leaves `sh -c 'sleep 60' leak "$TMPDIR"` running) and `tests/zz-probe2.sh` (unwrapped,
checks the write reached the runner's real run dir).

Unwrapped, the runner's own behaviour:

```
$ sh scripts/run-tests tests/zz-probe.sh tests/zz-probe2.sh   # unwrapped
probe: TMPDIR=/tmp/spec-chat-tests.Rk4swS SPEC_CHAT_TEST_TMP=/tmp/spec-chat-tests.Rk4swS
probe: run dir visible: yes
probe: write under run dir: ok
probe: mktemp -d gave /tmp/spec-chat-tests.Rk4swS/tmp.OeXD5Y9WZK
probe: left pid 820864 (sh -c sleep 60 leak /tmp/spec-chat-tests.Rk4swS)
ok tests/zz-probe.sh
left running by the test run:
 820864 sh -c sleep 60 leak /tmp/spec-chat-tests.Rk4swS
FAIL tests/zz-probe.sh left processes running
probe2: probe-written in the real run dir: yes
ok tests/zz-probe2.sh
exit 1
```

Wrapped (zz-probe.sh in the capture plan, the prefix the gate sets: `octo-feather-qc --capture-case-in D`):

```
$ SPEC_CHAT_TEST_WRAP="$K/octo-feather-qc --capture-case-in $D" SPEC_CHAT_TEST_RESULTS=$D/results.jsonl \
    sh scripts/run-tests tests/zz-probe.sh tests/zz-probe2.sh
qc sandbox: ok   /tmp is private (nothing the judge writes there outlives the run)
... (24 more proof lines, all ok)
qc sandbox: cleanup: agents started 0 (headless pi 0, Herdr panes 0); leftover processes killed 2, left 0 (the kernel kills those as PID 1 exits); session qc-ed388b416652-1e641f-t stopped and deleted
probe: TMPDIR=/tmp SPEC_CHAT_TEST_TMP=/tmp/spec-chat-tests.kZDB8D
probe: run dir visible: yes            <- the test of $TMPDIR, now /tmp
probe: write under run dir: ok         <- into the sandbox's private /tmp
probe: mktemp -d gave /tmp/tmp.bc0B5yiC7O
probe: left pid 68 (sh -c sleep 60 leak /tmp)
ok tests/zz-probe.sh
probe2: probe-written in the real run dir: no
ok tests/zz-probe2.sh
exit 0
$ cat $D/results.jsonl
{"case":"tests/zz-probe.sh","outcome":"passed","seconds":3}
{"case":"tests/zz-probe2.sh","outcome":"passed","seconds":0}
note: {"ran": true, "exit": 0, "wrote": [], "sandbox": {"killed": ["68 sh -c sleep 60 leak /tmp", "72 sleep 60"], "left_after_kill": 0, ...}}
```

and, run again with an added check: `probe: SPEC_CHAT_TEST_TMP dir visible: no`.

- (a) NO. A wrapped case does not write under the runner's exported run dir. The qc sandbox sets `TMPDIR=/tmp`
  (scripts/octo-feather-qc-sandbox step 6, `jenv` TMPDIR="/tmp"), its own private tmpfs, and the run dir
  (`/tmp/spec-chat-tests.*`) is not bound back (QC_KEEP binds only the worktree, git dir, kit, state, HOME and PATH
  dirs), so `$SPEC_CHAT_TEST_TMP` does not exist inside. The case's temp files land in the sandbox's /tmp and die with
  it. Tests still pass (pin-marker, review-index and review-serve-startup did, below): each test makes its own temp.
- (b) NO. A process a wrapped case leaves is killed by the sandbox's own cleanup (its PID namespace) before the runner
  checks, and named in the case's capture note (`killed`); `tests/leftover-processes` finds nothing, and the file
  passes (`ok`, results `passed`). The leak is recorded, not failed. (Its command line names `/tmp`, not the run dir,
  as (a) says.) Unclaimed files run unwrapped and keep the runner's check.
- What would close them (not done here: each changes the sandbox policy, docs/adr/0022, or the capture rule,
  quality #qc-capture, both the owner's or a spec call): (a) the sandbox making the case's TMPDIR path, empty, on its
  private /tmp and keeping TMPDIR at it (writes still discarded); (b) `--capture-case-in` returning non-zero when the
  sandbox killed a leftover process of the case (the runner then fails the file, as its own rule says), or
  `--capture-store` naming it in the record.

(c) Browser tests (17 files read `PLAYWRIGHT_CORE`): through the capture, in order of the failures met:

```
$ SPEC_CHAT_TEST_WRAP=... sh scripts/run-tests tests/zz-probe.sh tests/runtime-pin-marker.mjs tests/review-serve-startup.py tests/runtime-review-index.mjs
mise ERROR No version is set for shim: node
FAIL tests/runtime-pin-marker.mjs
ok tests/review-serve-startup.py
mise ERROR No version is set for shim: node
FAIL tests/runtime-review-index.mjs
```

1. `node` is mise's shim; Spec Chat has no mise.toml, and the sandbox's mise is offline with no system fallback
   (step 6b), so the shim resolves nothing. Fix: `OCTO_FEATHER_QC_PATH=<node bin dir>` (an existing kit input), or
   Spec Chat pins node in a mise.toml (then the sandbox judges it as the worktree's tool).

```
$ OCTO_FEATHER_QC_PATH=.../node/22.23.3/bin PLAYWRIGHT_CORE=... SPEC_CHAT_TEST_WRAP=... sh scripts/run-tests tests/runtime-pin-marker.mjs
browserType.launch: Executable doesn't exist at /home/exedev/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell
FAIL tests/runtime-pin-marker.mjs
```

2. Playwright's default browser folder is under `~/.cache`, which the sandbox masks. Fix: point
   `PLAYWRIGHT_BROWSERS_PATH` at the box's folder outside it, the one `just install-check` names for browser demos
   (`~/.local/share/octo-feather/ms-playwright/1.64.1`, same Playwright as the PLAYWRIGHT_CORE used).

```
$ PLAYWRIGHT_BROWSERS_PATH=~/.local/share/octo-feather/ms-playwright/1.64.1 OCTO_FEATHER_QC_PATH=... PLAYWRIGHT_CORE=... \
    SPEC_CHAT_TEST_WRAP=... sh scripts/run-tests tests/runtime-pin-marker.mjs tests/runtime-review-index.mjs
qc sandbox: cleanup: agents started 0 ...; leftover processes killed 0, left 0 ...
runtime pin marker tests passed
ok tests/runtime-pin-marker.mjs
qc sandbox: cleanup: agents started 0 ...; leftover processes killed 0, left 0 ...
ok runtime review index
ok tests/runtime-review-index.mjs
real 1m8.162s
{"case":"tests/runtime-pin-marker.mjs","outcome":"passed","seconds":34}
{"case":"tests/runtime-review-index.mjs","outcome":"passed","seconds":34}
```

3. With both, they run, find their browser (PLAYWRIGHT_CORE under `~/.npm` is readable there) and pass, the
   review-index one with its QA fixture services on loopback inside the sandbox's network namespace. Cost: about 1.5x
   unwrapped (pin-marker 34 s wrapped against 22 s in the smoke gate's line, under load ~23).
   Kit gap, named not fixed: `capture_case` passes no `browser=` to `sandboxed`, so a tagged browser test gets no
   PLAYWRIGHT_BROWSERS_PATH from qc.toml `[browser] playwright` as a browser demo does; the caller's env stands in.

## Smoke (the pipeline, before the one full run)

A copy whose `check` runs four files, with a scratch box state (lane record gh1542, this lane's supervisor) and the
caller env above; `octo-feather-integrate --full` with three claims, then `octo-feather-qc` (pi stubbed to exit 2,
so the advisory is unavailable, nothing else changes):

```
$ OCTO_FEATHER_QC_CLAIMS="jev-suggestions#acceptance-pin-clear review-service#acceptance-restart prompt-first-shaping#acceptance-directions-seed" \
    octo-feather-integrate --full 1542 w1s
octo-feather-qc: covers: each of 4 criteria a test carries at the worktree has a covered path in qc.toml
tier: full (forced (--full); no fast recipe in this repo: its one gate is the full tier; pilot: no full pass recorded on gh1542)
heavy slot: held: the heavy slot for lane gh1542, run pid 901288 of lane gh1542 since 2026-12-07T08:20:53Z, a whole full gate (granted at once: the heavy slot free, queue empty)
ok tests/runtime-pin-marker.mjs
ok tests/review-serve-startup.py
ok tests/skill-directions.sh
ok tests/design-set.py
qc capture: jev-suggestions#acceptance-pin-clear: record 20261207T082129Z-f30b7d50, 1 case(s): tests/runtime-pin-marker.mjs passed
qc capture: review-service#acceptance-restart: record 20261207T082129Z-5a27e210, 1 case(s): tests/review-serve-startup.py passed
qc capture: prompt-first-shaping#acceptance-directions-seed: record 20261207T082131Z-f34dfc7e, 1 case(s): tests/skill-directions.sh passed
recorded: full pass of f199e0089724 (refs/notes/octo-feather-gate)
integrated=1 branch=gh1542 head=f199e0089724 tier=full
exit 0 (44 s)

$ octo-feather-qc docs/specs/jev-suggestions.status.json 1 acceptance-pin-clear
qc: tagged test jev-suggestions#acceptance-pin-clear: judged from the gate's record 20261207T082129Z-f30b7d50 at f199e0089724, not rerun
PASS acceptance-pin-clear: $ node tests/runtime-pin-marker.mjs
  1/1 tagged cases passed in the gate's run at f199e0089724, not rerun
  evidence complete; decision tagged test assertions; record 20261207T082129Z-f30b7d50
qc: 1/1 passed at f199e0089724; head now d3cd8d007282
```

and its gate-time line read by `octo-feather-lane report` (scratch lane record, PR stand-in 943 replayed from the
testkit tape as tests/gate/kit/gate_any_runner.py does; /tmp/replay1555/report.py):

```
  gate time: lane 32.835s exit 0, 4 steps, head 6f48fa199bd1, started 2026-12-07T08:20:53Z (1m ago)
  slowest: tests/runtime-pin-marker.mjs 22s, tests/review-serve-startup.py 5s, tests/skill-directions.sh 3s, tests/design-set.py 2s
```

## The full gate on the box's real slot: PENDING

Preconditions held (`free -m`: 10887 MB available; `df -h /tmp`: 11G free). Run once, 08:53:42Z:

```
$ OCTO_FEATHER_QC_CLAIMS="jev-suggestions#acceptance-pin-clear review-service#acceptance-restart prompt-first-shaping#acceptance-directions-seed review-index#acceptance-index-find-title" \
    octo-feather-integrate --full 1542 w1
octo-feather-qc: covers: each of 4 criteria a test carries at the worktree has a covered path in qc.toml
tier: full (forced (--full); no fast recipe in this repo: its one gate is the full tier; pilot: no full pass recorded on gh1542)
octo-feather-slot: refused, nothing ran: this heavy run is a whole full gate (octo-feather-gate full), and lane gh1542 holds no heavy grant; current holder: gh1541 (granted 2026-12-07T08:51:31Z by queue, expires 2026-12-07T10:51:31Z); lane gh1542 queued for the heavy slot, position 1, by self wBJ:pB; the slot passes to it as the queue rule says (octo-feather-slot --help) and its supervisor is told then
told wBJ:p2
octo-feather-integrate: gh1542 reset to dcd23ae4b96c
refused: no heavy slot, nothing ran: just check, the full tier (...), integrating w1: octo-feather-slot: refused, nothing ran: ...
exit 75
```

Still owed from that run: `octo-feather-slot status` during it naming gh1542 the holder; its wall time and peak /tmp
(sampler /tmp/replay1555/sample.sh); the qc demo on its record; the report's gate time; lane #56 below confirmed.

## What lane #56 can then do

With the kit's #1542 capture on main, #56's Done-when items map as:
- header form, `tags` the contract accepts, a full gate capturing each tagged case once and qc judging from it: the
  additions above (plus AGENTS.md text), shown on real criteria, one python and one browser.
- `just check` and CI unchanged when the two variables are unset (the hooks add nothing then).
Still blocking or open for #56: the caller env for browser tests in the sandbox (node on its PATH, a browser folder
outside ~/.cache), which belongs in the factory's box set-up or the kit's capture (gap above), not in Spec Chat; and
(a)/(b) above, which Spec Chat's own rules expect and the capture changes for claimed files.
