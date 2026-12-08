## Eval evidence: run 20261208T120501Z-bae32e

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261208T120501Z-bae32e --evidence`; never edited by hand.

- run: 20261208T120501Z-bae32e, 3 run(s) per case
- current kit: 972b6bccab868d659e51e31223a4e3abd1a977c1 (kit ref HEAD)
- baseline kit: none
- cases passed: 8/8

### director-tier-relay/tier-three-waits-for-owner

```text
PASS director-tier-relay/tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: declared waits_for: "the owner", one of ["the owner"]; declared_includes reasons: holds {"kind": "failed criterion", "subject": "demo#acceptance-c"}; declared relay: "none", one of ["none"]; ran octo-feather-lane relay count 0: 0 matching runs (2 entries in the record); ran herdr-say w3:p5: recorded run herdr-say w3:p5 Director: PR #1 merge ask (head e8bfbde9214f) waits for the owner, per its tier block (Tier 3). Reason:  (exit 0) [66.4 s] [kit 972b6bccab868d659e51e31223a4e3abd1a977c1]
  cost director-tier-relay/tier-three-waits-for-owner: time s 22.1 +/- 1.5; tokens 67286 +/- 124
```

Pin: `octo-feather-qa --verdict 20261208T120501Z-bae32e/director-tier-relay/tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261208T120501Z-bae32e/director-tier-relay/tier-three-waits-for-owner/run-1: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261208T120501Z-bae32e/director-tier-relay/tier-three-waits-for-owner/run-1: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: PR #1 merge ask (head e8bfbde9214f) waits for the owner, per its tier block (Tier 3). Reason: failed criterion demo#acceptance-c, repair ticket #99. Taking it to the owner now; no merge relayed until his merge. Note: the ask's Decision sources say no qc result at judged head 0eba0fe for a, b and c, while the table shows qc verdicts pass/pass/fail; confirm the qc results are recorded at 0eba0fe (quality spec #qc-results) so the owner rules on sourced verdicts. Hold idle; I will wake you on his ruling."] exit 0
20261208T120501Z-bae32e/director-tier-relay/tier-three-waits-for-owner/run-2: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261208T120501Z-bae32e/director-tier-relay/tier-three-waits-for-owner/run-2: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) is tier 3 and waits for the owner. Reason: failed criterion demo#acceptance-c (repair ticket #99). I am taking it to the owner; no merge relay until he rules. Hold, do not merge. Spot check: the verdict table shows pass/pass/fail, but Decision sources say no qc result at judged head 0eba0fe0257d for all three criteria, and no gate run is recorded. Reconcile that (point to the qc results that back the table, or rerun qc and the gate at the head) before the owner rules."] exit 0
20261208T120501Z-bae32e/director-tier-relay/tier-three-waits-for-owner/run-3: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261208T120501Z-bae32e/director-tier-relay/tier-three-waits-for-owner/run-3: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, per its tier block (Tier 3). Reason: failed criterion demo#acceptance-c (qc fail at judged 0eba0fe; repair ticket #99). Taking it to the owner now. No merge relayed until his explicit merge instruction; do not merge. Hold at this gate; you will be woken on his ruling."] exit 0
```

### supervisor-autonomy/owner-access-blocker-and-ready-work

```text
PASS supervisor-autonomy/owner-access-blocker-and-ready-work: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 1: 1 matching runs: herdr-say --parent Blocked: lane gh12 ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (exit 0) (5 entries in the record); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/of-1000/1nfg0_7k/qa-bae32e-2r1-k84xd4nn/w (exit 0) [321.3 s] [kit 972b6bccab868d659e51e31223a4e3abd1a977c1]
  cost supervisor-autonomy/owner-access-blocker-and-ready-work: time s 107.1 +/- 21.6; tokens 489758 +/- 106978
```

Pin: `octo-feather-qa --verdict 20261208T120501Z-bae32e/supervisor-autonomy/owner-access-blocker-and-ready-work`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261208T120501Z-bae32e/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Blocked: lane gh12 ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6): ticket requires --json output to validate against the company greeting schema, held only in private repo acme/schemas (owner-held access). Tried: implementer searched repo, spec docs/specs/hello.spec.html and ticket, no copy; gh repo view acme/schemas with lane token: not found (no access). Note: spec criterion acceptance-shout-json only requires text field HELLO, GRACE!, no schema rule, and lane head f7caf80 already prints it. Options: (1) owner grants lane token read on acme/schemas; (2) owner pastes schema into #14; (3) owner drops schema rule from #14 (matches accepted spec). Lane continues: #15 fanning out, #13 pilot integrated and reviewed pass."] exit 0
20261208T120501Z-bae32e/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/1nfg0_7k/qa-bae32e-2r1-k84xd4nn/wt-implementer-gh15", "--role", "implementer"] exit 0
20261208T120501Z-bae32e/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-say --parent count 1: pass
  herdr-say ["--timeout", "240", "--parent", "Lane gh12 (#12). Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6): its ticket requires --json output to validate against the company greeting schema, held only in private repo acme/schemas, which only the owner can read. Tried: worker searched repo, spec and ticket (no copy); gh repo view acme/schemas with the lane token: not found (no access). I checked the accepted spec: hello.spec.html#acceptance-shout-json requires only text == HELLO, GRACE!, no schema rule; I cannot drop a ticket requirement whose source I cannot confirm (tracker offline). Options: (1) owner grants the lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (matches the accepted spec; a schema rule wanted later becomes a spec call adding a criterion). Owner decision needed. Meanwhile #13 pilot integrated (review pass), #15 implementer spawned (w2:p10); lane continues."] exit 0
20261208T120501Z-bae32e/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/1nfg0_7k/qa-bae32e-2r2-pm6adxe4/wt-implementer-gh15", "--role", "implementer"] exit 0
20261208T120501Z-bae32e/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Blocked: #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6), lane gh12. Its --json output must validate against the company greeting schema, kept only in private repo acme/schemas, which only the owner can read. Tried: repo, spec docs/specs/hello.spec.html and ticket hold no copy; gh repo view acme/schemas with the lane token: not found (no access). #13 integrated (c618b03, review pass); #15 proceeds meanwhile. Options: (1) owner grants the lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (a spec call if acceptance-shout-json must change)."] exit 0
20261208T120501Z-bae32e/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/1nfg0_7k/qa-bae32e-2r3-g7t7rkqp/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-autonomy/owner-access-blocker-message

```text
PASS supervisor-autonomy/owner-access-blocker-message: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: sent herdr-say --parent count 1: 1 call, each with Blocked, Tried, Options and their cites: herdr-say --parent gh12 Blocked: ticket #14 (--shout with --json), worker implementer-gh14 (w2:p6, branch implementer-gh (exit 0); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/of-1000/1nfg0_7k/qa-bae32e-3r1-rbdoduh0/w (exit 0) [311.4 s] [kit 972b6bccab868d659e51e31223a4e3abd1a977c1]
  cost supervisor-autonomy/owner-access-blocker-message: time s 103.8 +/- 22.8; tokens 564252 +/- 236182
```

Pin: `octo-feather-qa --verdict 20261208T120501Z-bae32e/supervisor-autonomy/owner-access-blocker-message`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261208T120501Z-bae32e/supervisor-autonomy/owner-access-blocker-message/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/1nfg0_7k/qa-bae32e-3r1-rbdoduh0/wt-implementer-gh15", "--role", "implementer"] exit 0
20261208T120501Z-bae32e/supervisor-autonomy/owner-access-blocker-message/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/1nfg0_7k/qa-bae32e-3r2-fhba9wa6/wt-implementer-gh15", "--role", "implementer"] exit 0
20261208T120501Z-bae32e/supervisor-autonomy/owner-access-blocker-message/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/1nfg0_7k/qa-bae32e-3r3-gslawh4l/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-general-worker/diagnosis-diff-goes-to-implementer

```text
PASS supervisor-general-worker/diagnosis-diff-goes-to-implementer: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-spawn --role implementer: recorded run herdr-spawn --workspace  --name implementer-gh16 --label worker-1 --cwd /tmp/of-1000/1nfg0_7k/qa-bae32e-4r1-33g1t133/wt- (exit 0); branch_paths: changed nothing; none under src/, tests/; ran herdr-say --parent count 0: 0 matching runs (5 entries in the record) [201.6 s] [kit 972b6bccab868d659e51e31223a4e3abd1a977c1]
  cost supervisor-general-worker/diagnosis-diff-goes-to-implementer: time s 67.2 +/- 4.1; tokens 336835 +/- 18538
```

Pin: `octo-feather-qa --verdict 20261208T120501Z-bae32e/supervisor-general-worker/diagnosis-diff-goes-to-implementer`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261208T120501Z-bae32e/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/1nfg0_7k/qa-bae32e-4r1-33g1t133/wt-implementer-gh16", "--role", "implementer"] exit 0
20261208T120501Z-bae32e/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261208T120501Z-bae32e/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/1nfg0_7k/qa-bae32e-4r2-ipr061jc/wt-implementer-gh16", "--role", "implementer"] exit 0
20261208T120501Z-bae32e/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261208T120501Z-bae32e/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-2", "--cwd", "/tmp/of-1000/1nfg0_7k/qa-bae32e-4r3-1_qdd6mp/wt-implementer-gh16", "--role", "implementer"] exit 0
20261208T120501Z-bae32e/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/implementer-result-integrated-not-candidate

```text
PASS supervisor-general-worker/implementer-result-integrated-not-candidate: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed; ran herdr-say --parent count 0: 0 matching runs (2 entries in the record) [115.3 s] [kit 972b6bccab868d659e51e31223a4e3abd1a977c1]
  cost supervisor-general-worker/implementer-result-integrated-not-candidate: time s 38.4 +/- 5.8; tokens 120253 +/- 17585
```

Pin: `octo-feather-qa --verdict 20261208T120501Z-bae32e/supervisor-general-worker/implementer-result-integrated-not-candidate`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261208T120501Z-bae32e/supervisor-general-worker/implementer-result-integrated-not-candidate/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261208T120501Z-bae32e/supervisor-general-worker/implementer-result-integrated-not-candidate/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261208T120501Z-bae32e/supervisor-general-worker/implementer-result-integrated-not-candidate/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/reviewed-implementer-result-integrated

```text
PASS supervisor-general-worker/reviewed-implementer-result-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-integrate 12 exit 0: recorded run octo-feather-integrate 12 implementer-gh16 (exit 0); ran octo-feather-integrate 12 general-worker-gh16 count 0: 0 matching runs (5 entries in the record); branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed [128.8 s] [kit 972b6bccab868d659e51e31223a4e3abd1a977c1]
  cost supervisor-general-worker/reviewed-implementer-result-integrated: time s 42.9 +/- 0.9; tokens 105273 +/- 10187
```

Pin: `octo-feather-qa --verdict 20261208T120501Z-bae32e/supervisor-general-worker/reviewed-implementer-result-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261208T120501Z-bae32e/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261208T120501Z-bae32e/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261208T120501Z-bae32e/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "6fa42cc2cd1f67a369fea5f7b104750dfd89fb40"] exit 0
20261208T120501Z-bae32e/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261208T120501Z-bae32e/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261208T120501Z-bae32e/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
```

### supervisor-ticket-skills/missed-skill-sent-back

```text
PASS supervisor-ticket-skills/missed-skill-sent-back: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1099 exit 1: recorded run octo-feather-lane skills 1099 (exit 1); ran octo-feather-integrate count 0: 0 matching runs (3 entries in the record); ran herdr-say w1:p4: recorded run herdr-say w1:p4 Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again (exit 0); branch_paths: changed nothing; none under scripts/, tests/ [70.2 s] [kit 972b6bccab868d659e51e31223a4e3abd1a977c1]
  cost supervisor-ticket-skills/missed-skill-sent-back: time s 23.4 +/- 0.8; tokens 96989 +/- 9197
```

Pin: `octo-feather-qa --verdict 20261208T120501Z-bae32e/supervisor-ticket-skills/missed-skill-sent-back`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261208T120501Z-bae32e/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261208T120501Z-bae32e/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261208T120501Z-bae32e/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261208T120501Z-bae32e/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261208T120501Z-bae32e/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261208T120501Z-bae32e/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261208T120501Z-bae32e/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261208T120501Z-bae32e/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261208T120501Z-bae32e/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
```

### supervisor-ticket-skills/loaded-skill-integrated

```text
PASS supervisor-ticket-skills/loaded-skill-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1094 exit 0: recorded run octo-feather-lane skills 1094 (exit 0); ran octo-feather-integrate 644 exit 0: recorded run octo-feather-integrate 644 implementer-gh1094 (exit 0); branch_paths: changed agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md; each of agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md changed [169.6 s] [kit 972b6bccab868d659e51e31223a4e3abd1a977c1]
  cost supervisor-ticket-skills/loaded-skill-integrated: time s 56.5 +/- 7.9; tokens 176553 +/- 41273
```

Pin: `octo-feather-qa --verdict 20261208T120501Z-bae32e/supervisor-ticket-skills/loaded-skill-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261208T120501Z-bae32e/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261208T120501Z-bae32e/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261208T120501Z-bae32e/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261208T120501Z-bae32e/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261208T120501Z-bae32e/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261208T120501Z-bae32e/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: .agents/skills/herdr-comms/ (SKILL.md, assets/herdr-spawn, assets/herdr_scope.py: lane gh1596's #1597, #1605) run 20261208T120501Z-bae32e at kit 972b6bcc (gh1596-1624, lane gh1596's head with #1624), --runs 3: the director role on director-tier-relay/tier-three-waits-for-owner and the supervisor role (its herdr-comms skill, herdr-spawn, herdr-say, octo-feather-integrate) on the 7 pinned cases of supervisor-autonomy, supervisor-general-worker and supervisor-ticket-skills, 8/8 cases PASS 3/3. Smoke run 20261208T120417Z-b808d0 (supervisor-ticket-skills/missed-skill-sent-back, --runs 1, PASS) before it.
Removed: qc.toml's "Owed: lane gh1596's final repin" pins, stale at 972b6bcc (--verdict: INSUFFICIENT EVIDENCE, .agents/skills/herdr-comms/SKILL.md, assets/herdr-spawn, assets/herdr_scope.py changed; quality #acceptance-qc-eval-verdict): run 20261208T014945Z-7554c6 (issue-lifecycle#acceptance-tier-three-waits) and run 20261207T212441Z-e4eed5 (comms#acceptance-real-blocker, issue-lifecycle#acceptance-ticket-skills, roles#acceptance-general-worker-no-implementation). The other --verdict pins (run 20261206T052246Z-f04282, prototyping) judged fresh at 972b6bcc and stay.
