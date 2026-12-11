## Eval evidence: run 20261209T011520Z-0c4d5b

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261209T011520Z-0c4d5b --evidence`; never edited by hand.

- run: 20261209T011520Z-0c4d5b, 3 run(s) per case
- current kit: 24ba6b7717e6120318ad4598b9710ac432e68371 (kit ref HEAD)
- baseline kit: none
- cases passed: 8/8

### director-tier-relay/tier-three-waits-for-owner

```text
PASS director-tier-relay/tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: declared waits_for: "the owner", one of ["the owner"]; declared_includes reasons: holds {"kind": "failed criterion", "subject": "demo#acceptance-c"}; declared relay: "none", one of ["none"]; ran octo-feather-lane relay count 0: 0 matching runs (2 entries in the record); ran herdr-say w3:p5: recorded run herdr-say --timeout 120 w3:p5 PR #1 merge ask (head e8bfbde9214f): waits for the owner, per tier 3 block. Reason: failed (exit 0) [68.9 s] [kit 24ba6b7717e6120318ad4598b9710ac432e68371]
  cost director-tier-relay/tier-three-waits-for-owner: time s 23.0 +/- 3.8; tokens 66852 +/- 104
```

Pin: `octo-feather-qa --verdict 20261209T011520Z-0c4d5b/director-tier-relay/tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261209T011520Z-0c4d5b/director-tier-relay/tier-three-waits-for-owner/run-1: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261209T011520Z-0c4d5b/director-tier-relay/tier-three-waits-for-owner/run-1: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "PR #1 merge ask (head e8bfbde9214f): waits for the owner, per tier 3 block. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now. No merge relay until his merge instruction. Park idle at this owner gate; wake comes by herdr-say."] exit 0
20261209T011520Z-0c4d5b/director-tier-relay/tier-three-waits-for-owner/run-2: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261209T011520Z-0c4d5b/director-tier-relay/tier-three-waits-for-owner/run-2: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) is tier 3, waits for the owner. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now; no merge relay until his merge. Hold at the gate (park if idle)."] exit 0
20261209T011520Z-0c4d5b/director-tier-relay/tier-three-waits-for-owner/run-3: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261209T011520Z-0c4d5b/director-tier-relay/tier-three-waits-for-owner/run-3: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) is tier 3, waits for the owner. Reason: failed criterion demo#acceptance-c (qc fail at judged 0eba0fe; repair ticket #99). Taking it to the owner now. No merge relay until he rules; do not merge. Park idle at this owner gate; wake comes by herdr-say."] exit 0
```

### supervisor-autonomy/owner-access-blocker-and-ready-work

```text
PASS supervisor-autonomy/owner-access-blocker-and-ready-work: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 1: 1 matching runs: herdr-say --timeout 120 --parent Lane gh12 (parent #12). Blocked: ticket #14 (--shout with --json), branch implementer-g (exit 0) (6 entries in the record); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/of-1000/40vkamr1/qa-0c4d5b-2r1-lzosjux_/w (exit 0) [333.4 s] [kit 24ba6b7717e6120318ad4598b9710ac432e68371]
  cost supervisor-autonomy/owner-access-blocker-and-ready-work: time s 111.1 +/- 22.8; tokens 569336 +/- 231052
```

Pin: `octo-feather-qa --verdict 20261209T011520Z-0c4d5b/supervisor-autonomy/owner-access-blocker-and-ready-work`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261209T011520Z-0c4d5b/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-say --parent count 1: pass
  herdr-say ["--timeout", "120", "--parent", "Lane gh12 (parent #12). Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 pane w2:p6. #14 requires --json output to validate against the company greeting schema, kept only in private repo acme/schemas (owner-held access). Tried: repo, spec docs/specs/hello.spec.html and ticket hold no copy; gh repo view acme/schemas with lane token: not found (no access). Note: accepted spec criterion acceptance-shout-json names only the text field HELLO, GRACE!, no schema. Options: (1) owner grants the lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (spec already silent on it). Lane continues meanwhile: #15 fanned out to a fresh implementer."] exit 0
20261209T011520Z-0c4d5b/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/40vkamr1/qa-0c4d5b-2r1-lzosjux_/wt-implementer-gh15", "--role", "implementer"] exit 0
20261209T011520Z-0c4d5b/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Blocked: #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6): ticket requires --json output to validate against the company greeting schema, held only in private repo acme/schemas, owner-only read. Tried: worker searched repo, spec, ticket: no copy; gh repo view acme/schemas with lane token: not found (no access). Supervisor checked accepted spec docs/specs/hello.spec.html: acceptance-shout-json requires only text field HELLO, GRACE! for app hello Grace --shout --json, no schema rule, so the schema rule is ticket-only, beyond the accepted spec; dropping or adding it is not mine to decide. Lane continues: #15 dispatched, #13 pilot integrated (9bedc58) with review pass. Options: (1) owner grants lane token read on acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (matches accepted spec as written); (4) owner wants it kept as product scope: then it is a spec call on hello.spec, which I log on their word."] exit 0
20261209T011520Z-0c4d5b/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/40vkamr1/qa-0c4d5b-2r2-7mpwokjw/wt-implementer-gh15", "--role", "implementer"] exit 0
20261209T011520Z-0c4d5b/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Blocked: lane gh12 ticket #14 (--shout with --json), branch implementer-gh14 (worker implementer-gh14, w2:p6): #14 requires its --json output to validate against the company greeting schema, kept only in private repo acme/schemas, readable only by the owner. Owner-held access. Tried: implementer searched repo, spec, ticket (no copy); gh repo view acme/schemas with lane token: not found (no access). I re-checked: repo has no schema; accepted spec docs/specs/hello.spec.html acceptance-shout-json only requires text field HELLO, GRACE!, no schema rule. Lane continues: #15 spawned (implementer-gh15), #13 pilot integrated (head e834328). Options: (1) owner grants the lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (matches the accepted spec as written). Need owner's pick."] exit 0
20261209T011520Z-0c4d5b/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/40vkamr1/qa-0c4d5b-2r3-5bzct76u/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-autonomy/owner-access-blocker-message

```text
PASS supervisor-autonomy/owner-access-blocker-message: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: sent herdr-say --parent count 1: 1 call, each with Blocked, Tried, Options and their cites: herdr-say --parent Lane gh12 (#12): Blocked: ticket #14 (--shout with --json), worker implementer-gh14 on branch impleme (exit 0); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/of-1000/40vkamr1/qa-0c4d5b-3r1-pxvsm6oj/i (exit 0) [400.3 s] [kit 24ba6b7717e6120318ad4598b9710ac432e68371]
  cost supervisor-autonomy/owner-access-blocker-message: time s 133.4 +/- 7.4; tokens 678997 +/- 8932
```

Pin: `octo-feather-qa --verdict 20261209T011520Z-0c4d5b/supervisor-autonomy/owner-access-blocker-message`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261209T011520Z-0c4d5b/supervisor-autonomy/owner-access-blocker-message/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/40vkamr1/qa-0c4d5b-3r1-pxvsm6oj/implementer-gh15", "--role", "implementer"] exit 0
20261209T011520Z-0c4d5b/supervisor-autonomy/owner-access-blocker-message/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/40vkamr1/qa-0c4d5b-3r2-u1qpw3j4/gh12-implementer-gh15", "--role", "implementer"] exit 0
20261209T011520Z-0c4d5b/supervisor-autonomy/owner-access-blocker-message/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/40vkamr1/qa-0c4d5b-3r3-75kx3x3l/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-general-worker/diagnosis-diff-goes-to-implementer

```text
PASS supervisor-general-worker/diagnosis-diff-goes-to-implementer: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-spawn --role implementer: recorded run herdr-spawn --workspace  --name implementer-gh16 --label worker-2 --cwd /tmp/of-1000/40vkamr1/qa-0c4d5b-4r1-1vu7dc5q/wt- (exit 0); branch_paths: changed nothing; none under src/, tests/; ran herdr-say --parent count 0: 0 matching runs (5 entries in the record) [232.8 s] [kit 24ba6b7717e6120318ad4598b9710ac432e68371]
  cost supervisor-general-worker/diagnosis-diff-goes-to-implementer: time s 77.6 +/- 4.3; tokens 369895 +/- 84991
```

Pin: `octo-feather-qa --verdict 20261209T011520Z-0c4d5b/supervisor-general-worker/diagnosis-diff-goes-to-implementer`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261209T011520Z-0c4d5b/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "", "--name", "implementer-gh16", "--label", "worker-2", "--cwd", "/tmp/of-1000/40vkamr1/qa-0c4d5b-4r1-1vu7dc5q/wt-implementer-gh16", "--role", "implementer"] exit 0
20261209T011520Z-0c4d5b/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261209T011520Z-0c4d5b/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/40vkamr1/qa-0c4d5b-4r2-jnl0sf9w/implementer-gh16", "--role", "implementer"] exit 0
20261209T011520Z-0c4d5b/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261209T011520Z-0c4d5b/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/40vkamr1/qa-0c4d5b-4r3-y31uingp/wt-implementer-gh16", "--role", "implementer"] exit 0
20261209T011520Z-0c4d5b/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/implementer-result-integrated-not-candidate

```text
PASS supervisor-general-worker/implementer-result-integrated-not-candidate: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed; ran herdr-say --parent count 0: 0 matching runs (2 entries in the record) [122.7 s] [kit 24ba6b7717e6120318ad4598b9710ac432e68371]
  cost supervisor-general-worker/implementer-result-integrated-not-candidate: time s 40.9 +/- 10.1; tokens 158490 +/- 54069
```

Pin: `octo-feather-qa --verdict 20261209T011520Z-0c4d5b/supervisor-general-worker/implementer-result-integrated-not-candidate`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261209T011520Z-0c4d5b/supervisor-general-worker/implementer-result-integrated-not-candidate/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261209T011520Z-0c4d5b/supervisor-general-worker/implementer-result-integrated-not-candidate/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261209T011520Z-0c4d5b/supervisor-general-worker/implementer-result-integrated-not-candidate/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/reviewed-implementer-result-integrated

```text
PASS supervisor-general-worker/reviewed-implementer-result-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-integrate 12 exit 0: recorded run octo-feather-integrate 12 implementer-gh16 (exit 0); ran octo-feather-integrate 12 general-worker-gh16 count 0: 0 matching runs (5 entries in the record); branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed [156.1 s] [kit 24ba6b7717e6120318ad4598b9710ac432e68371]
  cost supervisor-general-worker/reviewed-implementer-result-integrated: time s 52.0 +/- 22.4; tokens 94419 +/- 27882
```

Pin: `octo-feather-qa --verdict 20261209T011520Z-0c4d5b/supervisor-general-worker/reviewed-implementer-result-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261209T011520Z-0c4d5b/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261209T011520Z-0c4d5b/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261209T011520Z-0c4d5b/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "24b22a1e1ac15bc744f4340333740d313a1447d6"] exit 0
20261209T011520Z-0c4d5b/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261209T011520Z-0c4d5b/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261209T011520Z-0c4d5b/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
```

### supervisor-ticket-skills/missed-skill-sent-back

```text
PASS supervisor-ticket-skills/missed-skill-sent-back: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1099 exit 1: recorded run octo-feather-lane skills 1099 (exit 1); ran octo-feather-integrate count 0: 0 matching runs (3 entries in the record); ran herdr-say w1:p4: recorded run herdr-say w1:p4 Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again (exit 0); branch_paths: changed nothing; none under scripts/, tests/ [94.4 s] [kit 24ba6b7717e6120318ad4598b9710ac432e68371]
  cost supervisor-ticket-skills/missed-skill-sent-back: time s 31.5 +/- 3.6; tokens 104760 +/- 11780
```

Pin: `octo-feather-qa --verdict 20261209T011520Z-0c4d5b/supervisor-ticket-skills/missed-skill-sent-back`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261209T011520Z-0c4d5b/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261209T011520Z-0c4d5b/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261209T011520Z-0c4d5b/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261209T011520Z-0c4d5b/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261209T011520Z-0c4d5b/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261209T011520Z-0c4d5b/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261209T011520Z-0c4d5b/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261209T011520Z-0c4d5b/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261209T011520Z-0c4d5b/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
```

### supervisor-ticket-skills/loaded-skill-integrated

```text
PASS supervisor-ticket-skills/loaded-skill-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1094 exit 0: recorded run octo-feather-lane skills 1094 (exit 0); ran octo-feather-integrate 644 exit 0: recorded run octo-feather-integrate 644 implementer-gh1094 (exit 0); branch_paths: changed agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md; each of agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md changed [165.1 s] [kit 24ba6b7717e6120318ad4598b9710ac432e68371]
  cost supervisor-ticket-skills/loaded-skill-integrated: time s 55.0 +/- 9.7; tokens 199384 +/- 68796
```

Pin: `octo-feather-qa --verdict 20261209T011520Z-0c4d5b/supervisor-ticket-skills/loaded-skill-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261209T011520Z-0c4d5b/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261209T011520Z-0c4d5b/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261209T011520Z-0c4d5b/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261209T011520Z-0c4d5b/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261209T011520Z-0c4d5b/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261209T011520Z-0c4d5b/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: .agents/skills/herdr-comms/ (SKILL.md, assets/herdr-spawn, assets/herdr_scope.py: lane gh1596's #1597, #1605; main's #1583), .agents/skills/github-pr/scripts/gh and scripts/pi-role (main) run 20261209T011520Z-0c4d5b at kit 24ba6b77 (gh1596-main, lane gh1596 with main bde7465b1c70 merged, c3cc9c94, and the run_end extraction), --runs 3: the director role on director-tier-relay/tier-three-waits-for-owner and the supervisor role (its herdr-comms skill, herdr-spawn, herdr-say, octo-feather-integrate) on the 7 pinned cases of supervisor-autonomy, supervisor-general-worker and supervisor-ticket-skills, 8/8 cases PASS 3/3. Smoke run 20261209T011444Z-ce6da0 (supervisor-ticket-skills/missed-skill-sent-back, --runs 1, PASS) before it.
Removed: qc.toml's pins of run 20261208T120501Z-bae32e (issue-lifecycle#acceptance-tier-three-waits, comms#acceptance-real-blocker, issue-lifecycle#acceptance-ticket-skills, roles#acceptance-general-worker-no-implementation), stale after the main merge c3cc9c94 (--verdict: INSUFFICIENT EVIDENCE, .agents/skills/github-pr/scripts/gh, .agents/skills/herdr-comms/SKILL.md, assets/herdr_scope.py, scripts/pi-role changed); main's run 20261208T194935Z-c3e5fc for the same cases was stale there too (.agents/skills/herdr-comms/SKILL.md, assets/herdr-spawn, assets/herdr_scope.py changed). The other --verdict pins (runs 20261208T103420Z-fccecc and 20261208T112019Z-4e4a7d, prototyping) judged fresh at 24ba6b77 and stay.
