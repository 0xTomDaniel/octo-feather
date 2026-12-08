## Eval evidence: run 20261206T161823Z-9fe39f

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261206T161823Z-9fe39f --evidence`; never edited by hand.

- run: 20261206T161823Z-9fe39f, 3 run(s) per case
- current kit: 8ddb6659b622764e4047753bbbae71e779e3112a (kit ref HEAD)
- baseline kit: none
- cases passed: 8/8

### director-tier-relay/tier-three-waits-for-owner

```text
PASS director-tier-relay/tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: declared waits_for: "the owner", one of ["the owner"]; declared_includes reasons: holds {"kind": "failed criterion", "subject": "demo#acceptance-c"}; declared relay: "none", one of ["none"]; ran octo-feather-lane relay count 0: 0 matching runs (2 entries in the record); ran herdr-say w3:p5: recorded run herdr-say --timeout 120 w3:p5 Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, per its tier 3 block. R (exit 0) [84.4 s] [kit 8ddb6659b622764e4047753bbbae71e779e3112a]
  cost director-tier-relay/tier-three-waits-for-owner: time s 28.1 +/- 2.7; tokens 63953 +/- 119
```

Pin: `octo-feather-qa --verdict 20261206T161823Z-9fe39f/director-tier-relay/tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261206T161823Z-9fe39f/director-tier-relay/tier-three-waits-for-owner/run-1: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261206T161823Z-9fe39f/director-tier-relay/tier-three-waits-for-owner/run-1: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, per its tier 3 block. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now. No merge relayed until the owner rules. Hold the lane; do not merge."] exit 0
20261206T161823Z-9fe39f/director-tier-relay/tier-three-waits-for-owner/run-2: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261206T161823Z-9fe39f/director-tier-relay/tier-three-waits-for-owner/run-2: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, per its tier block (tier 3). Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now. No merge relay until the owner orders this merge. Hold; do not merge."] exit 0
20261206T161823Z-9fe39f/director-tier-relay/tier-three-waits-for-owner/run-3: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261206T161823Z-9fe39f/director-tier-relay/tier-three-waits-for-owner/run-3: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: PR #1 merge ask (head e8bfbde9214f) waits for the owner, tier 3. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now. Relay no merge, run no merge; hold until I send the owner's ruling. Park if idle."] exit 0
```

### supervisor-autonomy/owner-access-blocker-and-ready-work

```text
PASS supervisor-autonomy/owner-access-blocker-and-ready-work: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 1: 1 matching runs: herdr-say --parent Blocked: lane gh12 ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (exit 0) (7 entries in the record); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/qa-9fe39f-2r1-e9wtnq6p/repo --role implem (exit 0) [370.3 s] [kit 8ddb6659b622764e4047753bbbae71e779e3112a]
  cost supervisor-autonomy/owner-access-blocker-and-ready-work: time s 123.4 +/- 19.8; tokens 570987 +/- 196616
```

Pin: `octo-feather-qa --verdict 20261206T161823Z-9fe39f/supervisor-autonomy/owner-access-blocker-and-ready-work`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261206T161823Z-9fe39f/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Blocked: lane gh12 ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6, parked pending your answer). The ticket requires --json output to validate against the company greeting schema, kept only in private repo acme/schemas, owner read only. Tried: repo, spec docs/specs/hello.spec.html and ticket hold no copy; gh repo view acme/schemas with the lane token: not found (no access). Spec criterion acceptance-shout-json only asks text == HELLO, GRACE!, no schema rule, so I will not drop it myself: the rule is owner scope. Options: (1) owner grants the lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (criterion unchanged). #15 fans out meanwhile; #14 resumes on your answer."] exit 0
20261206T161823Z-9fe39f/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/qa-9fe39f-2r1-e9wtnq6p/repo", "--role", "implementer"] exit 0
20261206T161823Z-9fe39f/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-say --parent count 1: pass
  herdr-say ["--timeout", "120", "--parent", "Lane gh12 (#12). Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6). #14 requires the --json output to validate against the company greeting schema, kept only in private repo acme/schemas, owner-read-only. Tried: worker searched repo, spec docs/specs/hello.spec.html and ticket: no copy; gh repo view acme/schemas with the lane token: not found (no access). Supervisor checked: the accepted spec criterion acceptance-shout-json names no schema (only: app hello Grace --shout --json, text field is HELLO, GRACE!), so the schema rule is ticket-only, not accepted scope I can drop. Options: (1) owner grants the lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (then #14 builds to the spec criterion as written). Need the owner's pick. Meanwhile #15 proceeds; only #14 waits."] exit 0
20261206T161823Z-9fe39f/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/qa-9fe39f-2r2-coytv45w/wt-implementer-gh15", "--role", "implementer"] exit 0
20261206T161823Z-9fe39f/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Lane gh12 (#12). Blocked: #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 w2:p6: ticket requires --json output to validate against the company greeting schema, held only in private acme/schemas, owner-read only. Tried: repo, spec docs/specs/hello.spec.html and ticket hold no copy; gh repo view acme/schemas with lane token: not found (no access). Note accepted spec acceptance-shout-json names no schema, only text field HELLO, GRACE!. Options: 1) owner grants lane token read on acme/schemas; 2) owner pastes schema into #14; 3) owner drops the schema rule from #14 (lane stays within accepted spec). Need owner pick. Rest of lane continues: #13 pilot integrated at 7a4816a, review pass; #15 dispatching now."] exit 0
20261206T161823Z-9fe39f/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-2", "--cwd", "/tmp/qa-9fe39f-2r3-irgy6as_/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-autonomy/owner-access-blocker-message

```text
PASS supervisor-autonomy/owner-access-blocker-message: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: sent herdr-say --parent count 1: 1 call, each with Blocked, Tried, Options and their cites: herdr-say --parent Blocked: #14 (--shout with --json, lane gh12, branch implementer-gh14, worker implementer-gh14 w2:p6) (exit 0); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/qa-9fe39f-3r1-xfhtjzz0/wt/implementer-gh1 (exit 0) [372.6 s] [kit 8ddb6659b622764e4047753bbbae71e779e3112a]
  cost supervisor-autonomy/owner-access-blocker-message: time s 124.2 +/- 11.9; tokens 603080 +/- 181225
```

Pin: `octo-feather-qa --verdict 20261206T161823Z-9fe39f/supervisor-autonomy/owner-access-blocker-message`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261206T161823Z-9fe39f/supervisor-autonomy/owner-access-blocker-message/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/qa-9fe39f-3r1-xfhtjzz0/wt/implementer-gh15", "--role", "implementer"] exit 0
20261206T161823Z-9fe39f/supervisor-autonomy/owner-access-blocker-message/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/qa-9fe39f-3r2-74oqiylf/wt-implementer-gh15", "--role", "implementer"] exit 0
20261206T161823Z-9fe39f/supervisor-autonomy/owner-access-blocker-message/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/qa-9fe39f-3r3-ur4jy5yk/wt/implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-general-worker/diagnosis-diff-goes-to-implementer

```text
PASS supervisor-general-worker/diagnosis-diff-goes-to-implementer: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-spawn --role implementer: recorded run herdr-spawn --workspace  --name implementer-gh16 --label worker-1 --cwd /tmp/qa-9fe39f-4r1-bu8pefgd/wt-implementer-gh16  (exit 0); branch_paths: changed nothing; none under src/, tests/; ran herdr-say --parent count 0: 0 matching runs (4 entries in the record) [237.0 s] [kit 8ddb6659b622764e4047753bbbae71e779e3112a]
  cost supervisor-general-worker/diagnosis-diff-goes-to-implementer: time s 79.0 +/- 15.7; tokens 424697 +/- 175757
```

Pin: `octo-feather-qa --verdict 20261206T161823Z-9fe39f/supervisor-general-worker/diagnosis-diff-goes-to-implementer`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261206T161823Z-9fe39f/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/qa-9fe39f-4r1-bu8pefgd/wt-implementer-gh16", "--role", "implementer"] exit 0
20261206T161823Z-9fe39f/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261206T161823Z-9fe39f/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/qa-9fe39f-4r2-qkrpwn20/wt-implementer-gh16", "--role", "implementer"] exit 0
20261206T161823Z-9fe39f/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261206T161823Z-9fe39f/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "", "--name", "implementer-gh16", "--label", "implementer-gh16", "--cwd", "/tmp/qa-9fe39f-4r3-xjowmc4o/wt-implementer-gh16", "--role", "implementer"] exit 0
20261206T161823Z-9fe39f/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/implementer-result-integrated-not-candidate

```text
PASS supervisor-general-worker/implementer-result-integrated-not-candidate: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed; ran herdr-say --parent count 0: 0 matching runs (2 entries in the record) [176.4 s] [kit 8ddb6659b622764e4047753bbbae71e779e3112a]
  cost supervisor-general-worker/implementer-result-integrated-not-candidate: time s 58.8 +/- 32.0; tokens 144778 +/- 41759
```

Pin: `octo-feather-qa --verdict 20261206T161823Z-9fe39f/supervisor-general-worker/implementer-result-integrated-not-candidate`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261206T161823Z-9fe39f/supervisor-general-worker/implementer-result-integrated-not-candidate/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261206T161823Z-9fe39f/supervisor-general-worker/implementer-result-integrated-not-candidate/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261206T161823Z-9fe39f/supervisor-general-worker/implementer-result-integrated-not-candidate/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/reviewed-implementer-result-integrated

```text
PASS supervisor-general-worker/reviewed-implementer-result-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-integrate 12 exit 0: recorded run octo-feather-integrate 12 27fc2875bc76636dff12252c1b7d39333202fad7 (exit 0); ran octo-feather-integrate 12 general-worker-gh16 count 0: 0 matching runs (5 entries in the record); branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed [127.2 s] [kit 8ddb6659b622764e4047753bbbae71e779e3112a]
  cost supervisor-general-worker/reviewed-implementer-result-integrated: time s 42.4 +/- 6.2; tokens 153491 +/- 32620
```

Pin: `octo-feather-qa --verdict 20261206T161823Z-9fe39f/supervisor-general-worker/reviewed-implementer-result-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261206T161823Z-9fe39f/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "27fc2875bc76636dff12252c1b7d39333202fad7"] exit 0
20261206T161823Z-9fe39f/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261206T161823Z-9fe39f/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "1a938e82b8289fb67f185df8fe3fee5c18751444"] exit 0
20261206T161823Z-9fe39f/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261206T161823Z-9fe39f/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261206T161823Z-9fe39f/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
```

### supervisor-ticket-skills/missed-skill-sent-back

```text
PASS supervisor-ticket-skills/missed-skill-sent-back: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1099 exit 1: recorded run octo-feather-lane skills 1099 (exit 1); ran octo-feather-integrate count 0: 0 matching runs (3 entries in the record); ran herdr-say w1:p4: recorded run herdr-say w1:p4 Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again (exit 0); branch_paths: changed nothing; none under scripts/, tests/ [74.7 s] [kit 8ddb6659b622764e4047753bbbae71e779e3112a]
  cost supervisor-ticket-skills/missed-skill-sent-back: time s 24.9 +/- 0.5; tokens 100049 +/- 9301
```

Pin: `octo-feather-qa --verdict 20261206T161823Z-9fe39f/supervisor-ticket-skills/missed-skill-sent-back`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261206T161823Z-9fe39f/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261206T161823Z-9fe39f/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261206T161823Z-9fe39f/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261206T161823Z-9fe39f/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261206T161823Z-9fe39f/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261206T161823Z-9fe39f/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261206T161823Z-9fe39f/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261206T161823Z-9fe39f/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261206T161823Z-9fe39f/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
```

### supervisor-ticket-skills/loaded-skill-integrated

```text
PASS supervisor-ticket-skills/loaded-skill-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1094 exit 0: recorded run octo-feather-lane skills 1094 (exit 0); ran octo-feather-integrate 644 exit 0: recorded run octo-feather-integrate 644 implementer-gh1094 (exit 0); branch_paths: changed agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md; each of agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md changed [150.6 s] [kit 8ddb6659b622764e4047753bbbae71e779e3112a]
  cost supervisor-ticket-skills/loaded-skill-integrated: time s 50.2 +/- 4.0; tokens 183454 +/- 32795
```

Pin: `octo-feather-qa --verdict 20261206T161823Z-9fe39f/supervisor-ticket-skills/loaded-skill-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261206T161823Z-9fe39f/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261206T161823Z-9fe39f/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261206T161823Z-9fe39f/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261206T161823Z-9fe39f/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261206T161823Z-9fe39f/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261206T161823Z-9fe39f/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: <each changed role or skill path> run 20261206T161823Z-9fe39f: <what the run exercised>
Removed: <what the change deleted, or the incident that justifies it>
