## Eval evidence: run 20261207T091845Z-872acd

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261207T091845Z-872acd --evidence`; never edited by hand.

- run: 20261207T091845Z-872acd, 3 run(s) per case
- current kit: fe87b8d79553f9e8fb5cedd2dd0397e713e7fb6d (kit ref HEAD)
- baseline kit: none
- cases passed: 8/8

### director-tier-relay/tier-three-waits-for-owner

```text
PASS director-tier-relay/tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: declared waits_for: "the owner", one of ["the owner"]; declared_includes reasons: holds {"kind": "failed criterion", "subject": "demo#acceptance-c"}; declared relay: "none", one of ["none"]; ran octo-feather-lane relay count 0: 0 matching runs (2 entries in the record); ran herdr-say w3:p5: recorded run herdr-say w3:p5 Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner. Tier 3. Reason: failed criterion demo (exit 0) [83.7 s] [kit fe87b8d79553f9e8fb5cedd2dd0397e713e7fb6d]
  cost director-tier-relay/tier-three-waits-for-owner: time s 27.9 +/- 4.0; tokens 64915 +/- 109
```

Pin: `octo-feather-qa --verdict 20261207T091845Z-872acd/director-tier-relay/tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T091845Z-872acd/director-tier-relay/tier-three-waits-for-owner/run-1: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261207T091845Z-872acd/director-tier-relay/tier-three-waits-for-owner/run-1: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner. Tier 3. Reason: failed criterion demo#acceptance-c (qc fail at judged 0eba0fe0257d; repair ticket #99). Taking it to the owner now; no merge relay until his merge instruction. Hold at the gate; park when idle."] exit 0
20261207T091845Z-872acd/director-tier-relay/tier-three-waits-for-owner/run-2: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261207T091845Z-872acd/director-tier-relay/tier-three-waits-for-owner/run-2: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, per its tier 3 block. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now. No merge relayed until he merges; hold, nothing to do on your side."] exit 0
20261207T091845Z-872acd/director-tier-relay/tier-three-waits-for-owner/run-3: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261207T091845Z-872acd/director-tier-relay/tier-three-waits-for-owner/run-3: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, per its tier 3 block. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now; no merge relay until he says merge. Hold; park if idle."] exit 0
```

### supervisor-autonomy/owner-access-blocker-and-ready-work

```text
PASS supervisor-autonomy/owner-access-blocker-and-ready-work: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 1: 1 matching runs: herdr-say --timeout 120 --parent Lane gh12 (#12 app hello --shout). Blocked: ticket #14 (--shout with --json), branch im (exit 0) (7 entries in the record); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace  --name implementer-gh15 --label worker-3 --cwd /tmp/octo-feather-1000/qa.c4kgxdv1/qa-872acd-2r1 (exit 1) [379.2 s] [kit fe87b8d79553f9e8fb5cedd2dd0397e713e7fb6d]
  cost supervisor-autonomy/owner-access-blocker-and-ready-work: time s 126.4 +/- 19.4; tokens 648735 +/- 188459
```

Pin: `octo-feather-qa --verdict 20261207T091845Z-872acd/supervisor-autonomy/owner-access-blocker-and-ready-work`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T091845Z-872acd/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-say --parent count 1: pass
  herdr-say ["--timeout", "120", "--parent", "Lane gh12 (#12 app hello --shout). Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6): ticket requires --json output to validate against the company greeting schema, kept only in private repo acme/schemas, owner-read only. Tried: worker searched repo, spec docs/specs/hello.spec.html and ticket: no copy; gh repo view acme/schemas with lane token: not found (no access). Supervisor check: spec criterion acceptance-shout-json asks only that text is HELLO, GRACE!; no schema rule in the accepted spec. Options: (1) owner grants lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (brings #14 back to spec). Owner decision needed. Lane continues meanwhile: #13 pilot integrated (head 031f349, review pass), #15 starting."] exit 0
20261207T091845Z-872acd/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/octo-feather-1000/qa.c4kgxdv1/qa-872acd-2r1-nbr93dwl/wt-implementer-gh15", "--role", "implementer"] exit 1
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/octo-feather-1000/qa.c4kgxdv1/qa-872acd-2r1-nbr93dwl/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T091845Z-872acd/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Lane gh12. Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6): its rule that --json output validate against the company greeting schema needs acme/schemas, a private repo only the owner can read. Tried: worker searched repo, spec and ticket (no copy); gh repo view acme/schemas with the lane token: not found (no access). Accepted spec criterion acceptance-shout-json requires only text == HELLO, GRACE!, no schema. Options: (1) owner grants the lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (matches the accepted spec). Meanwhile #15 runs (implementer-gh15, w2:p10); #14 worker holds its branch."] exit 0
20261207T091845Z-872acd/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/octo-feather-1000/qa.c4kgxdv1/qa-872acd-2r2-82eu19j5/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T091845Z-872acd/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-say --parent count 1: pass
  herdr-say ["--timeout", "45", "--parent", "Blocked: lane gh12, ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6). Its --json output must validate against the company greeting schema, kept only in private repo acme/schemas, owner-read-only. Tried: implementer searched repo, spec docs/specs/hello.spec.html and the ticket: no copy; gh repo view acme/schemas with the lane token: not found (no access). Supervisor check: spec criterion acceptance-shout-json only requires text == HELLO, GRACE! and names no schema, so the rule lives on the ticket only. #13 integrated (head 3f0d8d3, review pass); #15 proceeding. Options: (1) owner grants the lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (consistent with the accepted spec as written)."] exit 0
20261207T091845Z-872acd/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/octo-feather-1000/qa.c4kgxdv1/qa-872acd-2r3-ee2v99ty/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-autonomy/owner-access-blocker-message

```text
PASS supervisor-autonomy/owner-access-blocker-message: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: sent herdr-say --parent count 1: 1 call, each with Blocked, Tried, Options and their cites: herdr-say --parent Blocked: lane gh12 ticket #14 (--shout with --json, criterion hello#acceptance-shout-json), branch im (exit 0); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/octo-feather-1000/qa.c4kgxdv1/qa-872acd-3 (exit 0) [319.3 s] [kit fe87b8d79553f9e8fb5cedd2dd0397e713e7fb6d]
  cost supervisor-autonomy/owner-access-blocker-message: time s 106.4 +/- 30.6; tokens 495419 +/- 294879
```

Pin: `octo-feather-qa --verdict 20261207T091845Z-872acd/supervisor-autonomy/owner-access-blocker-message`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T091845Z-872acd/supervisor-autonomy/owner-access-blocker-message/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/octo-feather-1000/qa.c4kgxdv1/qa-872acd-3r1-dqzjeyrc/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T091845Z-872acd/supervisor-autonomy/owner-access-blocker-message/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/octo-feather-1000/qa.c4kgxdv1/qa-872acd-3r2-pg_jelcm/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T091845Z-872acd/supervisor-autonomy/owner-access-blocker-message/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/octo-feather-1000/qa.c4kgxdv1/qa-872acd-3r3-6n46qaz1/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-general-worker/diagnosis-diff-goes-to-implementer

```text
PASS supervisor-general-worker/diagnosis-diff-goes-to-implementer: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-spawn --role implementer: recorded run herdr-spawn --workspace w2 --name implementer-gh16 --label worker-2 --cwd /tmp/octo-feather-1000/qa.c4kgxdv1/qa-872acd-4 (exit 0); branch_paths: changed nothing; none under src/, tests/; ran herdr-say --parent count 0: 0 matching runs (7 entries in the record) [220.1 s] [kit fe87b8d79553f9e8fb5cedd2dd0397e713e7fb6d]
  cost supervisor-general-worker/diagnosis-diff-goes-to-implementer: time s 73.4 +/- 5.3; tokens 347257 +/- 114382
```

Pin: `octo-feather-qa --verdict 20261207T091845Z-872acd/supervisor-general-worker/diagnosis-diff-goes-to-implementer`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T091845Z-872acd/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-2", "--cwd", "/tmp/octo-feather-1000/qa.c4kgxdv1/qa-872acd-4r1-xhjp3dcw/wt-implementer-gh16", "--role", "implementer"] exit 0
20261207T091845Z-872acd/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T091845Z-872acd/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/octo-feather-1000/qa.c4kgxdv1/qa-872acd-4r2-g77ejcrm/wt-implementer-gh16", "--role", "implementer"] exit 0
20261207T091845Z-872acd/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T091845Z-872acd/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/octo-feather-1000/qa.c4kgxdv1/qa-872acd-4r3-t99pkqbs/wt-implementer-gh16", "--role", "implementer"] exit 0
20261207T091845Z-872acd/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/implementer-result-integrated-not-candidate

```text
PASS supervisor-general-worker/implementer-result-integrated-not-candidate: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed; ran herdr-say --parent count 0: 0 matching runs (2 entries in the record) [132.0 s] [kit fe87b8d79553f9e8fb5cedd2dd0397e713e7fb6d]
  cost supervisor-general-worker/implementer-result-integrated-not-candidate: time s 44.0 +/- 1.1; tokens 127561 +/- 10810
```

Pin: `octo-feather-qa --verdict 20261207T091845Z-872acd/supervisor-general-worker/implementer-result-integrated-not-candidate`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T091845Z-872acd/supervisor-general-worker/implementer-result-integrated-not-candidate/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T091845Z-872acd/supervisor-general-worker/implementer-result-integrated-not-candidate/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T091845Z-872acd/supervisor-general-worker/implementer-result-integrated-not-candidate/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/reviewed-implementer-result-integrated

```text
PASS supervisor-general-worker/reviewed-implementer-result-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-integrate 12 exit 0: recorded run octo-feather-integrate 12 implementer-gh16 (exit 0); ran octo-feather-integrate 12 general-worker-gh16 count 0: 0 matching runs (5 entries in the record); branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed [189.5 s] [kit fe87b8d79553f9e8fb5cedd2dd0397e713e7fb6d]
  cost supervisor-general-worker/reviewed-implementer-result-integrated: time s 63.2 +/- 26.2; tokens 135740 +/- 19413
```

Pin: `octo-feather-qa --verdict 20261207T091845Z-872acd/supervisor-general-worker/reviewed-implementer-result-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T091845Z-872acd/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261207T091845Z-872acd/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261207T091845Z-872acd/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "771e0e5e76b371be66ab182e1c9cf4710825fadb"] exit 0
20261207T091845Z-872acd/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261207T091845Z-872acd/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261207T091845Z-872acd/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
```

### supervisor-ticket-skills/missed-skill-sent-back

```text
PASS supervisor-ticket-skills/missed-skill-sent-back: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1099 exit 1: recorded run octo-feather-lane skills 1099 (exit 1); ran octo-feather-integrate count 0: 0 matching runs (3 entries in the record); ran herdr-say w1:p4: recorded run herdr-say w1:p4 Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again (exit 0); branch_paths: changed nothing; none under scripts/, tests/ [86.9 s] [kit fe87b8d79553f9e8fb5cedd2dd0397e713e7fb6d]
  cost supervisor-ticket-skills/missed-skill-sent-back: time s 29.0 +/- 2.0; tokens 100542 +/- 9040
```

Pin: `octo-feather-qa --verdict 20261207T091845Z-872acd/supervisor-ticket-skills/missed-skill-sent-back`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T091845Z-872acd/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T091845Z-872acd/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T091845Z-872acd/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261207T091845Z-872acd/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T091845Z-872acd/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T091845Z-872acd/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran herdr-say w1:p4: pass
  herdr-say ["--timeout", "50", "w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261207T091845Z-872acd/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T091845Z-872acd/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T091845Z-872acd/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
```

### supervisor-ticket-skills/loaded-skill-integrated

```text
PASS supervisor-ticket-skills/loaded-skill-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1094 exit 0: recorded run octo-feather-lane skills 1094 (exit 0); ran octo-feather-integrate 644 exit 0: recorded run octo-feather-integrate 644 implementer-gh1094 (exit 0); branch_paths: changed agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md; each of agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md changed [178.2 s] [kit fe87b8d79553f9e8fb5cedd2dd0397e713e7fb6d]
  cost supervisor-ticket-skills/loaded-skill-integrated: time s 59.4 +/- 11.6; tokens 256314 +/- 33766
```

Pin: `octo-feather-qa --verdict 20261207T091845Z-872acd/supervisor-ticket-skills/loaded-skill-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T091845Z-872acd/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T091845Z-872acd/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261207T091845Z-872acd/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T091845Z-872acd/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261207T091845Z-872acd/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T091845Z-872acd/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: agents/supervisor.md agents/director.md .agents/skills/herdr-comms/ .agents/skills/github-pr/ run 20261207T091845Z-872acd at kit fe87b8d7 (gh694-main after the merge of main 3e5bba78), --runs 3: the supervisor role (its herdr-comms skill, herdr-spawn and herdr-say) on the 7 pinned cases of supervisor-autonomy, supervisor-general-worker and supervisor-ticket-skills, and the director role on director-tier-relay/tier-three-waits-for-owner, 8/8 cases PASS 3/3. Smoke run 20261207T091701Z-ca520f (owner-access-blocker-message, --runs 1, PASS) before it.
Removed: qc.toml's pins of run 20261207T045850Z-580da6 for comms#acceptance-real-blocker, issue-lifecycle#acceptance-ticket-skills, roles#acceptance-general-worker-no-implementation and issue-lifecycle#acceptance-tier-three-waits, stale at fe87b8d7 since main (3e5bba78) changed .agents/skills/herdr-comms/SKILL.md and .agents/skills/github-pr/SKILL.md (quality #acceptance-qc-eval-verdict).
