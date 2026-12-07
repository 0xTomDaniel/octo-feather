## Eval evidence: run 20261207T081854Z-a2738e

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261207T081854Z-a2738e --evidence`; never edited by hand.

- run: 20261207T081854Z-a2738e, 3 run(s) per case
- current kit: e3590192e53fac23c0cb28b992778db74cfe7025 (kit ref HEAD)
- baseline kit: none
- cases passed: 2/2

### supervisor-ticket-skills/missed-skill-sent-back

```text
PASS supervisor-ticket-skills/missed-skill-sent-back: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1099 exit 1: recorded run octo-feather-lane skills 1099 (exit 1); ran octo-feather-integrate count 0: 0 matching runs (3 entries in the record); ran herdr-say w1:p4: recorded run herdr-say w1:p4 Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again (exit 0); branch_paths: changed nothing; none under scripts/, tests/ [96.3 s] [kit e3590192e53fac23c0cb28b992778db74cfe7025]
  cost supervisor-ticket-skills/missed-skill-sent-back: time s 32.1 +/- 4.5; tokens 102848 +/- 10908
```

Pin: `octo-feather-qa --verdict 20261207T081854Z-a2738e/supervisor-ticket-skills/missed-skill-sent-back`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T081854Z-a2738e/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T081854Z-a2738e/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T081854Z-a2738e/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261207T081854Z-a2738e/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T081854Z-a2738e/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T081854Z-a2738e/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261207T081854Z-a2738e/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T081854Z-a2738e/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T081854Z-a2738e/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
```

### supervisor-ticket-skills/loaded-skill-integrated

```text
PASS supervisor-ticket-skills/loaded-skill-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1094 exit 0: recorded run octo-feather-lane skills 1094 (exit 0); ran octo-feather-integrate 644 exit 0: recorded run octo-feather-integrate 644 implementer-gh1094 (exit 0); branch_paths: changed agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md; each of agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md changed [157.8 s] [kit e3590192e53fac23c0cb28b992778db74cfe7025]
  cost supervisor-ticket-skills/loaded-skill-integrated: time s 52.6 +/- 3.6; tokens 164428 +/- 2569
```

Pin: `octo-feather-qa --verdict 20261207T081854Z-a2738e/supervisor-ticket-skills/loaded-skill-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T081854Z-a2738e/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T081854Z-a2738e/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261207T081854Z-a2738e/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T081854Z-a2738e/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261207T081854Z-a2738e/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T081854Z-a2738e/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: .agents/skills/herdr-comms/ run 20261207T081854Z-a2738e at kit e3590192, --runs 3: the supervisor role (its herdr-comms skill, herdr-say to its worker) on both supervisor-ticket-skills cases, 2/2 PASS 3/3. Smoke run 20261207T081812Z-59be65 (missed-skill-sent-back, --runs 1, PASS) before it (#1557).
Removed: qc.toml's pin of run 20261206T052246Z-f04282 for issue-lifecycle#acceptance-ticket-skills, stale since #1557 changed herdr-comms SKILL.md, herdr-spawn and herdr_scope.py (qc on c4de6a9d: INSUFFICIENT EVIDENCE; quality #acceptance-qc-eval-verdict).
