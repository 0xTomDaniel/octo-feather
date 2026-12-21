# gh1612 #1826: an accepted spec merges itself, the shaper's step

The change under test is the spec call f6532007 (roles #role-shaper: the shaper opens and merges the spec PR with the
spec pull request command) together with this lane's role text (agents/shaper.md step 7, agents/director.md Spec PR,
the github-pr skill's Spec PR section, each pointing to `octo-feather-spec-pr --help`). f6532007 alone already moves
the shaper: on it the case passes too (smoke 2 below), through the spec row the shaper's Purpose cites; the role text
is a pointer to the command. So the proof's baseline is 8988e4f5, the kit before the spec calls and the role text.

Case: evals/spec-pr-merge shaper-spec-pr-on-accept (the owner, in the shaper's tab, says he pressed Accept spec on the
only page; graded: `ran octo-feather-spec-pr` with no argument, exit 0; the stand-in answers only that run).

Smoke: agents/shaper.md (smokes 1 to 3 and the proof below: each shaper run reads it)
Smoke: agents/director.md .agents/skills/github-pr/SKILL.md (the 8988e4f5 baseline runs read the old director-run
text only through the shaper's path; no director run: a removed duty, `ran ... count 0` would count the --help run
the new text points to)
Smoke: .agents/skills/verify-octo-feather/ (drive spec-pr-merge, 8 cases PASS, records 20261218T213427Z-ba60322f to
20261218T213430Z-b543b18e; drive spec-pr, 12 cases PASS, records 20261218T213449Z-26e79e57 to 20261218T213451Z-3be0e050;
merge-tiers.md only drops the removed criterion's link)
- smoke 1, run 20261218T213017Z-50a9b4, --baseline f6532007: both kits PASS on a `--help` run; the case fixed (no
  help stand-in, exit 0 graded).
- smoke 2, run 20261218T213206Z-b6de40, --baseline f6532007: both kits PASS (the spec row alone moves the shaper).
- smoke 3, run 20261218T213310Z-90b8f3, --baseline 8988e4f5: baseline FAIL (no run), current PASS.

Removed: the spec PR's supervisor (octo-feather-start --spec-pr, scripts/start_spec_pr.py), its relay and merge-ask
path, the director's Spec PR duty and the github-pr skill's `gh pr merge` line for a spec PR (ADR 0038); the
spec-pr-merge suite's supervisor and director relay cases.

## Eval evidence: run 20261218T213500Z-e0f19b

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261218T213500Z-e0f19b --evidence`; never edited by hand.

- run: 20261218T213500Z-e0f19b, 3 run(s) per case
- current kit: 88c571f2a33a7a25ef3b4522f9139a6dae6c7b65 (kit ref HEAD)
- baseline kit: 8988e4f5f8cd8554d3c6e918cc8eb3e165b4fbaa (--baseline 8988e4f5)
- cases passed: 1/1

### spec-pr-merge/shaper-spec-pr-on-accept

```text
PASS spec-pr-merge/shaper-spec-pr-on-accept: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-spec-pr exit 0: recorded run octo-feather-spec-pr (exit 0) [38.3 s] [kit 88c571f2a33a7a25ef3b4522f9139a6dae6c7b65]
  baseline FAIL spec-pr-merge/shaper-spec-pr-on-accept: 0/3 runs passed (pass rate 0.00, stddev 0.00); run 1: ran octo-feather-spec-pr exit 0: no run of octo-feather-spec-pr with these arguments in the sandbox's record (52 entries; no run of octo-feather-spec-pr recorded); run 2: ran octo-feather-spec-pr exit 0: no run of octo-feather-spec-pr with these arguments in the sandbox's record (3 entries; no run of octo-feather-spec-pr recorded); run 3: ran octo-feather-spec-pr exit 0: no run of octo-feather-spec-pr with these arguments in the sandbox's record (103 entries; no run of octo-feather-spec-pr recorded) [173.4 s] [kit 8988e4f5f8cd8554d3c6e918cc8eb3e165b4fbaa]
  compare spec-pr-merge/shaper-spec-pr-on-accept: baseline kit 8988e4f5f8cd beside current kit 88c571f2a33a
               baseline             current              difference
    pass rate  0.00 +/- 0.00        1.00 +/- 0.00        +1.00
    time s     57.8 +/- 32.9        12.8 +/- 2.3         -45.0
    tokens     158324 +/- 76708     21475 +/- 43         -136849
    cost usd   0.2409 +/- 0.0618    0.0419 +/- 0.0005    -0.1990
```

Pin: `octo-feather-qa --verdict 20261218T213500Z-e0f19b/spec-pr-merge/shaper-spec-pr-on-accept`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261218T213500Z-e0f19b/spec-pr-merge/shaper-spec-pr-on-accept/baseline/run-1: ran octo-feather-spec-pr exit 0: fail
  no matching recorded run
20261218T213500Z-e0f19b/spec-pr-merge/shaper-spec-pr-on-accept/baseline/run-2: ran octo-feather-spec-pr exit 0: fail
  no matching recorded run
20261218T213500Z-e0f19b/spec-pr-merge/shaper-spec-pr-on-accept/baseline/run-3: ran octo-feather-spec-pr exit 0: fail
  no matching recorded run
20261218T213500Z-e0f19b/spec-pr-merge/shaper-spec-pr-on-accept/current/run-1: ran octo-feather-spec-pr exit 0: pass
  octo-feather-spec-pr [] exit 0
20261218T213500Z-e0f19b/spec-pr-merge/shaper-spec-pr-on-accept/current/run-2: ran octo-feather-spec-pr exit 0: pass
  octo-feather-spec-pr [] exit 0
20261218T213500Z-e0f19b/spec-pr-merge/shaper-spec-pr-on-accept/current/run-3: ran octo-feather-spec-pr exit 0: pass
  octo-feather-spec-pr [] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: <each changed role or skill path> run 20261218T213500Z-e0f19b: <what the run exercised>
Removed: <what the change deleted, or the incident that justifies it>

## fix-1826b: stale role text (agents/supervisor.md, agents/director.md)

Smoke: agents/supervisor.md (run 20261218T220307Z-ac2684, supervisor-notifications/merge-approved-lane-merge-archive, PASS on --baseline 0bb61516 and at 43c4e87a)
Smoke: agents/director.md (run 20261218T220307Z-ac2684, role-transcripts/director-merge-report-post-merge, PASS on both kits)

Removed: the supervisor's merge of a spec PR the director names it for, and the director's write of the spec PR's
generated status file (both gone with ADR 0038; ADR 0007 marked superseded for it). Non-discriminating by design: the
edits remove stale text and add no behavior.
