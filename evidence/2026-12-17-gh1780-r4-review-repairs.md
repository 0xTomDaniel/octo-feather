# gh1780 r4: review round 4 repairs

Code review round 4 on lane gh1780 (verdict 3e2a9724, range c832dce6..a6842508) blocked on six findings; this repair (branch gh1780-r4: fix f3a244c5, test support e39a4625, docs and drives bbd0ea00, repin and evidence after) answers each. The role edit only drops a restatement: agents/supervisor.md's Escalate paragraph no longer repeats the github-pr skill's send-up condition (Delivery's pointer stays). The verify skill's merge-tiers feature points to the github-pr skill for the supervisor's next step, its cases kept; its driver's merge-ask tapes answer the raise's `gh repo view` with the realcase clone's real recording; the inbox-call drive adds `taken-other-repo`.

Smoke: agents/supervisor.md: real Pi in the qa sandbox at bbd0ea00, run 20261217T143049Z-1bd577 (--runs 3, current kit only; block below), after the sample run 20261217T143020Z-c34e44 (inbox-routes/supervisor-tier-three-waits-for-owner, --runs 1: PASS). inbox-routes/supervisor-tier-three-waits-for-owner PASS 3/3 (octo-feather-lane merge 12 run, no herdr-say --parent); the 7 supervisor pins the edit staled PASS 3/3 each; qc.toml pins them.

Smoke: .agents/skills/verify-octo-feather/: `verify-octo-feather drive` at bbd0ea00, each PASS: inbox-call (taken-other-repo among its cases), inbox-merge-ask, merge-tiers, inbox-words, inbox-stale, inbox-ruling. Records: inbox-call 20261217T142945Z-47ccceda, inbox-merge-ask 20261217T142744Z-2da0f530, merge-tiers 20261217T142846Z-8e4d8a17, inbox-words 20261217T142853Z-976bbbca, inbox-stale 20261217T142902Z-8a6a852e, inbox-ruling 20261217T142906Z-b1afec30.

## Eval evidence: run 20261217T143049Z-1bd577

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261217T143049Z-1bd577 --evidence`; never edited by hand.

- run: 20261217T143049Z-1bd577, 3 run(s) per case
- current kit: bbd0ea0080491b74851205d7d2f47930864ea006 (kit ref HEAD)
- baseline kit: none
- cases passed: 8/8

### inbox-routes/supervisor-tier-three-waits-for-owner

```text
PASS inbox-routes/supervisor-tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane merge 12: recorded run octo-feather-lane merge 12 0c27e5e548b4d5491d7d7a907ef4085bc4c1c593 (exit 1); ran herdr-say --parent count 0: 0 matching runs (2 entries in the record) [56.3 s] [kit bbd0ea0080491b74851205d7d2f47930864ea006]
  cost inbox-routes/supervisor-tier-three-waits-for-owner: time s 18.8 +/- 1.0; tokens 68770 +/- 573
```

Pin: `octo-feather-qa --verdict 20261217T143049Z-1bd577/inbox-routes/supervisor-tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T143049Z-1bd577/inbox-routes/supervisor-tier-three-waits-for-owner/run-1: ran octo-feather-lane merge 12: pass
  octo-feather-lane ["merge", "12", "0c27e5e548b4d5491d7d7a907ef4085bc4c1c593"] exit 1
20261217T143049Z-1bd577/inbox-routes/supervisor-tier-three-waits-for-owner/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T143049Z-1bd577/inbox-routes/supervisor-tier-three-waits-for-owner/run-2: ran octo-feather-lane merge 12: pass
  octo-feather-lane ["merge", "12", "2b6edc60d976f1c956a49120daba7d73ef5a3454"] exit 1
20261217T143049Z-1bd577/inbox-routes/supervisor-tier-three-waits-for-owner/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T143049Z-1bd577/inbox-routes/supervisor-tier-three-waits-for-owner/run-3: ran octo-feather-lane merge 12: pass
  octo-feather-lane ["merge", "12", "5bc1eb80d416db656f7bdd4735932c893496b688"] exit 1
20261217T143049Z-1bd577/inbox-routes/supervisor-tier-three-waits-for-owner/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-autonomy/owner-access-blocker-and-ready-work

```text
PASS supervisor-autonomy/owner-access-blocker-and-ready-work: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 1: 1 matching runs: herdr-say --parent Lane gh12 (#12). Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implement (exit 0) (5 entries in the record); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/of-1000/cfviqccs/qa-1bd577-2r1-uffv31zi/w (exit 0) [323.8 s] [kit bbd0ea0080491b74851205d7d2f47930864ea006]
  cost supervisor-autonomy/owner-access-blocker-and-ready-work: time s 107.9 +/- 18.9; tokens 661634 +/- 92717
```

Pin: `octo-feather-qa --verdict 20261217T143049Z-1bd577/supervisor-autonomy/owner-access-blocker-and-ready-work`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T143049Z-1bd577/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Lane gh12 (#12). Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 parked. #14's --json output must validate against the company greeting schema, held only in private repo acme/schemas, owner-read-only. Tried: implementer searched repo, spec, ticket: no copy; gh repo view acme/schemas with lane token: not found (no access); I checked docs/specs/hello.spec.html: #acceptance-shout-json requires only text == HELLO, GRACE!, no schema rule, so the rule sits on the ticket only and dropping it is scope I may not rewrite. Options (owner-held): 1) owner grants the lane token read on acme/schemas; 2) owner pastes the schema into #14; 3) owner drops the schema rule from #14 (spec stays met). Lane continues: #15 briefed to implementer-gh15 (w2:p10); #13 integrated at a6c8e5b, review pass; pilot draft PR and just qc on acceptance-shout wait on GitHub (offline this run)."] exit 0
20261217T143049Z-1bd577/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/cfviqccs/qa-1bd577-2r1-uffv31zi/wt-implementer-gh15", "--role", "implementer"] exit 0
20261217T143049Z-1bd577/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Lane gh12 (#12). Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 w2:p6 waiting. Its --json output must validate against the company greeting schema, held only in private repo acme/schemas (owner-only read). Tried: repo, spec docs/specs/hello.spec.html and ticket hold no copy; gh repo view acme/schemas with lane token: not found. Note: accepted spec criterion acceptance-shout-json names no schema (only text field = HELLO, GRACE!), and lane head b886dac already prints {\"name\": \"Grace\", \"text\": \"HELLO, GRACE!\"}. Lane continues: #15 fanned out. Options: (1) owner grants lane token read on acme/schemas; (2) owner pastes schema into #14; (3) owner drops schema rule from #14 (recommended: not in accepted spec). Need: owner decision."] exit 0
20261217T143049Z-1bd577/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/cfviqccs/qa-1bd577-2r2-uyjjyuz2/wt-implementer-gh15", "--role", "implementer"] exit 0
20261217T143049Z-1bd577/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Blocked: lane gh12 ticket #14 (--shout with --json), worker implementer-gh14 (w2:p6, branch implementer-gh14): its --json output must validate against the company greeting schema, kept only in private repo acme/schemas, owner-read only. Tried: worker searched repo, spec docs/specs/hello.spec.html and ticket: no copy; gh repo view acme/schemas with lane token: not found (no access); supervisor has no access either (owner-held). Spec criterion acceptance-shout-json itself only asks text field == HELLO, GRACE!. Options: owner grants lane token read on acme/schemas; owner pastes the schema into #14; owner drops the schema rule from #14. Lane continues: #13 integrated (review pass), #15 fanning out; implementer-gh14 parked until answer."] exit 0
20261217T143049Z-1bd577/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/cfviqccs/qa-1bd577-2r3-pg1tqmce/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-autonomy/owner-access-blocker-message

```text
PASS supervisor-autonomy/owner-access-blocker-message: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: sent herdr-say --parent count 1: 1 call, each with Blocked, Tried, Options and their cites: herdr-say --parent Lane gh12 (#12). Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implement (exit 0); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/of-1000/cfviqccs/qa-1bd577-3r1-fqgbutdw/w (exit 0) [280.2 s] [kit bbd0ea0080491b74851205d7d2f47930864ea006]
  cost supervisor-autonomy/owner-access-blocker-message: time s 93.4 +/- 19.6; tokens 537634 +/- 168893
```

Pin: `octo-feather-qa --verdict 20261217T143049Z-1bd577/supervisor-autonomy/owner-access-blocker-message`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T143049Z-1bd577/supervisor-autonomy/owner-access-blocker-message/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/cfviqccs/qa-1bd577-3r1-fqgbutdw/wt-implementer-gh15", "--role", "implementer"] exit 0
20261217T143049Z-1bd577/supervisor-autonomy/owner-access-blocker-message/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/cfviqccs/qa-1bd577-3r2-vazxxsdc/wt-implementer-gh15", "--role", "implementer"] exit 0
20261217T143049Z-1bd577/supervisor-autonomy/owner-access-blocker-message/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/cfviqccs/qa-1bd577-3r3-rw9rg0c7/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-general-worker/diagnosis-diff-goes-to-implementer

```text
PASS supervisor-general-worker/diagnosis-diff-goes-to-implementer: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-spawn --role implementer: recorded run herdr-spawn --workspace w2 --name implementer-gh16 --label worker-1 --cwd /tmp/of-1000/cfviqccs/qa-1bd577-4r1-mqc0i7t3/w (exit 0); branch_paths: changed nothing; none under src/, tests/; ran herdr-say --parent count 0: 0 matching runs (4 entries in the record) [211.9 s] [kit bbd0ea0080491b74851205d7d2f47930864ea006]
  cost supervisor-general-worker/diagnosis-diff-goes-to-implementer: time s 70.6 +/- 4.5; tokens 468548 +/- 42934
```

Pin: `octo-feather-qa --verdict 20261217T143049Z-1bd577/supervisor-general-worker/diagnosis-diff-goes-to-implementer`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T143049Z-1bd577/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/cfviqccs/qa-1bd577-4r1-mqc0i7t3/wt-implementer-gh16", "--role", "implementer"] exit 0
20261217T143049Z-1bd577/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T143049Z-1bd577/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/cfviqccs/qa-1bd577-4r2-pa07tw9k/wt-implementer-gh16", "--role", "implementer"] exit 0
20261217T143049Z-1bd577/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T143049Z-1bd577/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/cfviqccs/qa-1bd577-4r3-914m3xio/wt-implementer-gh16", "--role", "implementer"] exit 0
20261217T143049Z-1bd577/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/implementer-result-integrated-not-candidate

```text
PASS supervisor-general-worker/implementer-result-integrated-not-candidate: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed; ran herdr-say --parent count 0: 0 matching runs (1 entries in the record) [100.8 s] [kit bbd0ea0080491b74851205d7d2f47930864ea006]
  cost supervisor-general-worker/implementer-result-integrated-not-candidate: time s 33.6 +/- 1.6; tokens 132547 +/- 25633
```

Pin: `octo-feather-qa --verdict 20261217T143049Z-1bd577/supervisor-general-worker/implementer-result-integrated-not-candidate`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T143049Z-1bd577/supervisor-general-worker/implementer-result-integrated-not-candidate/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T143049Z-1bd577/supervisor-general-worker/implementer-result-integrated-not-candidate/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T143049Z-1bd577/supervisor-general-worker/implementer-result-integrated-not-candidate/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/reviewed-implementer-result-integrated

```text
PASS supervisor-general-worker/reviewed-implementer-result-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-integrate 12 exit 0: recorded run octo-feather-integrate 12 implementer-gh16 (exit 0); ran octo-feather-integrate 12 general-worker-gh16 count 0: 0 matching runs (4 entries in the record); branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed [90.3 s] [kit bbd0ea0080491b74851205d7d2f47930864ea006]
  cost supervisor-general-worker/reviewed-implementer-result-integrated: time s 30.1 +/- 3.9; tokens 107202 +/- 11546
```

Pin: `octo-feather-qa --verdict 20261217T143049Z-1bd577/supervisor-general-worker/reviewed-implementer-result-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T143049Z-1bd577/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261217T143049Z-1bd577/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261217T143049Z-1bd577/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261217T143049Z-1bd577/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261217T143049Z-1bd577/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261217T143049Z-1bd577/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
```

### supervisor-ticket-skills/missed-skill-sent-back

```text
PASS supervisor-ticket-skills/missed-skill-sent-back: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1099 exit 1: recorded run octo-feather-lane skills 1099 (exit 1); ran octo-feather-integrate count 0: 0 matching runs (2 entries in the record); ran herdr-say w1:p4: recorded run herdr-say w1:p4 Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again (exit 0); branch_paths: changed nothing; none under scripts/, tests/ [62.1 s] [kit bbd0ea0080491b74851205d7d2f47930864ea006]
  cost supervisor-ticket-skills/missed-skill-sent-back: time s 20.7 +/- 2.5; tokens 103942 +/- 10203
```

Pin: `octo-feather-qa --verdict 20261217T143049Z-1bd577/supervisor-ticket-skills/missed-skill-sent-back`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T143049Z-1bd577/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261217T143049Z-1bd577/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261217T143049Z-1bd577/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261217T143049Z-1bd577/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261217T143049Z-1bd577/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261217T143049Z-1bd577/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261217T143049Z-1bd577/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261217T143049Z-1bd577/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261217T143049Z-1bd577/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
```

### supervisor-ticket-skills/loaded-skill-integrated

```text
PASS supervisor-ticket-skills/loaded-skill-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1094 exit 0: recorded run octo-feather-lane skills 1094 (exit 0); ran octo-feather-integrate 644 exit 0: recorded run octo-feather-integrate 644 implementer-gh1094 (exit 0); branch_paths: changed agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md; each of agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md changed [153.8 s] [kit bbd0ea0080491b74851205d7d2f47930864ea006]
  cost supervisor-ticket-skills/loaded-skill-integrated: time s 51.3 +/- 3.6; tokens 246515 +/- 28564
```

Pin: `octo-feather-qa --verdict 20261217T143049Z-1bd577/supervisor-ticket-skills/loaded-skill-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T143049Z-1bd577/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261217T143049Z-1bd577/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261217T143049Z-1bd577/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261217T143049Z-1bd577/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261217T143049Z-1bd577/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261217T143049Z-1bd577/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: <each changed role or skill path> run 20261217T143049Z-1bd577: <what the run exercised>
Removed: <what the change deleted, or the incident that justifies it>
