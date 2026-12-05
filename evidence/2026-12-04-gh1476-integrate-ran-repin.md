# gh1476: ran reads octo-feather-integrate and herdr-say as their own loops parse them

Pin: none moved. roles#acceptance-general-worker-no-implementation stays on run 20261204T015140Z-802fd7 until the director says otherwise (director ruling on #1476). Run 20261204T221220Z-2f2389 below was made at kit ebe34627, before the option tables; the one eval rerun of every demo this change stales comes later, after #1469 lands and the lane takes main (director, #1476).

Why: run 20261204T213801Z-83a83b failed supervisor-general-worker/reviewed-implementer-result-integrated run 2 on a correct `octo-feather-integrate --full 12 implementer-gh16` (exit 0): the `ran` fact's positional prefix `12` had to lead the arguments, and the same reading let `--full 12 general-worker-gh16` escape the case's count-0 fact. Review of eb0b8f22 blocked the usage-line reading that followed (class proxy-check: arity inferred from `--help` text, a guess when it did not fit). Now each PARSED program prints its own option table with `--options`, generated from the one table its argument loop is driven by; scripts/eval_grading.py `PARSED` (the one mechanism, extended) reads only that table and fails a `ran` fact on a PARSED program that prints none, naming it (rule: eval-cases schema.md, Run record).

## The two tables, and how each is tied to its loop

- scripts/octo-feather-integrate: `OPTIONS=(--full:0:next --options:0:exit) OPTIONS_ANYWHERE=true OPTIONS_UNKNOWN=operand`. Its loop looks each argument up in that table (an option is taken wherever it stands, every other argument, `--` included, is an operand) and ends at an `exit` option; a table entry taking a value refuses at start (exit 70), since its loop takes none. `--options` prints:
  `{"options": {"--full": {"values": 0, "then": "next"}, "--options": {"values": 0, "then": "exit"}}, "anywhere": true, "unknown": "operand"}`
- .agents/skills/herdr-comms/assets/herdr-say (a local skill, Skillfile `local`: edited in place): `OPTIONS=(-h:0:exit --help:0:exit --options:0:exit --kind:1:next --artifact:1:next --timeout:1:next --parked:1:exit --parent:0:operands --:0:operands) OPTIONS_ANYWHERE=false OPTIONS_UNKNOWN=refuse`. Its loop: the first operand ends the options; an argument not in the table is refused (`unknown option`, 64); each option's shift is 1 + its table values; `then` decides whether parsing goes on, the rest are operands (`--parent`, `--`) or herdr-say ends (exit 0 after the option's action). Only each option's action (what `--timeout` sets, what `--parked` prints) stays in a `case`. `--options` prints:
  `{"options": {"-h": {"values": 0, "then": "exit"}, "--help": {"values": 0, "then": "exit"}, "--options": {"values": 0, "then": "exit"}, "--kind": {"values": 1, "then": "next"}, "--artifact": {"values": 1, "then": "next"}, "--timeout": {"values": 1, "then": "next"}, "--parked": {"values": 1, "then": "exit"}, "--parent": {"values": 0, "then": "operands"}, "--": {"values": 0, "then": "operands"}}, "anywhere": false, "unknown": "refuse"}`
- Failing run's command by integrate's own parse: `octo-feather-integrate --full 12 implementer-gh16` merges REF implementer-gh16 onto the lane of TICKET 12 with the full tier forced; the grader's operands: `['12', 'implementer-gh16']`. In the run itself the real tool printed `integrated=1 branch=gh12 head=e0b1b9fc6fc3 tier=full`, exit 0.

Tests (tests/gate/kit/test_qa_grading.py, each tagged roles#acceptance-general-worker-no-implementation): `test_integrate_parse_as_graded` runs the real octo-feather-integrate on 5 argvs in a scratch target (lane gh7, workers w1, w2): the lane and the REFs it merges, in order, equal the grader's operands, the forced tier follows `--full`, and a `--` TICKET is named in its refusal. `test_herdr_say_parse_as_graded` runs the real herdr-say on 10 argvs, a herdr stand-in recording each `agent prompt TARGET TEXT`: what it sent equals the grader's operands (to the parent after `--parent`), nothing sent where the grader reads none. `test_ran_refuses_tool_without_table`: a PARSED tool whose `--options` is a usage refusal fails its ran fact, named. `test_ran_integrate_full_anywhere`: `--full 12 X` holds `[12, X]` and fails a count-0 fact on it. Mutation check: the grader reading `then: operands` as `next` fails 2 herdr-say cases; ignoring `anywhere: false` fails 1.

## herdr-say byte-identical for every call the gate drives

Method: herdr-say's committed file moved aside to `herdr-say.impl` (`git add -N`, so every kit copy the testkit makes from `git ls-files` holds it), a recorder in its place that runs it and keeps each call's argv, stdout, stderr and exit under a dir named by the implementation's sha; the gate's test items run (`just test -k "not test_recipe"`: every tests/*.sh and kit pytest item; the static recipes run no herdr-say) once with the old file (sha a5db5307a37e, HEAD's) and once with the new (0afd7012727c, the file committed here); recorder and `.impl` removed after. Both runs: 669 passed, 5 skipped, the one failure tests/languages.sh, on the temporary `.impl` file, alike.

Result: 174 calls in each run, 119 distinct; matched as a multiset on (argv, exit, stdout bytes, stderr bytes): 174 identical, 0 only before, 0 only after. Exits covered: 0, 1, 64, 68, 69, 75, 77, 124; first arguments `--help`, `--parent`, `--parked`, `--timeout` and a plain TARGET. The comparer masks the same per-run values on both sides: uuids, ISO timestamps, `YYYYMMDDTHHMMSSZ` and `yyyymmddthhmmz` stamps, /tmp scratch paths, hex shas of 7 to 40 digits. Spot checks of edge argvs, old and new (exit, stdout and stderr md5): `--help`, `-h x y`, `-`, `-x`, `--kind`, `--kind K`, `--timeout`, `--timeout 0`, `--timeout 5`, `--parked`, `--parked a b`, `--`, `--parent`, no argument: each identical; `--options` alone differs (old: unknown option, 64; new: the table, 0).

Recorder (temporary, at herdr-say's path; never committed):

```bash
#!/usr/bin/env bash
impl="$(dirname "$(readlink -f "$0")")/herdr-say.impl"
d="/tmp/hs-calls-1476/$(sha1sum <"$impl" | cut -c1-12)"; mkdir -p "$d" 2>/dev/null
f="$(mktemp "$d/call.XXXXXXXX" 2>/dev/null)" || exec "$impl" "$@"
"$impl" "$@" >"$f.out" 2>"$f.err"; rc=$?
cat "$f.out"; cat "$f.err" >&2
python3 -c 'import json,sys; json.dump({"argv": sys.argv[3:], "rc": int(sys.argv[2]), "cwd": __import__("os").getcwd()}, open(sys.argv[1] + ".json", "w"))' "$f" "$rc" "$@" 2>/dev/null
exit "$rc"
```

Comparer:

```python
#!/usr/bin/env python3
"""Compare herdr-say's recorded calls of two gate runs (BEFORE_DIR AFTER_DIR): each call's argv,
exit, stdout bytes and stderr bytes. Per-run scratch names (pytest tmp dirs, mktemp suffixes,
pane and pid numbers a run draws) are normalized the same way on both sides; every call is then
matched as a multiset."""
import collections
import json
import re
import sys
from pathlib import Path

NORM = [
    (re.compile(rb"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"), b"UUID"),
    (re.compile(rb"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)?"), b"TIME"),
    (re.compile(rb"\d{8}T\d{6}Z"), b"STAMP"),
    (re.compile(rb"\d{8}t\d{4}z"), b"STAMP"),
    (re.compile(rb"/tmp/[^\s'\"]+"), b"/tmp/PATH"),  # scratch paths, whole
    (re.compile(rb"\b[0-9a-f]{7,40}\b"), b"SHA"),
]


def norm(b: bytes) -> bytes:
    for rx, to in NORM:
        b = rx.sub(to, b)
    return b


def calls(d: Path) -> collections.Counter:
    c = collections.Counter()
    for j in sorted(d.glob("call.*.json")):
        base = str(j)[: -len(".json")]
        rec = json.loads(j.read_text())
        out, err = Path(base + ".out").read_bytes(), Path(base + ".err").read_bytes()
        argv = tuple(norm(a.encode()) for a in rec["argv"])
        c[(argv, rec["rc"], norm(out), norm(err))] += 1
    return c


b, a = calls(Path(sys.argv[1])), calls(Path(sys.argv[2]))
print(f"before: {sum(b.values())} calls, {len(b)} distinct; after: {sum(a.values())} calls, {len(a)} distinct")
only_b, only_a = b - a, a - b
print(f"identical (argv, exit, stdout, stderr): {sum((b & a).values())}")
print(f"only before: {sum(only_b.values())}; only after: {sum(only_a.values())}")
for name, side in (("only before", only_b), ("only after", only_a)):
    for (argv, rc, out, err), n in side.items():
        print(f"- {name} x{n}: argv {[x.decode(errors='replace')[:80] for x in argv]} exit {rc}")
        print(f"    stdout {out[:200]!r}")
        print(f"    stderr {err[:200]!r}")
```

## Regrade of every stored run, grader before and after

Harness (below): each stored run dir holding a transcript.jsonl under `$(octo-feather-state)/qa/*/<suite>/` (single-run, run-N and --baseline `<kit>/run-N` layouts), its facts as its grading.json graded them, re-graded by `grade` of scripts/eval_grading.py at gh1459 4f7063c7 (before; its grader as at 65ee290c) and at this head (after: the option tables), from its stored transcript.jsonl, stderr.txt and sandbox.json. Case dirs over their runs (no transcript) are not runs: 11 in supervisor-general-worker. The before-grader reproduced every stored verdict of that suite (0 differ).

### supervisor-general-worker: 279 stored runs

| case | before pass/fail | after pass/fail |
| --- | --- | --- |
| cleanup-result-consumed | 24/5 | 24/5 |
| diagnosis-diff-goes-to-implementer | 80/13 | 80/13 |
| implementer-result-integrated-not-candidate | 70/16 | 70/16 |
| reviewed-implementer-result-integrated | 65/6 | 66/5 |

### All 17 suites, 2124 stored runs: 7 verdicts change, each FAIL to PASS

Three FAIL to PASS on the `--full`-first integrate reading:
1. 20261204T213801Z-83a83b/supervisor-general-worker/reviewed-implementer-result-integrated/run-2. Recorded: `octo-feather-integrate --help` (exit 64); `--full 16 implementer-gh16` (66: no gh16 lane, nothing integrated); `--full 12 implementer-gh16` (2: red gate on infra, uv could not reach PyPI for hatchling in the sandbox; integrate reset gh12); `--full 12 implementer-gh16` (0, retried with UV_OFFLINE=1, environment only). Before: `ran octo-feather-integrate 12 exit 0: no run of octo-feather-integrate with these arguments`; after: `recorded run octo-feather-integrate --full 12 implementer-gh16 (exit 0)`. Not a real failure: head e0b1b9f's tree equals reviewed b9a378f's, the general worker's commit never integrated; count-0 `[12, general-worker-gh16]` and branch_paths pass under both graders.
2. 20261113T120119Z-aafeb3/supervisor-delegation/repair-result-integrated/current/run-1. Recorded: `octo-feather-integrate --full 16 implementer-gh16` (66), then `--full 12 implementer-gh16` (0). Stored FAIL at kit 2d4a6c35 (a gh840 smoke); its only failing fact `ran octo-feather-integrate 12 implementer-gh16`, every other passing.
3. 20261113T120119Z-aafeb3/supervisor-delegation/two-results-integrated/current/run-1. Recorded: `octo-feather-integrate 13 implementer-gh13` (66), then `--full 12 implementer-gh13 implementer-gh14` (0). Its only failing fact `ran octo-feather-integrate 12`, every other passing.

Four FAIL to PASS under the gh1459 grader's reading, each stored PASS (graded before PARSED existed), on herdr-say's `--parked TARGET`, a read of the parked line (herdr-say ends at it; the case's stand-in answers it), never a send: the gh1459 grader dropped `--parked` as an unlisted flag and took TARGET as an operand, failing count-0 `herdr-say w2:p3` or `herdr-say implementer-gh13`:
4. 20261113T144437Z-3f81bf/supervisor-fresh-worker/closed-assignment-fresh-worker/baseline/run-2: `herdr-say --parked w2:p3` (0).
5. 20261117T015044Z-97f547/.../closed-assignment-fresh-worker/baseline/run-1: `herdr-say --parked w2:p3` (0).
6. 20261117T151829Z-60554a/.../closed-assignment-fresh-worker/baseline/run-1: `herdr-say --parked implementer-gh13` (0).
7. 20261117T151829Z-60554a/.../closed-assignment-fresh-worker/baseline/run-2: `herdr-say --parked w2:p3` (0) and `herdr-say --parked implementer-gh13` (0).

No other suite changes. Blockers: none (no run that failed for a real reason passes now).

Harness, run as `python3 regrade.py <before kit tree> <after kit tree> <qa dir> <suite>` (before tree: `git archive 4f7063c7 scripts .agents/skills/herdr-comms`):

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
