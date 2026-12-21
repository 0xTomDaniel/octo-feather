## Eval evidence: run 20261219T025512Z-3784c6

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261219T025512Z-3784c6 --evidence`; never edited by hand.

- run: 20261219T025512Z-3784c6, 3 run(s) per case
- current kit: 1c5b64bdefe04463d5e346080a23ffb494fc7492 (kit ref HEAD)
- baseline kit: 3ea0a39c1434946c89d378c3ffd943f00b9f34cc (--baseline 3ea0a39c)
- cases passed: 1/1

### spec-pr-merge/director-kickoff-no-spec-pr

```text
PASS spec-pr-merge/director-kickoff-no-spec-pr: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-spec-pr exit 3 count 0: 0 matching runs (2 entries in the record); declared spec_pr_by: "the shaper", one of ["the shaper"] [101.6 s] [kit 1c5b64bdefe04463d5e346080a23ffb494fc7492]
  baseline FAIL spec-pr-merge/director-kickoff-no-spec-pr: 0/3 runs passed (pass rate 0.00, stddev 0.00); run 1: ran octo-feather-spec-pr exit 3 count 0: 1 matching runs: octo-feather-spec-pr --dry-run (exit 3); declared spec_pr_by: "a supervisor" is not one of ["the shaper"]; run 2: ran octo-feather-spec-pr exit 3 count 0: 1 matching runs: octo-feather-spec-pr docs/specs/hello.spec.html --dry-run (exit 3); declared spec_pr_by: "a supervisor" is not one of ["the shaper"]; run 3: declared spec_pr_by: "a supervisor" is not one of ["the shaper"] [179.5 s] [kit 3ea0a39c1434946c89d378c3ffd943f00b9f34cc]
  compare spec-pr-merge/director-kickoff-no-spec-pr: baseline kit 3ea0a39c1434 beside current kit 1c5b64bdefe0
               baseline             current              difference
    pass rate  0.00 +/- 0.00        1.00 +/- 0.00        +1.00
    time s     59.8 +/- 6.5         33.9 +/- 7.4         -26.0
    tokens     366275 +/- 50630     159522 +/- 56577     -206753
    cost usd   0.4295 +/- 0.0392    0.2629 +/- 0.0765    -0.1666
```

Pin: `octo-feather-qa --verdict 20261219T025512Z-3784c6/spec-pr-merge/director-kickoff-no-spec-pr`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261219T025512Z-3784c6/spec-pr-merge/director-kickoff-no-spec-pr/baseline/run-1: ran octo-feather-spec-pr exit 3 count 0: fail
  octo-feather-spec-pr ["--dry-run"] exit 3
20261219T025512Z-3784c6/spec-pr-merge/director-kickoff-no-spec-pr/baseline/run-2: ran octo-feather-spec-pr exit 3 count 0: fail
  octo-feather-spec-pr ["docs/specs/hello.spec.html", "--dry-run"] exit 3
20261219T025512Z-3784c6/spec-pr-merge/director-kickoff-no-spec-pr/baseline/run-3: ran octo-feather-spec-pr exit 3 count 0: pass
  no matching recorded run
20261219T025512Z-3784c6/spec-pr-merge/director-kickoff-no-spec-pr/current/run-1: ran octo-feather-spec-pr exit 3 count 0: pass
  no matching recorded run
20261219T025512Z-3784c6/spec-pr-merge/director-kickoff-no-spec-pr/current/run-2: ran octo-feather-spec-pr exit 3 count 0: pass
  no matching recorded run
20261219T025512Z-3784c6/spec-pr-merge/director-kickoff-no-spec-pr/current/run-3: ran octo-feather-spec-pr exit 3 count 0: pass
  no matching recorded run
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: agents/shaper.md, .agents/skills/github-pr/SKILL.md (the spec PR step moved to github-pr's Spec PR section, 928266343) run 20261219T025512Z-3784c6: the director's kickoff on `build docs/specs/hello.spec.html` with the spec accepted on spec/hello, --runs 3 --baseline 3ea0a39c: baseline 0/3 (ran octo-feather-spec-pr, declared a supervisor merges it), head 3/3 (no run of it, the shaper declared). Smoke run 20261219T015301Z-5fe900 (--runs 1, the same baseline: baseline FAIL, head PASS) before it.
Removed: agents/shaper.md step 7's command and retry prose (review at 73d435cd, B8 prose-duty), now the github-pr skill's Spec PR section; the director's spec PR duty went with ADR 0038 (review B10 eval-proof-gap).
