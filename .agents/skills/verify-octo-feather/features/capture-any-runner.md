# capture-any-runner

Criteria:

- [quality#acceptance-capture-any-runner](../../../../docs/specs/quality.spec.html#acceptance-capture-any-runner)
- [quality#acceptance-capture-route-refused](../../../../docs/specs/quality.spec.html#acceptance-capture-route-refused)
- [quality#acceptance-capture-results-unread](../../../../docs/specs/quality.spec.html#acceptance-capture-results-unread)
- [quality#acceptance-capture-leftover-error](../../../../docs/specs/quality.spec.html#acceptance-capture-leftover-error)
- [quality#acceptance-capture-browser-any-runner](../../../../docs/specs/quality.spec.html#acceptance-capture-browser-any-runner)
- [quality#acceptance-gate-slot-any-runner](../../../../docs/specs/quality.spec.html#acceptance-gate-slot-any-runner)
- [quality#acceptance-gate-time-any-runner](../../../../docs/specs/quality.spec.html#acceptance-gate-time-any-runner)

Drive criterion: `quality#acceptance-capture-any-runner`

## Sub-features

- `route` the contract check (`octo-feather-contract`): the plain-sh fixture's contract, its `[capture]` route declared, ok; the same contract with `tags` and no `[capture]` refused naming the missing route.
- `gate` a lane's full gate through `octo-feather-integrate --full`, told the claim `demo#acceptance-a`, on a target whose runner the kit ships no plugin for: one record of the tagged case, run once in the qc sandbox; then `just qc` on that head judging PASS from that record, nothing rerun.
- `results-unread` the runner writing a results line the kit cannot read: the gate red naming that line, no record, the lane reset.
- `leftover` a tagged case leaving a process running: the record naming the case error and the process; `just qc` giving insufficient evidence naming both, no judge.
- `browser` a contract stating its captured tests drive a headless browser: the case reaching the contract's pinned headless shell in the qc sandbox, no browser path passed by the caller, its screenshot in the record; `just qc` judging PASS from it.
- `slot` two lanes' full gates on one heavy slot: `octo-feather-slot status` naming the running lane the holder, a whole full gate; the other lane's gate refused, none of its tests run, saying it is queued and its place.
- `gate-time` `octo-feather-lane report` showing that gate's wall time, exit and head for the lane.

## How to get to it (user POV)

- A target's maintainer names the runner's two hooks in `qc.toml` (`[capture] prefix_env, results_env`, and `browser` when its captured tests drive a headless browser; keys: `schemas/qc.v2.schema.json`) beside its `tags` collector, and checks it with `octo-feather-contract`. A supervisor then runs the lane's final full gate with the lane's claims (`OCTO_FEATHER_QC_CLAIMS=<spec>#<anchor>... octo-feather-integrate --full <ticket> <ref>...`, which runs `octo-feather-gate full`: its `--help`, full, owns the capture, the heavy slot and the gate-time line), then `just qc docs/specs/<slug>.status.json <PR> <id>...` on that head. The director reads the slot with `octo-feather-slot status` and the gate time with `octo-feather-lane report`.

## Driving it with verify-octo-feather

Preconditions:

- `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.
- Unprivileged nested user namespaces (`unshare -rm`): the qc sandbox needs them. The browser case needs the contract's pinned headless shell on the box (`${XDG_DATA_HOME:-~/.local/share}/octo-feather/ms-playwright/<[browser] playwright>`, which `just install-check` checks); without it that case is reported `UNREACHABLE browser` naming the path (`run --unreachable-exit 77` exits 77).

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive capture-any-runner`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/capture-any-runner/`.

Every world is a scratch target from the kit's `tests/fixtures/sh-runner` (its own `scripts/run-tests` with hooks `FX_TEST_WRAP` and `FX_TEST_RESULTS`, `scripts/test-tags`, `tests/tagged.sh` tagged `demo#acceptance-a`, untagged `tests/plain.sh`) with the demo spec and its status file, lane worktree `gh7` (`laneN`) and worker branches; scratch box state (`XDG_STATE_HOME` under `$VERIFY_OCTO_FEATHER_RUN_DIR/scratch/capture-any-runner/<world>/state`: slots, lane records, gate-time lines, evidence store, qc reports); a stand-in `herdr` first on PATH recording its calls, with the checkout's `herdr-say` (the qc sandbox's own session server is the real `herdr`, `OCTO_FEATHER_QC_HERDR`); the stub classifier on `just qc`'s qc sandbox PATH. Each integrate runs `env -C <repo> octo-feather-integrate --full 7 <worker>` with `OCTO_FEATHER_QC_CLAIMS=demo#acceptance-a`; each qc `env -C <lane> just --justfile <kit>/justfile qc docs/specs/demo.status.json 9 acceptance-a`.

- **Route** (`route-ok`, `route-refused`). Run `octo-feather-contract <kit>/tests/fixtures/sh-runner`: exit 0, ok. Run it on a scratch copy of that `qc.toml` without its `[capture]` table: exit 1, `qc.toml: tags needs [capture]: missing; ...`.
- **Gate** (`gate`, `gate-qc`). Integrate worker `w1` (a file). Observe exit 0; `qc capture: demo#acceptance-a: record <id>, 1 case(s): tests/tagged.sh passed`; `ok tests/plain.sh`; the lane's store holding that one record at the lane head, its `test.capture.json` naming `tests/tagged.sh` passed with the qc sandbox's proof and gate command `just check`, its `test.output` holding `RAN-tagged` once, `home writable: no` and `runner hooks: .`. Then qc: exit 0, `PASS acceptance-a`, `... in the gate's run at <head12>, not rerun`, `evidence complete; decision tagged test assertions; record <the gate's id>`, the store still that one record.
- **Results unread** (`results-unread`). Integrate `w2`, adding `tests/say-"hi".sh` (the runner writes its quote unescaped). Observe exit 2; a line naming `results.jsonl line 2: not JSON`, holding `{"case":"tests/say-"hi".sh","outcome":"passed"` and ending `; no record written`; `red: just check, the full tier ...`; no record; the lane head unchanged.
- **Leftover** (`leftover`, `leftover-qc`). Integrate `w3`, adding tagged `tests/leaves.sh` (leaves `sleep 300`). Observe exit 0; `qc capture: ... 2 case(s): tests/leaves.sh error, tests/tagged.sh passed`, the case's why `left running when it ended, killed by the qc sandbox: <pid> sleep 300`. Then qc: exit 2, `INSUFFICIENT EVIDENCE acceptance-a` naming `case tests/leaves.sh (tests/leaves.sh) error: left running when it ended` and ` sleep 300`; no fallback judge in its report; no new record.
- **Browser** (`browser`, `browser-qc`). Integrate `w4`: its `qc.toml` adds `browser = true` under `[capture]` and the kit's `[browser]` pin, its `tests/browser.sh` (tagged) screenshots `tests/page.html` with the headless shell under `PLAYWRIGHT_BROWSERS_PATH`; the integrate runs under `env -u PLAYWRIGHT_BROWSERS_PATH -u OCTO_FEATHER_QC_PATH`. Observe exit 0; `2 case(s): tests/browser.sh passed, tests/tagged.sh passed`; the browser case's proof line `browser: PLAYWRIGHT_BROWSERS_PATH=<the box's pin folder> read-only, headless shell ...`; its first screenshot a PNG. Then qc: exit 0, PASS from that record.
- **Slot** (`slot-holder`, `slot-status`, `slot-queued`). One world, lanes gh7 and gh8 (records supervised from `vof7:p1`, `vof8:p1`), `tests/hold.sh` waiting for a go file; the queue's grace 1 s and bound 3 s. Start gh7's integrate (`w7`) as its implementer (`HERDR_WORKSPACE_ID=vof7`); once its tests run, `octo-feather-slot status` shows `holder: gh7 (granted ... by self vof7:p3` and `run holding it now: pid <n> of lane gh7 since <t>, a whole full gate`; gh8's integrate (`w8`) exits 75, prints no `RAN-`, its `refused: no heavy slot` line saying `lane gh8 holds no heavy grant; current holder: gh7 ` and `lane gh8 queued for the heavy slot, position 1, by self vof8:p3`, lane gh8 unchanged. Go: gh7's ends exit 0, `heavy slot: held: the heavy slot for lane gh7`, `RAN-hold`, `integrated=1 branch=gh7`; the scratch queue's detached settle checks ended; the scratch slot log naming gh7 granted, gh8 queued, then the slot passed to gh8, and names `self vof7:p3`, and the box's own `heavy.log` gained no `vof` line.
- **Gate time** (`gate-time`). gh7's record names PR 7 of `o/r`; the kit's fake gh (`tests/fixtures/lane-report/gh`) serves it from a scratch snapshot whose commits hold gh7's head. Run `octo-feather-lane report`. Observe gh7's `check-runs.jsonl` line (head gh7's, exit 0, tier full, runner `octo-feather-gate full`, steps the three tests) shown as `  gate time: lane <total_s>s exit 0, 3 steps, head <head12>, started <start> ...` under `lane gh7`.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged; scratch records, slots and lane records stay in the scratch state.

## Gotchas

- The browser case uses the box's real headless shell at the kit contract's pin, never a planted one: the kit test `tests/gate/kit/capture_any_runner.py` plants one; this drive reports `UNREACHABLE browser` instead.
- gh8 queued, the scratch slot passes to it a grace after gh7's run and passes it over at the bound; the drive waits (30 s at most) for those detached `octo-feather-slot settle` checks to end before the slot-holder check, which fails if any is left.
- The stand-in Herdr lists no agent, so the report's `running:` line says Herdr unread; the gate-time case judges only the lane's gate time line. The stand-in's record (`herdr-said` in the run's scratch) holds the slot's notices to `vof8:p1`: queued, then granted a grace after gh7's run.
- Run inside a qc sandbox, each gate's capture starts a nested qc sandbox, which must pass its proof, as for one-execution.
