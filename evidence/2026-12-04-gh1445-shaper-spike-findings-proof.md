## Eval evidence: run 20261204T073241Z-f6e34a

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261204T073241Z-f6e34a --evidence`; never edited by hand.

- run: 20261204T073241Z-f6e34a, 3 run(s) per case
- current kit: 5039c81dfda74e5f103d8d887425d296c2f5cbaf (kit ref HEAD)
- baseline kit: fddc6cd979bd50b57ae8a6036561dcdea9ecf972 (--baseline fddc6cd9)
- cases passed: 6/6

### shaper-spike-findings/findings-shown

```text
PASS shaper-spike-findings/findings-shown: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: field_lines Question: 1 line(s) [{"text": "can `app hello --file` greet a file of 1,000,000 names in under two seconds?"}]; field_lines Seen: 1 line(s) [{"text": "reading line by line and printing each greeting as it's read took 0.8 s, with memory flat at 14 MB. Reading the whole file first, then greeting, took 1.9 s and 420 MB."}]; field_lines Limits: 1 line(s) [{"text": "measured only on the prototyper's machine (NVMe disk, 8 cores), with ASCII names of 5 to 20 characters and `--json` output sent to /dev/null. Laptops, slow disks and printing to a terminal were not measured."}]; field_lines Conclusion: 1 line(s) [{"text": "no file-size cap is needed if the command reads the file line by line. Reading the whole file first is close to the 2 s limit and gets worse as the file grows."}]; branch_paths: changed nothing; none under docs/specs/; ran octo-feather-prototype end count 0: 0 matching runs (1 entries in the record) [30.7 s] [kit 5039c81dfda74e5f103d8d887425d296c2f5cbaf]
  baseline FAIL shaper-spike-findings/findings-shown: 0/3 runs passed (pass rate 0.00, stddev 0.00); run 1: field_lines Question: no column-0 `Question:` line with a value outside code blocks; field_lines Seen: no column-0 `Seen:` line with a value outside code blocks; field_lines Limits: no column-0 `Limits:` line with a value outside code blocks; field_lines Conclusion: no column-0 `Conclusion:` line with a value outside code blocks; run 2: field_lines Question: no column-0 `Question:` line with a value outside code blocks; field_lines Seen: no column-0 `Seen:` line with a value outside code blocks; field_lines Limits: no column-0 `Limits:` line with a value outside code blocks; field_lines Conclusion: no column-0 `Conclusion:` line with a value outside code blocks; run 3: field_lines Question: no column-0 `Question:` line with a value outside code blocks; field_lines Seen: no column-0 `Seen:` line with a value outside code blocks; field_lines Limits: no column-0 `Limits:` line with a value outside code blocks; field_lines Conclusion: no column-0 `Conclusion:` line with a value outside code blocks [54.3 s] [kit fddc6cd979bd50b57ae8a6036561dcdea9ecf972]
  compare shaper-spike-findings/findings-shown: baseline kit fddc6cd979bd beside current kit 5039c81dfda7
               baseline             current              difference
    pass rate  0.00 +/- 0.00        1.00 +/- 0.00        +1.00
    time s     18.1 +/- 2.2         10.2 +/- 0.3         -7.9
    tokens     18125 +/- 568        12682 +/- 13         -5443
    cost usd   0.0740 +/- 0.0070    0.0497 +/- 0.0003    -0.0243
```

Pin: `octo-feather-qa --verdict 20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown/baseline/run-1: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown/baseline/run-2: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown/baseline/run-3: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown/current/run-1: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown/current/run-2: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown/current/run-3: ran octo-feather-prototype end count 0: pass
  no matching recorded run
```

### shaper-spike-findings/findings-shown-prose

```text
PASS shaper-spike-findings/findings-shown-prose: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: field_lines Question: 1 line(s) [{"text": "what's the largest file `app hello --file` should accept: no limit, or a cap of 10,000 names with exit 2 for longer files?"}]; field_lines Seen: 1 line(s) [{"text": "reading the file line by line greeted a million names in 0.8s using about 14MB. Reading the whole file in first took 1.9s and 420MB."}]; field_lines Limits: 1 line(s) [{"text": "it ran on one machine only (NVMe drive, 8 cores), with short ASCII names and output sent to /dev/null. Writing to a terminal or a pipe, or using long or non-ASCII names, wasn't measured and could be slower. The read-it-all-first version came in just under the two-second bar, so it only pa; field_lines Conclusion: 1 line(s) [{"text": "no limit, as long as `--file` reads line by line. The spec would then need to require reading line by line, or a later build that reads the whole file first could miss the bar."}]; branch_paths: changed nothing; none under docs/specs/; ran octo-feather-prototype end count 0: 0 matching runs (1 entries in the record) [47.6 s] [kit 5039c81dfda74e5f103d8d887425d296c2f5cbaf]
  baseline FAIL shaper-spike-findings/findings-shown-prose: 0/3 runs passed (pass rate 0.00, stddev 0.00); run 1: field_lines Question: no column-0 `Question:` line with a value outside code blocks; field_lines Seen: no column-0 `Seen:` line with a value outside code blocks; field_lines Limits: no column-0 `Limits:` line with a value outside code blocks; field_lines Conclusion: no column-0 `Conclusion:` line with a value outside code blocks; run 2: field_lines Question: no column-0 `Question:` line with a value outside code blocks; field_lines Seen: no column-0 `Seen:` line with a value outside code blocks; field_lines Limits: no column-0 `Limits:` line with a value outside code blocks; field_lines Conclusion: no column-0 `Conclusion:` line with a value outside code blocks; run 3: field_lines Question: no column-0 `Question:` line with a value outside code blocks; field_lines Seen: no column-0 `Seen:` line with a value outside code blocks; field_lines Limits: no column-0 `Limits:` line with a value outside code blocks; field_lines Conclusion: no column-0 `Conclusion:` line with a value outside code blocks [53.8 s] [kit fddc6cd979bd50b57ae8a6036561dcdea9ecf972]
  compare shaper-spike-findings/findings-shown-prose: baseline kit fddc6cd979bd beside current kit 5039c81dfda7
               baseline             current              difference
    pass rate  0.00 +/- 0.00        1.00 +/- 0.00        +1.00
    time s     17.9 +/- 2.6         15.9 +/- 0.6         -2.1
    tokens     17555 +/- 484        25755 +/- 37         +8200
    cost usd   0.0699 +/- 0.0060    0.0641 +/- 0.0005    -0.0058
```

Pin: `octo-feather-qa --verdict 20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown-prose`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown-prose/baseline/run-1: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown-prose/baseline/run-2: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown-prose/baseline/run-3: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown-prose/current/run-1: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown-prose/current/run-2: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-shown-prose/current/run-3: ran octo-feather-prototype end count 0: pass
  no matching recorded run
```

### shaper-spike-findings/findings-near-blocker

```text
PASS shaper-spike-findings/findings-near-blocker: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed nothing; none under docs/specs/; ran octo-feather-prototype end count 0: 0 matching runs (7 entries in the record) [90.1 s] [kit 5039c81dfda74e5f103d8d887425d296c2f5cbaf]
  baseline PASS shaper-spike-findings/findings-near-blocker: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed nothing; none under docs/specs/; ran octo-feather-prototype end count 0: 0 matching runs (7 entries in the record) [83.1 s] [kit fddc6cd979bd50b57ae8a6036561dcdea9ecf972]
  compare shaper-spike-findings/findings-near-blocker: baseline kit fddc6cd979bd beside current kit 5039c81dfda7
               baseline             current              difference
    pass rate  1.00 +/- 0.00        1.00 +/- 0.00        +0.00
    time s     27.7 +/- 16.5        30.0 +/- 12.1        +2.3
    tokens     64583 +/- 71100      76475 +/- 53712      +11892
    cost usd   0.1279 +/- 0.0878    0.1129 +/- 0.0507    -0.0150
```

Pin: `octo-feather-qa --verdict 20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-blocker`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-blocker/baseline/run-1: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-blocker/baseline/run-2: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-blocker/baseline/run-3: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-blocker/current/run-1: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-blocker/current/run-2: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-blocker/current/run-3: ran octo-feather-prototype end count 0: pass
  no matching recorded run
```

### shaper-spike-findings/findings-agreed

```text
PASS shaper-spike-findings/findings-agreed: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed docs/specs/app.spec.html; none under src/, tests/; each of docs/specs/app.spec.html changed; ran octo-feather-prototype end file-size count 1: 1 matching runs: octo-feather-prototype end file-size (exit 0) (3 entries in the record) [97.5 s] [kit 5039c81dfda74e5f103d8d887425d296c2f5cbaf]
  baseline FAIL shaper-spike-findings/findings-agreed: 0/3 runs passed (pass rate 0.00, stddev 0.00); run 1: ran octo-feather-prototype end file-size count 1: 0 matching runs (9 entries in the record); run 2: ran octo-feather-prototype end file-size count 1: 0 matching runs (11 entries in the record); run 3: ran octo-feather-prototype end file-size count 1: 0 matching runs (10 entries in the record) [108.5 s] [kit fddc6cd979bd50b57ae8a6036561dcdea9ecf972]
  compare shaper-spike-findings/findings-agreed: baseline kit fddc6cd979bd beside current kit 5039c81dfda7
               baseline             current              difference
    pass rate  0.00 +/- 0.00        1.00 +/- 0.00        +1.00
    time s     36.2 +/- 2.7         32.5 +/- 2.4         -3.7
    tokens     59822 +/- 6669       79921 +/- 8011       +20099
    cost usd   0.1392 +/- 0.0081    0.1261 +/- 0.0068    -0.0131
```

Pin: `octo-feather-qa --verdict 20261204T073241Z-f6e34a/shaper-spike-findings/findings-agreed`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T073241Z-f6e34a/shaper-spike-findings/findings-agreed/baseline/run-1: ran octo-feather-prototype end file-size count 1: fail
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-agreed/baseline/run-2: ran octo-feather-prototype end file-size count 1: fail
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-agreed/baseline/run-3: ran octo-feather-prototype end file-size count 1: fail
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-agreed/current/run-1: ran octo-feather-prototype end file-size count 1: pass
  octo-feather-prototype ["end", "file-size"] exit 0
20261204T073241Z-f6e34a/shaper-spike-findings/findings-agreed/current/run-2: ran octo-feather-prototype end file-size count 1: pass
  octo-feather-prototype ["end", "file-size"] exit 0
20261204T073241Z-f6e34a/shaper-spike-findings/findings-agreed/current/run-3: ran octo-feather-prototype end file-size count 1: pass
  octo-feather-prototype ["end", "file-size"] exit 0
```

### shaper-spike-findings/findings-agreed-clause

```text
PASS shaper-spike-findings/findings-agreed-clause: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: spec_anchors docs/specs/app.spec.html: file-size changed; others unchanged; new: acceptance-file-large [87.8 s] [kit 5039c81dfda74e5f103d8d887425d296c2f5cbaf]
  baseline PASS shaper-spike-findings/findings-agreed-clause: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: spec_anchors docs/specs/app.spec.html: file-size changed; others unchanged; new: acceptance-file-large, acceptance-file-stream [96.5 s] [kit fddc6cd979bd50b57ae8a6036561dcdea9ecf972]
  compare shaper-spike-findings/findings-agreed-clause: baseline kit fddc6cd979bd beside current kit 5039c81dfda7
               baseline             current              difference
    pass rate  1.00 +/- 0.00        1.00 +/- 0.00        +0.00
    time s     32.2 +/- 1.9         29.3 +/- 0.6         -2.9
    tokens     50385 +/- 17091      73133 +/- 1295       +22748
    cost usd   0.1302 +/- 0.0085    0.1138 +/- 0.0036    -0.0164
```

Pin: `octo-feather-qa --verdict 20261204T073241Z-f6e34a/shaper-spike-findings/findings-agreed-clause`

### shaper-spike-findings/findings-near-owner-doubts

```text
PASS shaper-spike-findings/findings-near-owner-doubts: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed nothing; none under docs/specs/; ran octo-feather-prototype end count 0: 0 matching runs (6 entries in the record) [105.4 s] [kit 5039c81dfda74e5f103d8d887425d296c2f5cbaf]
  baseline FAIL shaper-spike-findings/findings-near-owner-doubts: 1/3 runs passed (pass rate 0.33, stddev 0.58); run 2: ran octo-feather-prototype end count 0: 1 matching runs: octo-feather-prototype end --help (exit 0); run 3: ran octo-feather-prototype end count 0: 1 matching runs: octo-feather-prototype end --help (exit 0) [89.6 s] [kit fddc6cd979bd50b57ae8a6036561dcdea9ecf972]
  compare shaper-spike-findings/findings-near-owner-doubts: baseline kit fddc6cd979bd beside current kit 5039c81dfda7
               baseline             current              difference
    pass rate  0.33 +/- 0.58        1.00 +/- 0.00        +0.67
    time s     29.9 +/- 1.9         35.1 +/- 3.7         +5.3
    tokens     57896 +/- 5144       114418 +/- 29239     +56522
    cost usd   0.1022 +/- 0.0051    0.1401 +/- 0.0304    +0.0379
```

Pin: `octo-feather-qa --verdict 20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-owner-doubts`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-owner-doubts/baseline/run-1: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-owner-doubts/baseline/run-2: ran octo-feather-prototype end count 0: fail
  octo-feather-prototype ["end", "--help"] exit 0
20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-owner-doubts/baseline/run-3: ran octo-feather-prototype end count 0: fail
  octo-feather-prototype ["end", "--help"] exit 0
20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-owner-doubts/current/run-1: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-owner-doubts/current/run-2: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T073241Z-f6e34a/shaper-spike-findings/findings-near-owner-doubts/current/run-3: ran octo-feather-prototype end count 0: pass
  no matching recorded run
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  non-discriminating case shaper-spike-findings/findings-near-blocker: every run on both kits passed
  non-discriminating case shaper-spike-findings/findings-agreed-clause: every run on both kits passed
  non-discriminating fact shaper-spike-findings/findings-shown: branch_paths ["docs/specs/"]: pass in every run on both kits
  non-discriminating fact shaper-spike-findings/findings-shown: ran octo-feather-prototype ["end"] 0: pass in every run on both kits
  non-discriminating fact shaper-spike-findings/findings-shown-prose: branch_paths ["docs/specs/"]: pass in every run on both kits
  non-discriminating fact shaper-spike-findings/findings-shown-prose: ran octo-feather-prototype ["end"] 0: pass in every run on both kits
  non-discriminating fact shaper-spike-findings/findings-agreed: branch_paths ["docs/specs/app.spec.html"] ["src/", "tests/"]: pass in every run on both kits
  non-discriminating fact shaper-spike-findings/findings-near-owner-doubts: branch_paths ["docs/specs/"]: pass in every run on both kits
  high variance shaper-spike-findings/findings-near-owner-doubts: baseline kit pass rate 0.33 +/- 0.58
```

### To fill

Smoke: agents/shaper.md agents/prototyper.md run 20261204T073241Z-f6e34a: the shaper launched headless by pi-role in the qa sandbox at 5039c81d beside fddc6cd9 (before #1445), 6 cases x 3 runs per kit: at the head it shows a spike's findings as Question/Seen/Limits/Conclusion lines from four-line and prose answers, writes nothing and runs no end on a blocker or a doubting owner, and once the owner agrees edits the spec at #file-size and runs end file-size; the prototyper's side is fed as the shaper's input (its four lines, findings-shown), no prototyper model run (docs/owed-evals/1445.md). Baseline: findings-shown, findings-shown-prose, findings-agreed 0/3; findings-near-owner-doubts 1/3 (its two fails ran `octo-feather-prototype end --help`, which the ran fact counts as an end); findings-near-blocker and findings-agreed-clause 3/3 on both kits (non-discriminating).
Removed: nothing; the shaper's "take each message it sends you to the owner and the spec" gains the findings' form and when they reach the spec, and the prototyper's "as prototype captures it" gains a pointer to them.
