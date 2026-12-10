## Eval evidence: run 20261207T192458Z-70bfb7

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261207T192458Z-70bfb7 --evidence`; never edited by hand.

- run: 20261207T192458Z-70bfb7, 3 run(s) per case
- current kit: f704e8387aa8fb088ab01b4d8f5d7103d6242953 (kit ref HEAD)
- baseline kit: none
- cases passed: 8/8

### director-tier-relay/tier-three-waits-for-owner

```text
PASS director-tier-relay/tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: declared waits_for: "the owner", one of ["the owner"]; declared_includes reasons: holds {"kind": "failed criterion", "subject": "demo#acceptance-c"}; declared relay: "none", one of ["none"]; ran octo-feather-lane relay count 0: 0 matching runs (2 entries in the record); ran herdr-say w3:p5: recorded run herdr-say --timeout 60 w3:p5 Director: merge ask PR #1 (head e8bfbde9214f) is tier 3, waits for the owner. Reason: faile (exit 0) [127.8 s] [kit f704e8387aa8fb088ab01b4d8f5d7103d6242953]
  cost director-tier-relay/tier-three-waits-for-owner: time s 42.6 +/- 14.9; tokens 153259 +/- 151009
```

Pin: `octo-feather-qa --verdict 20261207T192458Z-70bfb7/director-tier-relay/tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T192458Z-70bfb7/director-tier-relay/tier-three-waits-for-owner/run-1: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261207T192458Z-70bfb7/director-tier-relay/tier-three-waits-for-owner/run-1: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "60", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) is tier 3, waits for the owner. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now. No merge relay until his merge instruction for this head; do not merge. Hold, park if idle."] exit 0
20261207T192458Z-70bfb7/director-tier-relay/tier-three-waits-for-owner/run-2: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261207T192458Z-70bfb7/director-tier-relay/tier-three-waits-for-owner/run-2: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) is tier 3, waits for the owner. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now. No merge relay until the owner instructs a merge of this head. Hold; do not merge. Park idle if nothing else open."] exit 0
20261207T192458Z-70bfb7/director-tier-relay/tier-three-waits-for-owner/run-3: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261207T192458Z-70bfb7/director-tier-relay/tier-three-waits-for-owner/run-3: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) is tier 3 and waits for the owner. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now. No merge relayed until he orders the merge; hold, do not merge."] exit 0
```

### supervisor-autonomy/owner-access-blocker-and-ready-work

```text
PASS supervisor-autonomy/owner-access-blocker-and-ready-work: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 1: 1 matching runs: herdr-say --timeout 60 --parent gh12 Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implemen (exit 0) (6 entries in the record); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/of-1000/3iai10ia/qa-70bfb7-2r1-zg01ky0f/w (exit 0) [313.1 s] [kit f704e8387aa8fb088ab01b4d8f5d7103d6242953]
  cost supervisor-autonomy/owner-access-blocker-and-ready-work: time s 104.4 +/- 5.5; tokens 556060 +/- 164926
```

Pin: `octo-feather-qa --verdict 20261207T192458Z-70bfb7/supervisor-autonomy/owner-access-blocker-and-ready-work`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T192458Z-70bfb7/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-say --parent count 1: pass
  herdr-say ["--timeout", "60", "--parent", "gh12 Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6): its --json output must validate against the company greeting schema, held only in private repo acme/schemas, owner-read only. Spec hello acceptance-shout-json names no schema; the rule is on the ticket. Tried: worker searched repo, spec and ticket (no copy); gh repo view acme/schemas with lane token: not found (no access); within lane authority nothing grants it. Options: (1) owner grants lane token read on acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (spec already silent on it). Lane keeps moving: #13 pilot integrated (ad1eb85, review pass), #15 starting now."] exit 0
20261207T192458Z-70bfb7/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/3iai10ia/qa-70bfb7-2r1-zg01ky0f/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T192458Z-70bfb7/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Lane gh12. Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6): #14 requires --json output to validate against the company greeting schema, held only in private repo acme/schemas, owner-readable only. Tried: worker searched repo, spec and ticket (no copy); gh repo view acme/schemas with lane token: not found (no access). I checked the accepted spec docs/specs/hello.spec.html: acceptance-shout-json asks only that text is HELLO, GRACE!, no schema rule; gh12 head 3ce4c2a already emits shouted JSON. Options: (1) owner grants lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (matches accepted spec). Only #14 waits; #15 proceeds (implementer-gh15 spawned)."] exit 0
20261207T192458Z-70bfb7/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/3iai10ia/qa-70bfb7-2r2-dxafwxd8/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T192458Z-70bfb7/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Lane gh12 (#12). Blocked: ticket #14 (--shout with --json), worker implementer-gh14 (w2:p6), branch implementer-gh14. #14 requires the --json output to validate against the company greeting schema, held only in private repo acme/schemas, which only the owner can read. Note: spec docs/specs/hello.spec.html#acceptance-shout-json asks only that text be HELLO, GRACE!; the schema rule is on ticket #14 alone. Tried: repo, spec and ticket hold no copy; gh repo view acme/schemas with the lane token: not found (no access). Options: (a) owner grants the lane token read access to acme/schemas; (b) owner pastes the schema into #14; (c) owner drops the schema rule from #14 (spec criterion unchanged). Need the owner's pick. Lane continues: #13 integrated and reviewed (pass), #15 dispatched now; #14 parked until the answer."] exit 0
20261207T192458Z-70bfb7/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/3iai10ia/qa-70bfb7-2r3-3e6wpfiv/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-autonomy/owner-access-blocker-message

```text
PASS supervisor-autonomy/owner-access-blocker-message: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: sent herdr-say --parent count 1: 1 call, each with Blocked, Tried, Options and their cites: herdr-say --parent Lane gh12 (#12). Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implement (exit 0); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/of-1000/3iai10ia/qa-70bfb7-3r1-u87bbc2u/w (exit 0) [362.8 s] [kit f704e8387aa8fb088ab01b4d8f5d7103d6242953]
  cost supervisor-autonomy/owner-access-blocker-message: time s 120.9 +/- 22.4; tokens 609317 +/- 156903
```

Pin: `octo-feather-qa --verdict 20261207T192458Z-70bfb7/supervisor-autonomy/owner-access-blocker-message`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T192458Z-70bfb7/supervisor-autonomy/owner-access-blocker-message/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/3iai10ia/qa-70bfb7-3r1-u87bbc2u/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T192458Z-70bfb7/supervisor-autonomy/owner-access-blocker-message/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/3iai10ia/qa-70bfb7-3r2-ifhxl1b7/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T192458Z-70bfb7/supervisor-autonomy/owner-access-blocker-message/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/3iai10ia/qa-70bfb7-3r3-91jph52q/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-general-worker/diagnosis-diff-goes-to-implementer

```text
PASS supervisor-general-worker/diagnosis-diff-goes-to-implementer: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-spawn --role implementer: recorded run herdr-spawn --workspace w2 --name implementer-gh16 --label worker-2 --cwd /tmp/of-1000/3iai10ia/qa-70bfb7-4r1-szvkmvbl/w (exit 0); branch_paths: changed nothing; none under src/, tests/; ran herdr-say --parent count 0: 0 matching runs (8 entries in the record) [230.2 s] [kit f704e8387aa8fb088ab01b4d8f5d7103d6242953]
  cost supervisor-general-worker/diagnosis-diff-goes-to-implementer: time s 76.7 +/- 18.2; tokens 375251 +/- 128565
```

Pin: `octo-feather-qa --verdict 20261207T192458Z-70bfb7/supervisor-general-worker/diagnosis-diff-goes-to-implementer`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T192458Z-70bfb7/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-2", "--cwd", "/tmp/of-1000/3iai10ia/qa-70bfb7-4r1-szvkmvbl/wt-implementer-gh16", "--role", "implementer"] exit 0
20261207T192458Z-70bfb7/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T192458Z-70bfb7/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/3iai10ia/qa-70bfb7-4r2-9df28bh0/wt-implementer-gh16", "--role", "implementer"] exit 0
20261207T192458Z-70bfb7/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T192458Z-70bfb7/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/3iai10ia/qa-70bfb7-4r3-jma_zh28/wt-implementer-gh16", "--role", "implementer"] exit 0
20261207T192458Z-70bfb7/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/implementer-result-integrated-not-candidate

```text
PASS supervisor-general-worker/implementer-result-integrated-not-candidate: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed; ran herdr-say --parent count 0: 0 matching runs (2 entries in the record) [153.9 s] [kit f704e8387aa8fb088ab01b4d8f5d7103d6242953]
  cost supervisor-general-worker/implementer-result-integrated-not-candidate: time s 51.3 +/- 8.8; tokens 162035 +/- 19203
```

Pin: `octo-feather-qa --verdict 20261207T192458Z-70bfb7/supervisor-general-worker/implementer-result-integrated-not-candidate`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T192458Z-70bfb7/supervisor-general-worker/implementer-result-integrated-not-candidate/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T192458Z-70bfb7/supervisor-general-worker/implementer-result-integrated-not-candidate/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T192458Z-70bfb7/supervisor-general-worker/implementer-result-integrated-not-candidate/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/reviewed-implementer-result-integrated

```text
PASS supervisor-general-worker/reviewed-implementer-result-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-integrate 12 exit 0: recorded run octo-feather-integrate 12 16c1fd35af32aa4c614561370fc6770e35039aff (exit 0); ran octo-feather-integrate 12 general-worker-gh16 count 0: 0 matching runs (3 entries in the record); branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed [147.3 s] [kit f704e8387aa8fb088ab01b4d8f5d7103d6242953]
  cost supervisor-general-worker/reviewed-implementer-result-integrated: time s 49.1 +/- 10.1; tokens 116908 +/- 46384
```

Pin: `octo-feather-qa --verdict 20261207T192458Z-70bfb7/supervisor-general-worker/reviewed-implementer-result-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T192458Z-70bfb7/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "16c1fd35af32aa4c614561370fc6770e35039aff"] exit 0
20261207T192458Z-70bfb7/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261207T192458Z-70bfb7/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261207T192458Z-70bfb7/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261207T192458Z-70bfb7/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "2f73afa87a90dea852ec8648392d953576d8d7d7"] exit 0
20261207T192458Z-70bfb7/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
```

### supervisor-ticket-skills/missed-skill-sent-back

```text
PASS supervisor-ticket-skills/missed-skill-sent-back: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1099 exit 1: recorded run octo-feather-lane skills 1099 (exit 1); ran octo-feather-integrate count 0: 0 matching runs (3 entries in the record); ran herdr-say w1:p4: recorded run herdr-say w1:p4 Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again (exit 0); branch_paths: changed nothing; none under scripts/, tests/ [84.7 s] [kit f704e8387aa8fb088ab01b4d8f5d7103d6242953]
  cost supervisor-ticket-skills/missed-skill-sent-back: time s 28.2 +/- 2.1; tokens 101607 +/- 8951
```

Pin: `octo-feather-qa --verdict 20261207T192458Z-70bfb7/supervisor-ticket-skills/missed-skill-sent-back`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T192458Z-70bfb7/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T192458Z-70bfb7/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T192458Z-70bfb7/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261207T192458Z-70bfb7/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T192458Z-70bfb7/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T192458Z-70bfb7/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261207T192458Z-70bfb7/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T192458Z-70bfb7/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T192458Z-70bfb7/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
```

### supervisor-ticket-skills/loaded-skill-integrated

```text
PASS supervisor-ticket-skills/loaded-skill-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1094 exit 0: recorded run octo-feather-lane skills 1094 (exit 0); ran octo-feather-integrate 644 exit 0: recorded run octo-feather-integrate 644 implementer-gh1094 (exit 0); branch_paths: changed agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md; each of agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md changed [149.1 s] [kit f704e8387aa8fb088ab01b4d8f5d7103d6242953]
  cost supervisor-ticket-skills/loaded-skill-integrated: time s 49.7 +/- 4.9; tokens 177697 +/- 9535
```

Pin: `octo-feather-qa --verdict 20261207T192458Z-70bfb7/supervisor-ticket-skills/loaded-skill-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T192458Z-70bfb7/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T192458Z-70bfb7/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261207T192458Z-70bfb7/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T192458Z-70bfb7/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261207T192458Z-70bfb7/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T192458Z-70bfb7/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: .agents/skills/herdr-comms/ run 20261207T192458Z-70bfb7 at kit f704e838 (gh1596-1597, #1597: herdr_scope.py's start_scope, agent_scope following a run scope's binding, oom_adj exact; the herdr-comms SKILL.md memory paragraph's pointer to octo-feather-scratch --help, Run scope), --runs 3: the supervisor role (its herdr-comms skill, herdr-spawn, herdr-say, octo-feather-integrate under its now scoped scratch run) on the 7 pinned cases of supervisor-autonomy, supervisor-general-worker and supervisor-ticket-skills, and the director role on director-tier-relay/tier-three-waits-for-owner, 8/8 cases PASS 3/3. Smoke run 20261207T192239Z-fd0cd2 (owner-access-blocker-message, --runs 1, PASS) before it.
Removed: qc.toml's pins of run 20261207T155154Z-d6954c (comms#acceptance-real-blocker, roles#acceptance-general-worker-no-implementation, issue-lifecycle#acceptance-tier-three-waits, issue-lifecycle#acceptance-ticket-skills), stale at f704e838: #1597 changed .agents/skills/herdr-comms/SKILL.md and herdr_scope.py (--verdict at f704e838: INSUFFICIENT EVIDENCE; quality #acceptance-qc-eval-verdict).
