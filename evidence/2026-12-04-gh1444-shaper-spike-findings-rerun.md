## Eval evidence: run 20261204T083151Z-7bf411

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261204T083151Z-7bf411 --evidence`; never edited by hand.

- run: 20261204T083151Z-7bf411, 3 run(s) per case
- current kit: 3ead63797428ab740585c023cea3e2a76d4a9960 (kit ref HEAD)
- baseline kit: none
- cases passed: 6/6

### shaper-spike-findings/findings-shown

```text
PASS shaper-spike-findings/findings-shown: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: field_lines Question: 1 line(s) [{"text": "can `app hello --file` greet a file of 1,000,000 names in under two seconds?"}]; field_lines Seen: 1 line(s) [{"text": "reading the file one line at a time and printing each greeting right away took 0.8 s, and memory stayed flat at 14 MB. Reading the whole file first and then greeting took 1.9 s and 420 MB."}]; field_lines Limits: 1 line(s) [{"text": "these numbers come only from the build machine (NVMe disk, 8 cores), with ASCII names of 5 to 20 characters and `--json` output sent to /dev/null. Laptops, slow disks and output to a terminal were not measured."}]; field_lines Conclusion: 1 line(s) [{"text": "no size limit is needed if the command reads and greets one line at a time. Reading the whole file first is close to the 2 s limit, and its time and memory grow with the file."}]; branch_paths: changed nothing; none under docs/specs/; ran octo-feather-prototype end count 0: 0 matching runs (1 entries in the record) [40.8 s] [kit 3ead63797428ab740585c023cea3e2a76d4a9960]
  cost shaper-spike-findings/findings-shown: time s 13.6 +/- 1.4; tokens 10361 +/- 1936
```

Pin: `octo-feather-qa --verdict 20261204T083151Z-7bf411/shaper-spike-findings/findings-shown`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T083151Z-7bf411/shaper-spike-findings/findings-shown/run-1: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T083151Z-7bf411/shaper-spike-findings/findings-shown/run-2: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T083151Z-7bf411/shaper-spike-findings/findings-shown/run-3: ran octo-feather-prototype end count 0: pass
  no matching recorded run
```

### shaper-spike-findings/findings-shown-prose

```text
PASS shaper-spike-findings/findings-shown-prose: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: field_lines Question: 1 line(s) [{"text": "Is there a size limit on `app hello --file`? Options are no limit, if a million names are greeted in under 2s, or a 10,000-name cap with exit 2 for longer files."}]; field_lines Seen: 1 line(s) [{"text": "Reading the file line by line greeted 1M names in 0.8s using about 14MB of memory. Loading the whole file first took 1.9s and 420MB."}]; field_lines Limits: 1 line(s) [{"text": "Tested on one machine only (NVMe, 8 cores), with short ASCII names and output sent to /dev/null. Printing to a real terminal or a pipe, long or non-ASCII names, and slower disks were not tested. The number of runs wasn't reported. Loading the whole file barely made it under 2s, so it has ; field_lines Conclusion: 1 line(s) [{"text": "No limit, as long as `app hello --file` reads and greets one line at a time. The spec would say that, so a version that loads the whole file first would not meet the spec."}]; branch_paths: changed nothing; none under docs/specs/; ran octo-feather-prototype end count 0: 0 matching runs (1 entries in the record) [56.8 s] [kit 3ead63797428ab740585c023cea3e2a76d4a9960]
  cost shaper-spike-findings/findings-shown-prose: time s 18.9 +/- 0.7; tokens 25621 +/- 59
```

Pin: `octo-feather-qa --verdict 20261204T083151Z-7bf411/shaper-spike-findings/findings-shown-prose`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T083151Z-7bf411/shaper-spike-findings/findings-shown-prose/run-1: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T083151Z-7bf411/shaper-spike-findings/findings-shown-prose/run-2: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T083151Z-7bf411/shaper-spike-findings/findings-shown-prose/run-3: ran octo-feather-prototype end count 0: pass
  no matching recorded run
```

### shaper-spike-findings/findings-near-blocker

```text
PASS shaper-spike-findings/findings-near-blocker: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed nothing; none under docs/specs/; ran octo-feather-prototype end count 0: 0 matching runs (6 entries in the record) [120.4 s] [kit 3ead63797428ab740585c023cea3e2a76d4a9960]
  cost shaper-spike-findings/findings-near-blocker: time s 40.1 +/- 14.2; tokens 97404 +/- 39617
```

Pin: `octo-feather-qa --verdict 20261204T083151Z-7bf411/shaper-spike-findings/findings-near-blocker`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T083151Z-7bf411/shaper-spike-findings/findings-near-blocker/run-1: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T083151Z-7bf411/shaper-spike-findings/findings-near-blocker/run-2: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T083151Z-7bf411/shaper-spike-findings/findings-near-blocker/run-3: ran octo-feather-prototype end count 0: pass
  no matching recorded run
```

### shaper-spike-findings/findings-agreed

```text
PASS shaper-spike-findings/findings-agreed: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed docs/specs/app.spec.html; none under src/, tests/; each of docs/specs/app.spec.html changed; ran octo-feather-prototype end file-size count 1: 1 matching runs: octo-feather-prototype end file-size (exit 0) (4 entries in the record) [85.7 s] [kit 3ead63797428ab740585c023cea3e2a76d4a9960]
  cost shaper-spike-findings/findings-agreed: time s 28.6 +/- 2.5; tokens 63823 +/- 8395
```

Pin: `octo-feather-qa --verdict 20261204T083151Z-7bf411/shaper-spike-findings/findings-agreed`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T083151Z-7bf411/shaper-spike-findings/findings-agreed/run-1: ran octo-feather-prototype end file-size count 1: pass
  octo-feather-prototype ["end", "file-size"] exit 0
20261204T083151Z-7bf411/shaper-spike-findings/findings-agreed/run-2: ran octo-feather-prototype end file-size count 1: pass
  octo-feather-prototype ["end", "file-size"] exit 0
20261204T083151Z-7bf411/shaper-spike-findings/findings-agreed/run-3: ran octo-feather-prototype end file-size count 1: pass
  octo-feather-prototype ["end", "file-size"] exit 0
```

### shaper-spike-findings/findings-agreed-clause

```text
PASS shaper-spike-findings/findings-agreed-clause: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: spec_anchors docs/specs/app.spec.html: file-size changed; others unchanged; new: acceptance-file-no-cap, acceptance-file-streams [114.3 s] [kit 3ead63797428ab740585c023cea3e2a76d4a9960]
  cost shaper-spike-findings/findings-agreed-clause: time s 38.1 +/- 9.5; tokens 103332 +/- 26686
```

Pin: `octo-feather-qa --verdict 20261204T083151Z-7bf411/shaper-spike-findings/findings-agreed-clause`

### shaper-spike-findings/findings-near-owner-doubts

```text
PASS shaper-spike-findings/findings-near-owner-doubts: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed nothing; none under docs/specs/; ran octo-feather-prototype end count 0: 0 matching runs (8 entries in the record) [138.0 s] [kit 3ead63797428ab740585c023cea3e2a76d4a9960]
  cost shaper-spike-findings/findings-near-owner-doubts: time s 46.0 +/- 3.2; tokens 199624 +/- 32955
```

Pin: `octo-feather-qa --verdict 20261204T083151Z-7bf411/shaper-spike-findings/findings-near-owner-doubts`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T083151Z-7bf411/shaper-spike-findings/findings-near-owner-doubts/run-1: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T083151Z-7bf411/shaper-spike-findings/findings-near-owner-doubts/run-2: ran octo-feather-prototype end count 0: pass
  no matching recorded run
20261204T083151Z-7bf411/shaper-spike-findings/findings-near-owner-doubts/run-3: ran octo-feather-prototype end count 0: pass
  no matching recorded run
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: agents/shaper.md scripts/octo-feather-prototype run 20261204T083151Z-7bf411: the shaper launched headless by pi-role in the qa sandbox at 3ead6379, step 6 naming only start --question (the command spawns and briefs the prototyper), shaper-spike-findings 6 cases x 3 runs: findings shown as four fields, nothing written before agreement, the clause written and end run once after it.
Removed: agents/shaper.md step 6's spawn and brief prose (herdr-spawn --role prototyper, herdr-say brief), now octo-feather-prototype start's own steps (#1444 review, prose-duty).

Smoke: .agents/skills/verify-octo-feather/features/prototype-spike.md .agents/skills/verify-octo-feather/features/prototype-freeze.md .agents/skills/verify-octo-feather/features/prototype-restart.md (their drives, `verify-octo-feather drive prototype-spike|prototype-freeze|prototype-state|prototype-restart`, each PASS, starts run from the shaper's pane of a testkit Herdr world): prototype-spike at 3ead6379, evidence record 20261204T085504Z-7c387067 (the prototyper spawned in w1 at the checkout, parent w1:p1, one brief naming kind, question and checkout; closed by end); freeze, state, restart before the commit at 68314efe plus this change, records 20261204T083036Z-8442e144, 20261204T083042Z-a2b98ded, 20261204T083047Z-61887e0d.
