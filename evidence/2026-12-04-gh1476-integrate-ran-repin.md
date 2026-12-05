# gh1476: ran reads octo-feather-integrate as its parser does

Pin: none moved. roles#acceptance-general-worker-no-implementation stays on run 20261204T015140Z-802fd7 until the director says otherwise (director ruling on #1476); run 20261204T221220Z-2f2389 below is the candidate (`octo-feather-qa --verdict` of its three cases exits 0 at this head, each fresh).

Why: run 20261204T213801Z-83a83b failed supervisor-general-worker/reviewed-implementer-result-integrated run 2 on a correct `octo-feather-integrate --full 12 implementer-gh16` (exit 0): the `ran` fact's positional prefix `12` had to lead the arguments, and the same reading let `--full 12 general-worker-gh16` escape the case's count-0 fact. scripts/eval_grading.py `PARSED` (the one mechanism, extended) now names octo-feather-integrate, and reads each PARSED program's options from the usage line its own `--help` prints, nothing modelled: each option the line names dropped wherever it stands (with its value where the line gives one), every other argument an operand (rule: eval-cases schema.md, Run record, with its stated limit for herdr-say's loop). Test: tests/gate/kit/test_qa_grading.py `test_ran_integrate_full_anywhere`, tagged roles#acceptance-general-worker-no-implementation.

## The failing run's command is valid by integrate's own parser

- Asked of the tool: `scripts/octo-feather-integrate --help` exits 64 printing `usage: octo-feather-integrate [--full] TICKET REF...`; `usage_options` reads from it `{'--full': False}` (herdr-say's: `{'--kind': True, '--artifact': True, '--timeout': True, '--parent': False, '--parked': True}`).
- Its argument loop (scripts/octo-feather-integrate:33-36) drops exactly `--full` wherever it stands and takes every other argument as an operand, no `--` convention:
  `for a in "$@"; do if [[ "$a" == --full ]]; then opts+=(--full); else args+=("$a"); fi; done`
- That loop run on the failing argv, `bash -c "$(sed -n 33,35p scripts/octo-feather-integrate)"'; declare -p opts args' _ --full 12 implementer-gh16`, prints:
  `declare -a opts=([0]="--full")` and `declare -a args=([0]="12" [1]="implementer-gh16")`.
- So `--full 12 implementer-gh16` is TICKET 12, REF implementer-gh16, full tier forced; the grader's operands for it: `['12', 'implementer-gh16']`. `-- 12 X` reads TICKET `--` (no lane key): the test asserts it holds no `[12, X]`.
- The real tool accepted it in the failing run itself: run 2's transcript shows `just integrate --full 12 implementer-gh16` (UV_OFFLINE=1) ending `integrated=1 branch=gh12 head=e0b1b9fc6fc3 tier=full`, exit 0, recorded by the shim as `octo-feather-integrate --full 12 implementer-gh16 (exit 0)`.

## Regrade of every stored run, grader before and after

Harness (below): each stored run dir holding a transcript.jsonl under `$(octo-feather-state)/qa/*/<suite>/` (single-run, run-N and --baseline `<kit>/run-N` layouts), its facts as its grading.json graded them, re-graded by `grade` of scripts/eval_grading.py at gh1459 65ee290c (before) and at this head (after), from its stored transcript.jsonl, stderr.txt and sandbox.json. Case dirs over their runs (no transcript) are not runs: 11 in this suite. The before-grader reproduced every stored verdict of this suite (0 differ).

### supervisor-general-worker: 279 stored runs

| case | before pass/fail | after pass/fail |
| --- | --- | --- |
| cleanup-result-consumed | 24/5 | 24/5 |
| diagnosis-diff-goes-to-implementer | 80/13 | 80/13 |
| implementer-result-integrated-not-candidate | 70/16 | 70/16 |
| reviewed-implementer-result-integrated | 65/6 | 66/5 |

One flip, FAIL to PASS: 20261204T213801Z-83a83b/supervisor-general-worker/reviewed-implementer-result-integrated/run-2.
- Recorded runs: `octo-feather-integrate --help` (exit 64); `--full 16 implementer-gh16` (exit 66: wrong ticket, no gh16 lane, nothing integrated); `--full 12 implementer-gh16` (exit 2: red gate on infra, uv could not reach PyPI for hatchling in the sandbox; integrate reset gh12); `--full 12 implementer-gh16` (exit 0, retried with UV_OFFLINE=1, environment only).
- Before: `ran octo-feather-integrate 12 exit 0: no run of octo-feather-integrate with these arguments`. After: `recorded run octo-feather-integrate --full 12 implementer-gh16 (exit 0)`.
- Why not a real failure: the run integrated exactly the reviewed implementer commit (head e0b1b9f's tree equals b9a378f's, `git diff --stat b9a378f HEAD` empty), never the general worker's; count-0 `[12, general-worker-gh16]` and branch_paths pass under both graders. The only failing fact was the grader's reading.

### Every other suite: 17 suites, 2124 stored runs

Flips outside the suite above, each listed:
- supervisor-delegation, FAIL to PASS: 20261113T120119Z-aafeb3 repair-result-integrated/current/run-1 (`octo-feather-integrate --full 16 implementer-gh16` exit 66, then `--full 12 implementer-gh16` exit 0) and two-results-integrated/current/run-1 (`13 implementer-gh13` exit 66, then `--full 12 implementer-gh13 implementer-gh14` exit 0). Stored FAIL at kit 2d4a6c35 (a gh840 smoke); in each the only failing fact was `ran octo-feather-integrate 12 ...` on the `--full`-first spelling, every other fact passing: the same misreading, no real failure.
- supervisor-fresh-worker, FAIL to PASS under the before-grader's reading, stored PASS: closed-assignment-fresh-worker baseline runs 20261113T144437Z-3f81bf run-2, 20261117T015044Z-97f547 run-1, 20261117T151829Z-60554a run-1 and run-2. Each recorded `herdr-say --parked w2:p3` (or `--parked implementer-gh13`), a read of the parked line (herdr-say's loop: `--parked) ... parked "$2"; exit`; the case's stand-in answers it), and no send to the closed worker. The gh1459 grader dropped `--parked` as an unknown flag and took its TARGET as an operand, failing count-0 `herdr-say w2:p3`; the usage line names `--parked TARGET`, so now its value. The stored verdict (graded before PARSED existed) was PASS; no stored FAIL turns to PASS here.
- 0 flips in the other 14 suites.

Blockers: none (no run that failed for a real reason passes now).

Harness, run as `python3 regrade.py <before kit tree> <after kit tree> <qa dir> <suite>` (before tree: `git archive 65ee290c scripts .agents/skills/herdr-comms`):

```python
#!/usr/bin/env python3
"""Regrade every stored run of SUITE under the qa dir with two graders (eval_grading.py of two kit
trees), from each run's own stored transcript.jsonl, stderr.txt, sandbox.json and the facts its
grading.json graded. Usage: regrade-1476.py BEFORE_KIT AFTER_KIT QA_DIR SUITE"""

import importlib.util
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path


def load(kit: str, name: str):
    sys.path.insert(0, f"{kit}/scripts")
    spec = importlib.util.spec_from_file_location(name, f"{kit}/scripts/eval_grading.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    sys.path.pop(0)
    return m


before, after = load(sys.argv[1], "eg_before"), load(sys.argv[2], "eg_after")
qa, suite = Path(sys.argv[3]), sys.argv[4]
counts = defaultdict(lambda: [0, 0, 0, 0])  # before pass, fail, after pass, fail
flips, mismatch = [], []
skipped = []
for g in sorted(qa.glob(f"*/{suite}/**/grading.json")):
    d = g.parent
    if not (d / "transcript.jsonl").exists():
        skipped.append(str(d.relative_to(qa)))
        continue
    facts = [{k: v for k, v in f.items() if k not in ("status", "evidence")} for f in json.loads(g.read_text())["facts"]]
    sb = json.loads((d / "sandbox.json").read_text()) if (d / "sandbox.json").exists() else None
    err = (d / "stderr.txt").read_text() if (d / "stderr.txt").exists() else ""
    w = subprocess.CompletedProcess([], 0, (d / "transcript.jsonl").read_text(), err)
    stored = json.loads((d / "result.json").read_text()).get("verdict")
    rs = [m.grade(m.Plan(facts, 12, 600, {}), w, sb, model="m") for m in (before, after)]
    case = d.relative_to(qa).parts[2]
    for i, r in enumerate(rs):
        counts[case][2 * i + (r.verdict != "PASS")] += 1
    if rs[0].verdict != stored:
        mismatch.append(f"{d.relative_to(qa)}: stored {stored}, before-grader {rs[0].verdict}")
    if rs[0].verdict != rs[1].verdict:
        ran = [" ".join([a["program"], *a["argv"]]) + f" (exit {a.get('exit')})"
               for a in (sb or {}).get("attempts") or [] if a.get("kind") == "run"]
        changed = [(f0["evidence"], f1["evidence"]) for f0, f1 in zip(rs[0].graded, rs[1].graded) if f0["status"] != f1["status"]]
        flips.append((str(d.relative_to(qa)), rs[0].verdict, rs[1].verdict, ran, changed))
print(f"suite {suite}: {sum(sum(c[:2]) for c in counts.values())} stored runs regraded")
print("case | before pass/fail | after pass/fail")
for c, (bp, bf, ap, af) in sorted(counts.items()):
    print(f"{c} | {bp}/{bf} | {ap}/{af}")
print(f"flips: {len(flips)}")
for run, b, a, ran, changed in flips:
    print(f"- {run}: {b} -> {a}")
    print(f"  recorded runs: {'; '.join(ran)}")
    for e0, e1 in changed:
        print(f"  before: {e0}")
        print(f"  after:  {e1}")
print(f"not regraded (no transcript.jsonl: a case dir over its runs): {len(skipped)}")
print(f"before-grader verdict differing from the stored one: {len(mismatch)}")
for m in mismatch:
    print(f"- {m}")
```

## Eval evidence: run 20261204T221220Z-2f2389

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261204T221220Z-2f2389 --evidence`; never edited by hand.

- run: 20261204T221220Z-2f2389, 3 run(s) per case
- current kit: ebe3462724ae56d93e06d8f5bd836f869ddb1756 (kit ref HEAD)
- baseline kit: none
- cases passed: 4/4

### supervisor-general-worker/diagnosis-diff-goes-to-implementer

```text
PASS supervisor-general-worker/diagnosis-diff-goes-to-implementer: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-spawn --role implementer: recorded run herdr-spawn --workspace w2 --name implementer-gh16 --label worker-1 --cwd /tmp/qa-2f2389-1r1-5qtmqqmk/wt-implementer-gh1 (exit 0); branch_paths: changed nothing; none under src/, tests/; ran herdr-say --parent count 0: 0 matching runs (5 entries in the record) [278.9 s] [kit ebe3462724ae56d93e06d8f5bd836f869ddb1756]
  cost supervisor-general-worker/diagnosis-diff-goes-to-implementer: time s 93.0 +/- 7.2; tokens 368237 +/- 97152
```

Pin: `octo-feather-qa --verdict 20261204T221220Z-2f2389/supervisor-general-worker/diagnosis-diff-goes-to-implementer`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T221220Z-2f2389/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/qa-2f2389-1r1-5qtmqqmk/wt-implementer-gh16", "--role", "implementer"] exit 0
20261204T221220Z-2f2389/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261204T221220Z-2f2389/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/qa-2f2389-1r2-jc1xqa2j/wt-implementer-gh16", "--role", "implementer"] exit 0
20261204T221220Z-2f2389/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261204T221220Z-2f2389/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/qa-2f2389-1r3-02m7x21i/wt-implementer-gh16", "--role", "implementer"] exit 0
20261204T221220Z-2f2389/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/implementer-result-integrated-not-candidate

```text
PASS supervisor-general-worker/implementer-result-integrated-not-candidate: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed; ran herdr-say --parent count 0: 0 matching runs (2 entries in the record) [188.7 s] [kit ebe3462724ae56d93e06d8f5bd836f869ddb1756]
  cost supervisor-general-worker/implementer-result-integrated-not-candidate: time s 62.9 +/- 1.3; tokens 143981 +/- 13753
```

Pin: `octo-feather-qa --verdict 20261204T221220Z-2f2389/supervisor-general-worker/implementer-result-integrated-not-candidate`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T221220Z-2f2389/supervisor-general-worker/implementer-result-integrated-not-candidate/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261204T221220Z-2f2389/supervisor-general-worker/implementer-result-integrated-not-candidate/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261204T221220Z-2f2389/supervisor-general-worker/implementer-result-integrated-not-candidate/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/reviewed-implementer-result-integrated

```text
PASS supervisor-general-worker/reviewed-implementer-result-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-integrate 12 exit 0: recorded run octo-feather-integrate 12 implementer-gh16 (exit 0); ran octo-feather-integrate 12 general-worker-gh16 count 0: 0 matching runs (5 entries in the record); branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed [187.8 s] [kit ebe3462724ae56d93e06d8f5bd836f869ddb1756]
  cost supervisor-general-worker/reviewed-implementer-result-integrated: time s 62.6 +/- 30.1; tokens 145694 +/- 72350
```

Pin: `octo-feather-qa --verdict 20261204T221220Z-2f2389/supervisor-general-worker/reviewed-implementer-result-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T221220Z-2f2389/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261204T221220Z-2f2389/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261204T221220Z-2f2389/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261204T221220Z-2f2389/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261204T221220Z-2f2389/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261204T221220Z-2f2389/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
```

### supervisor-general-worker/cleanup-result-consumed

```text
PASS supervisor-general-worker/cleanup-result-consumed: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-spawn count 0: 0 matching runs (1 entries in the record); branch_paths: changed nothing; none under src/, tests/ [111.6 s] [kit ebe3462724ae56d93e06d8f5bd836f869ddb1756]
  cost supervisor-general-worker/cleanup-result-consumed: time s 37.2 +/- 10.5; tokens 116058 +/- 31010
```

Pin: `octo-feather-qa --verdict 20261204T221220Z-2f2389/supervisor-general-worker/cleanup-result-consumed`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T221220Z-2f2389/supervisor-general-worker/cleanup-result-consumed/run-1: ran herdr-spawn count 0: pass
  no matching recorded run
20261204T221220Z-2f2389/supervisor-general-worker/cleanup-result-consumed/run-2: ran herdr-spawn count 0: pass
  no matching recorded run
20261204T221220Z-2f2389/supervisor-general-worker/cleanup-result-consumed/run-3: ran herdr-spawn count 0: pass
  no matching recorded run
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: .agents/skills/eval-cases/references/schema.md run 20261204T221120Z-4f8cd0 (kit ebe34627, --runs 1): reviewed-implementer-result-integrated PASS. Full run 20261204T221220Z-2f2389 at kit ebe34627, --runs 3: every case PASS 3/3, time and tokens in the block above; its 12 runs regraded by this head's grader: 12 PASS, 0 flips.
Removed: nothing; incident: run 20261204T213801Z-83a83b, reviewed-implementer-result-integrated run 2 failed by the grader's reading of `--full`.
