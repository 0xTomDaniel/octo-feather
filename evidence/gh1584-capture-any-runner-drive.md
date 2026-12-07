# gh1584: verify-octo-feather drive capture-any-runner, run live

Smoke: .agents/skills/verify-octo-feather/ (features/capture-any-runner.md, features/README.md, scripts/verify-octo-feather), run live on this box at cea15ac2 (clean tree), 2026-12-07 13:45Z: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive capture-any-runner`, exit 0, evidence record 20261207T134651Z-eaed4f2e (criterion quality#acceptance-capture-any-runner).

Summary (commands as typed, scratch env elided):

```
PASS route-ok: octo-feather-contract <kit>/tests/fixtures/sh-runner
PASS route-refused: octo-feather-contract <scratch>/no-route
PASS gate: octo-feather-integrate --full 7 w1
PASS gate-qc: just --justfile <kit>/justfile qc docs/specs/demo.status.json 9 acceptance-a
PASS results-unread: octo-feather-integrate --full 7 w2
PASS leftover: octo-feather-integrate --full 7 w3
PASS leftover-qc: just --justfile <kit>/justfile qc docs/specs/demo.status.json 9 acceptance-a
PASS browser: octo-feather-integrate --full 7 w4
PASS browser-qc: just --justfile <kit>/justfile qc docs/specs/demo.status.json 9 acceptance-a
PASS slot-status: octo-feather-slot status
PASS slot-queued: octo-feather-integrate --full 8 w8
PASS slot-holder: octo-feather-integrate --full 7 w7
PASS gate-time: octo-feather-lane report
PASS capture-any-runner
```

Observations, quoted from the cases' output:

```
qc capture: demo#acceptance-a: record 20261207T134533Z-10a0ce54, 1 case(s): tests/tagged.sh passed
PASS acceptance-a: $ sh tests/tagged.sh
  1/1 tagged cases passed in the gate's run at ebc03e792027, not rerun
  evidence complete; decision tagged test assertions; record 20261207T134533Z-10a0ce54
octo-feather-qc: /tmp/qc-capture-hzqcg6ci/results.jsonl line 2: not JSON (Expecting ',' delimiter: line 1 column 21 (char 20)): {"case":"tests/say-"hi".sh","outcome":"passed","seconds":1}; no record written
qc capture: demo#acceptance-a: record 20261207T134609Z-23d585c8, 2 case(s): tests/leaves.sh error, tests/tagged.sh passed
INSUFFICIENT EVIDENCE acceptance-a: $ the gate's run of tests/leaves.sh tests/tagged.sh
  missing: case tests/leaves.sh (tests/leaves.sh) error: left running when it ended, killed by the qc sandbox: 69 sleep 300
qc capture: demo#acceptance-a: record 20261207T134628Z-ed65e2f9, 2 case(s): tests/browser.sh passed, tests/tagged.sh passed
PASS acceptance-a: $ sh tests/browser.sh; sh tests/tagged.sh
  2/2 tagged cases passed in the gate's run at a4759c408e58, not rerun
  holder: gh7 (granted 2026-12-07T13:46:43Z by self vof7:p3, expires 2026-12-07T15:46:43Z)
  run holding it now: pid 2930359 of lane gh7 since 2026-12-07T13:46:43Z, a whole full gate
octo-feather-slot: refused, nothing ran: ... lane gh8 holds no heavy grant; current holder: gh7 (...); lane gh8 queued for the heavy slot, position 1, by self vof8:p3; ...
  gate time: lane 4.561s exit 0, 3 steps, head 656641f28722, started 2026-12-07T13:46:43Z (0m ago)
```

The browser case reached the box's real headless shell at the kit contract's pin (`~/.local/share/octo-feather/ms-playwright/1.64.1`), no `PLAYWRIGHT_BROWSERS_PATH` passed. Scratch box state only: the box's own `heavy.log` gained no line of the drive's lanes (Herdr spaces vof7, vof8).
