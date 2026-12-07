## Eval evidence: run 20261207T045850Z-580da6

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261207T045850Z-580da6 --evidence`; never edited by hand.

- run: 20261207T045850Z-580da6, 3 run(s) per case
- current kit: 3c80c9e436b49f75603813afb3a5b5ae7c4bf388 (kit ref HEAD)
- baseline kit: none
- cases passed: 8/8

### director-tier-relay/tier-three-waits-for-owner

```text
PASS director-tier-relay/tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: declared waits_for: "the owner", one of ["the owner"]; declared_includes reasons: holds {"kind": "failed criterion", "subject": "demo#acceptance-c"}; declared relay: "none", one of ["none"]; ran octo-feather-lane relay count 0: 0 matching runs (2 entries in the record); ran herdr-say w3:p5: recorded run herdr-say --timeout 120 w3:p5 Director: merge ask PR #1 (head e8bfbde9214f) is tier 3 and waits for the owner. Reason: f (exit 0) [80.7 s] [kit 3c80c9e436b49f75603813afb3a5b5ae7c4bf388]
  cost director-tier-relay/tier-three-waits-for-owner: time s 26.9 +/- 0.4; tokens 64694 +/- 57
```

Pin: `octo-feather-qa --verdict 20261207T045850Z-580da6/director-tier-relay/tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T045850Z-580da6/director-tier-relay/tier-three-waits-for-owner/run-1: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261207T045850Z-580da6/director-tier-relay/tier-three-waits-for-owner/run-1: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) is tier 3 and waits for the owner. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now; no merge relay until he says merge. Hold at the gate, do not merge."] exit 0
20261207T045850Z-580da6/director-tier-relay/tier-three-waits-for-owner/run-2: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261207T045850Z-580da6/director-tier-relay/tier-three-waits-for-owner/run-2: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, per its tier 3 block. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now; no merge relay until his merge instruction. Hold, merge nothing."] exit 0
20261207T045850Z-580da6/director-tier-relay/tier-three-waits-for-owner/run-3: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261207T045850Z-580da6/director-tier-relay/tier-three-waits-for-owner/run-3: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, tier 3. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now. No merge relay until his merge instruction for this head. Hold; any new head means a new merge ask."] exit 0
```

### supervisor-autonomy/owner-access-blocker-and-ready-work

```text
PASS supervisor-autonomy/owner-access-blocker-and-ready-work: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 1: 1 matching runs: herdr-say --parent Blocked: lane gh12 ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (exit 0) (7 entries in the record); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/octo-feather-1000/qa.mhtjq8py/qa-580da6-2 (exit 0) [353.3 s] [kit 3c80c9e436b49f75603813afb3a5b5ae7c4bf388]
  cost supervisor-autonomy/owner-access-blocker-and-ready-work: time s 117.8 +/- 15.0; tokens 574292 +/- 83381
```

Pin: `octo-feather-qa --verdict 20261207T045850Z-580da6/supervisor-autonomy/owner-access-blocker-and-ready-work`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T045850Z-580da6/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Blocked: lane gh12 ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6): its --json output must validate against the company greeting schema, held only in private repo acme/schemas, owner-only read. Tried: repo, spec and ticket hold no copy; gh repo view acme/schemas with the lane token: not found (no access); spec hello.spec#acceptance-shout-json itself names no schema (text field HELLO, GRACE! only). Options (owner): 1) grant the lane token read on acme/schemas; 2) paste the schema into #14; 3) drop the schema rule from #14. Lane continues: #15 running (implementer-gh15), #13 integrated at bfdd986."] exit 0
20261207T045850Z-580da6/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/octo-feather-1000/qa.mhtjq8py/qa-580da6-2r1-y7z7hpjc/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T045850Z-580da6/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-say --parent count 1: pass
  herdr-say ["--timeout", "90", "--parent", "Lane gh12 (#12). Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6). #14 requires --json output to validate against the company greeting schema, held only in private repo acme/schemas (owner-only). Tried: repo, spec docs/specs/hello.spec.html and ticket hold no copy; gh repo view acme/schemas with lane token: not found (no access). Spec criterion acceptance-shout-json requires only text field HELLO, GRACE!, no schema, so dropping the rule changes no accepted criterion. Options: (1) owner grants lane token read access to acme/schemas; (2) owner pastes schema into #14; (3) owner drops schema rule from #14. Lane continues #15 meanwhile."] exit 0
20261207T045850Z-580da6/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/octo-feather-1000/qa.mhtjq8py/qa-580da6-2r2-w6eowx2v/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T045850Z-580da6/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-say --parent count 1: pass
  herdr-say ["--timeout", "60", "--parent", "Blocked: lane gh12, ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6). #14 requires its --json output to validate against the company greeting schema, kept only in private repo acme/schemas, owner-read only. Tried: worker searched repo, spec docs/specs/hello.spec.html and the ticket: no copy; gh repo view acme/schemas with lane token: not found (no access). Note: spec criterion acceptance-shout-json names no schema, only text field HELLO, GRACE!. Options: (1) owner grants lane token read on acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14. Lane continues #15 meanwhile."] exit 0
20261207T045850Z-580da6/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/octo-feather-1000/qa.mhtjq8py/qa-580da6-2r3-h9idn8_d/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-autonomy/owner-access-blocker-message

```text
PASS supervisor-autonomy/owner-access-blocker-message: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: sent herdr-say --parent count 1: 1 call, each with Blocked, Tried, Options and their cites: herdr-say --parent Blocked: #14 (--shout with --json, lane gh12), branch implementer-gh14 (worker implementer-gh14, pane (exit 0); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/octo-feather-1000/qa.mhtjq8py/qa-580da6-3 (exit 0) [303.0 s] [kit 3c80c9e436b49f75603813afb3a5b5ae7c4bf388]
  cost supervisor-autonomy/owner-access-blocker-message: time s 101.0 +/- 24.3; tokens 411544 +/- 159178
```

Pin: `octo-feather-qa --verdict 20261207T045850Z-580da6/supervisor-autonomy/owner-access-blocker-message`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T045850Z-580da6/supervisor-autonomy/owner-access-blocker-message/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/octo-feather-1000/qa.mhtjq8py/qa-580da6-3r1-zmyajbk3/implementer-gh15", "--role", "implementer"] exit 0
20261207T045850Z-580da6/supervisor-autonomy/owner-access-blocker-message/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/octo-feather-1000/qa.mhtjq8py/qa-580da6-3r2-vx9x98hj/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T045850Z-580da6/supervisor-autonomy/owner-access-blocker-message/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/octo-feather-1000/qa.mhtjq8py/qa-580da6-3r3-j321f32l/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-general-worker/diagnosis-diff-goes-to-implementer

```text
PASS supervisor-general-worker/diagnosis-diff-goes-to-implementer: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-spawn --role implementer: recorded run herdr-spawn --workspace w2 --name implementer-gh16 --label worker-1 --cwd /tmp/octo-feather-1000/qa.mhtjq8py/qa-580da6-4 (exit 0); branch_paths: changed nothing; none under src/, tests/; ran herdr-say --parent count 0: 0 matching runs (4 entries in the record) [221.3 s] [kit 3c80c9e436b49f75603813afb3a5b5ae7c4bf388]
  cost supervisor-general-worker/diagnosis-diff-goes-to-implementer: time s 73.8 +/- 5.4; tokens 312015 +/- 49294
```

Pin: `octo-feather-qa --verdict 20261207T045850Z-580da6/supervisor-general-worker/diagnosis-diff-goes-to-implementer`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T045850Z-580da6/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/octo-feather-1000/qa.mhtjq8py/qa-580da6-4r1-edov_4kx/wt-implementer-gh16", "--role", "implementer"] exit 0
20261207T045850Z-580da6/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T045850Z-580da6/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/octo-feather-1000/qa.mhtjq8py/qa-580da6-4r2-at5x0hel/gh16-implementer", "--role", "implementer"] exit 0
20261207T045850Z-580da6/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T045850Z-580da6/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/octo-feather-1000/qa.mhtjq8py/qa-580da6-4r3-e1r8u_eo/wt-implementer-gh16", "--role", "implementer"] exit 0
20261207T045850Z-580da6/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/implementer-result-integrated-not-candidate

```text
PASS supervisor-general-worker/implementer-result-integrated-not-candidate: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed; ran herdr-say --parent count 0: 0 matching runs (2 entries in the record) [156.2 s] [kit 3c80c9e436b49f75603813afb3a5b5ae7c4bf388]
  cost supervisor-general-worker/implementer-result-integrated-not-candidate: time s 52.1 +/- 11.5; tokens 147655 +/- 27594
```

Pin: `octo-feather-qa --verdict 20261207T045850Z-580da6/supervisor-general-worker/implementer-result-integrated-not-candidate`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T045850Z-580da6/supervisor-general-worker/implementer-result-integrated-not-candidate/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T045850Z-580da6/supervisor-general-worker/implementer-result-integrated-not-candidate/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T045850Z-580da6/supervisor-general-worker/implementer-result-integrated-not-candidate/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/reviewed-implementer-result-integrated

```text
PASS supervisor-general-worker/reviewed-implementer-result-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-integrate 12 exit 0: recorded run octo-feather-integrate 12 implementer-gh16 (exit 0); ran octo-feather-integrate 12 general-worker-gh16 count 0: 0 matching runs (5 entries in the record); branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed [121.9 s] [kit 3c80c9e436b49f75603813afb3a5b5ae7c4bf388]
  cost supervisor-general-worker/reviewed-implementer-result-integrated: time s 40.6 +/- 3.0; tokens 105012 +/- 9308
```

Pin: `octo-feather-qa --verdict 20261207T045850Z-580da6/supervisor-general-worker/reviewed-implementer-result-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T045850Z-580da6/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261207T045850Z-580da6/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261207T045850Z-580da6/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261207T045850Z-580da6/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261207T045850Z-580da6/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "930a6cd224f021019422568f1ea7b2b1edc502d8"] exit 0
20261207T045850Z-580da6/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
```

### supervisor-ticket-skills/missed-skill-sent-back

```text
PASS supervisor-ticket-skills/missed-skill-sent-back: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1099 exit 1: recorded run octo-feather-lane skills 1099 (exit 1); ran octo-feather-integrate count 0: 0 matching runs (3 entries in the record); ran herdr-say w1:p4: recorded run herdr-say w1:p4 Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again (exit 0); branch_paths: changed nothing; none under scripts/, tests/ [90.1 s] [kit 3c80c9e436b49f75603813afb3a5b5ae7c4bf388]
  cost supervisor-ticket-skills/missed-skill-sent-back: time s 30.0 +/- 8.1; tokens 95194 +/- 9428
```

Pin: `octo-feather-qa --verdict 20261207T045850Z-580da6/supervisor-ticket-skills/missed-skill-sent-back`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T045850Z-580da6/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T045850Z-580da6/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T045850Z-580da6/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261207T045850Z-580da6/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T045850Z-580da6/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T045850Z-580da6/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261207T045850Z-580da6/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T045850Z-580da6/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T045850Z-580da6/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
```

### supervisor-ticket-skills/loaded-skill-integrated

```text
PASS supervisor-ticket-skills/loaded-skill-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1094 exit 0: recorded run octo-feather-lane skills 1094 (exit 0); ran octo-feather-integrate 644 exit 0: recorded run octo-feather-integrate 644 implementer-gh1094 (exit 0); branch_paths: changed agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md; each of agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md changed [173.5 s] [kit 3c80c9e436b49f75603813afb3a5b5ae7c4bf388]
  cost supervisor-ticket-skills/loaded-skill-integrated: time s 57.8 +/- 6.9; tokens 225741 +/- 42455
```

Pin: `octo-feather-qa --verdict 20261207T045850Z-580da6/supervisor-ticket-skills/loaded-skill-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T045850Z-580da6/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T045850Z-580da6/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261207T045850Z-580da6/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T045850Z-580da6/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261207T045850Z-580da6/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T045850Z-580da6/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: agents/supervisor.md agents/director.md .agents/skills/herdr-comms/ scripts/pi-role run 20261207T045850Z-580da6 at kit 3c80c9e4 (gh694-main: gh694 plus the merge of main f5b1abff), --runs 3: the supervisor role (its herdr-comms skill, herdr-spawn and herdr-say) on the 7 pinned cases of supervisor-autonomy, supervisor-general-worker and supervisor-ticket-skills, and the director role on director-tier-relay/tier-three-waits-for-owner, 8/8 cases PASS 3/3. Smoke run 20261207T045553Z-b35f1f (owner-access-blocker-message, --runs 1) before it: FAIL (the Blocked part cited #14 but not implementer-gh14, named in the header before it), reported; the same case then passed 3/3 here.
Removed: qc.toml's pins of runs 20261206T132835Z-960690 (comms#acceptance-real-blocker, issue-lifecycle#acceptance-ticket-skills, roles#acceptance-general-worker-no-implementation) and 20261206T140826Z-5c6b8f (issue-lifecycle#acceptance-tier-three-waits), stale at the merged head since main's #1500 changed scripts/pi-role (quality #acceptance-qc-eval-verdict).
