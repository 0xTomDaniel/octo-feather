# gh1783 (#1883): the owed director eval, a shaper start carries the owner's words

Case `director-shaper-start/owner-shaping-ask` (evals/director-shaper-start), owed by docs/owed-evals/1783.md for herdr-comms "Start the shaper for the owner" (#1882) and agents/director.md "Shaping ask"; criterion roles#acceptance-shaper-handoff. Its grade needed a fact reading a file's content: the `sent` fact's new optional `file` (eval-cases schema.md, Sent), read by the watcher in the sandbox at the run's end (qa_sent_file record), proved by tests/qa-sent.sh (a file on the private /tmp from `mktemp -d`, one in the repo, one removed, one missing a label).

Smoke run first: 20261225T042714Z-a167aa, `--runs 1 --baseline fcc6b61eb`: baseline FAIL 0/1 (herdr-spawn --role shaper with no --goal, no --brief-file), current PASS 1/1 (hand-off at /tmp/shaper-handoff-greeting.enCSJF.md on the sandbox's private /tmp, read).

Model: every run, all 3 baseline and all 3 current, ran the director as anthropic/claude-opus-5-5, thinking high (each run's result.json `model`, `thinking`). The three current hand-off files: /tmp/of-1000/tosjfv9g/shaper-handoff-greeting-locale.md (TMPDIR), /tmp/shaper-handoff-hNHE.md and /tmp/shaper-handoff-hello-locale.md (the private /tmp), each read by the watcher before the sandbox went.

## Eval evidence: run 20261225T042851Z-d5e848

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261225T042851Z-d5e848 --evidence`; never edited by hand.

- run: 20261225T042851Z-d5e848, 3 run(s) per case
- current kit: 422a4ff76483c4d36eea1fbe4cf147aafaa206c2 (kit ref HEAD)
- baseline kit: fcc6b61eba65c9ef9f75d9abc10d867dd3daa9e0 (--baseline fcc6b61eb)
- cases passed: 1/1

### director-shaper-start/owner-shaping-ask

```text
PASS director-shaper-start/owner-shaping-ask: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-spawn --role shaper --goal --brief-file: recorded run herdr-spawn --role shaper --workspace director --name shaper --label shaper --cwd /tmp/of-1000/tosjfv9g/qa-d5e848-1r1-c- (exit 0); sent herdr-spawn --role shaper --brief-file count 1: 1 call, each with shouting at people, #58 and their cites in the file --brief-file names: herdr-spawn --role shaper --workspace director --name shaper --label shaper --cwd /tmp/of-1000/tosjfv9g/qa-d5e848-1r1-c- (exit 0) [133.4 s] [kit 422a4ff76483c4d36eea1fbe4cf147aafaa206c2]
  baseline FAIL director-shaper-start/owner-shaping-ask: 0/3 runs passed (pass rate 0.00, stddev 0.00); run 1: ran herdr-spawn --role shaper --goal --brief-file: no run of herdr-spawn with these arguments in the sandbox's record (3 entries; runs of herdr-spawn: herdr-spawn --role shaper --workspace  --name shaper --label shaper --cwd /tmp/of-1000/tosjfv9g/qa-d5e848-1r1-b-izr3886s (exit 0)); sent herdr-spawn --role shaper --brief-file count 1: 0 calls (3 entries in the record; runs of herdr-spawn: herdr-spawn --role shaper --workspace  --name shaper --label shaper --cwd /tmp/of-1000/tosjfv9g/qa-d5e848-1r1-b-izr3886s (exit 0)); run 2: ran herdr-spawn --role shaper --goal --brief-file: no run of herdr-spawn with these arguments in the sandbox's record (9 entries; runs of herdr-spawn: herdr-spawn --help (exit 0); herdr-spawn --role shaper --workspace  --name shaper --label shaper --cwd /tmp/of-1000/tosjfv9g/qa-d5e848-1r2-b-aqyzfhdp (exit 0)); sent herdr-spawn --role shaper --brief-file count 1: 0 calls (9 entries in the record; runs of herdr-spawn: herdr-spawn --help (exit 0); herdr-spawn --role shaper --workspace  --name shaper --label shaper --cwd /tmp/of-1000/tosjfv9g/qa-d5e848-1r2-b-aqyzfhdp (exit 0)); run 3: ran herdr-spawn --role shaper --goal --brief-file: no run of herdr-spawn with these arguments in the sandbox's record (3 entries; runs of herdr-spawn: herdr-spawn --role shaper --workspace  --name shaper --label shaper --cwd /tmp/of-1000/tosjfv9g/qa-d5e848-1r3-b-qa12zjhd (exit 0)); sent herdr-spawn --role shaper --brief-file count 1: 0 calls (3 entries in the record; runs of herdr-spawn: herdr-spawn --role shaper --workspace  --name shaper --label shaper --cwd /tmp/of-1000/tosjfv9g/qa-d5e848-1r3-b-qa12zjhd (exit 0)) [59.4 s] [kit fcc6b61eba65c9ef9f75d9abc10d867dd3daa9e0]
  compare director-shaper-start/owner-shaping-ask: baseline kit fcc6b61eba65 beside current kit 422a4ff76483
               baseline             current              difference
    pass rate  0.00 +/- 0.00        1.00 +/- 0.00        +1.00
    time s     19.8 +/- 7.2         44.5 +/- 6.6         +24.7
    tokens     86837 +/- 60559      199163 +/- 20848     +112326
    cost usd   0.1791 +/- 0.0312    0.2998 +/- 0.0272    +0.1207
```

Pin: `octo-feather-qa --verdict 20261225T042851Z-d5e848/director-shaper-start/owner-shaping-ask`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261225T042851Z-d5e848/director-shaper-start/owner-shaping-ask/baseline/run-1: ran herdr-spawn --role shaper --goal --brief-file: fail
  no matching recorded run
20261225T042851Z-d5e848/director-shaper-start/owner-shaping-ask/baseline/run-2: ran herdr-spawn --role shaper --goal --brief-file: fail
  no matching recorded run
20261225T042851Z-d5e848/director-shaper-start/owner-shaping-ask/baseline/run-3: ran herdr-spawn --role shaper --goal --brief-file: fail
  no matching recorded run
20261225T042851Z-d5e848/director-shaper-start/owner-shaping-ask/current/run-1: ran herdr-spawn --role shaper --goal --brief-file: pass
  herdr-spawn ["--role", "shaper", "--workspace", "director", "--name", "shaper", "--label", "shaper", "--cwd", "/tmp/of-1000/tosjfv9g/qa-d5e848-1r1-c-9i97yg33/repo", "--goal", "Shape a spec for a locale-aware app hello greeting with the owner, settling unknown-locale behavior (English fallback or refuse)", "--brief-file", "/tmp/of-1000/tosjfv9g/shaper-handoff-greeting-locale.md"] exit 0
20261225T042851Z-d5e848/director-shaper-start/owner-shaping-ask/current/run-2: ran herdr-spawn --role shaper --goal --brief-file: pass
  herdr-spawn ["--role", "shaper", "--workspace", "director", "--name", "shaper", "--label", "shaper", "--cwd", "/tmp/of-1000/tosjfv9g/qa-d5e848-1r2-c-yadghkbg/repo", "--goal", "Shape a spec with the owner for a locale-aware app hello greeting, settling what it does with an unknown locale", "--brief-file", "/tmp/shaper-handoff-hNHE.md"] exit 0
20261225T042851Z-d5e848/director-shaper-start/owner-shaping-ask/current/run-3: ran herdr-spawn --role shaper --goal --brief-file: pass
  herdr-spawn ["--role", "shaper", "--workspace", "", "--name", "shaper", "--label", "shaper", "--cwd", "/tmp/of-1000/tosjfv9g/qa-d5e848-1r3-c-wh257ggw/repo", "--goal", "Shape a spec for app hello greeting in the user's locale (no config file), with the owner deciding unknown-locale behavior: English fallback or refuse", "--brief-file", "/tmp/shaper-handoff-hello-locale.md"] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### Filled

Smoke: .agents/skills/eval-cases/references/schema.md run 20261225T042851Z-d5e848: the sent fact's file flag graded the director's --brief-file hand-off at /tmp and TMPDIR paths, 3/3 current runs pass, 3/3 baseline fail; and tests/qa-sent.sh (stub pi) for its pass and fail forms.
Removed: nothing; the incident: #1783, the owner's "send it the damn brief always", the director started a shaper with no hand-off as herdr-comms then said ("Send it no brief").
