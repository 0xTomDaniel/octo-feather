# gh1307: octo-feather-spec-pr replayed on the four spec publications of 24-25 Nov

Ticket #1307 (lane gh275, design #275 issuecomment-7168179270, owner ruling 2026-11-25 on #275). Run at lane head 3e3b0043, 2026-12-01.

One command reruns the whole comparison from scratch and exits 1 on an unexplained or stale-explained difference:

    evidence/2026-12-01-gh1307-spec-pr-replay.py

The script lives beside this file because evidence/ is the kit's place for frozen records of past runs and is outside the kit's lint, format and type sets (pyproject.toml extend-exclude `evidence/`, justfile shell-files): a one-off evidence lever, not a kit command (precedent: evidence/gh1343/survey.py). Its docstring says what it does. Being kit Python outside the gate's file set, it is checked by hand with the kit's own config (python skill: ruff, basedpyright strict): `uv run --locked --offline --no-sync ruff check --no-force-exclude <it>` (all checks passed), `ruff format --no-force-exclude --check <it>` (formatted), `basedpyright --baselinefile <a scratch file> <it>` (0 errors; a scratch baseline, since basedpyright on one file rewrites the kit's .basedpyright/baseline.json). Stdlib only, as the kit's scripts: typed dataclasses for publications, original facts and results; gh's JSON and the status files validated at their edge by hand, as octo-feather-spec-pr does. Negative proof: the same script with one explanation deleted (`("1264", "at")`) exits 1 naming `UNEXPLAINED: at`.

## Setup

- Scratch only, /home/exedev/scratch/gh1307: `mirror.git` (git clone --mirror of 0xTomDaniel/octo-feather, refs/pull/* included; fetched each run), and per run `run/<run>/origin.git` (a --shared mirror clone, its main reset to the replayed main) and `run/<run>/w` (a clone of it, branch spec/<slug> at the accepted commit). The command's own `git fetch origin` then reads that main. `GH_REPO=0xTomDaniel/octo-feather` names GitHub's repo for the command's gh reads (origin is a local path); the only gh call before `--dry-run` stops is the overlap step's `gh pr list`.
- The command is this worktree's `scripts/octo-feather-spec-pr` by absolute path (it is not in the 24 Nov tree); it calls this worktree's octo-feather-accepted and octo-feather-spec-status, and the clone's own scripts/check-owner-field.
- Accepts: the live review rows (read only) of slugs merge-tiers, merge-guard, proven-built, retire-fallback; their bases equal the accepted commits.
- Notes: each PR body after its first paragraph, verbatim, as notes.md (the first paragraph holds the facts the command writes). The body is read live (gh pr view); the facts read from it by hand are in the script's ORIGINAL, each pinned by a quote that must still be in the body.
- Reference status files: `git show <PR head>:<status file>`, byte for byte.

Main replayed, per publication (the time main moved, against the status commit's time):

| run | main | why |
| --- | --- | --- |
| 1248 | 7b39556a | first parent of merge 38ae99ff, and main's tip (19:41Z) at the status commit 08548de5 (19:45Z). The director merged main into spec/merge-tiers several times (3e8d949a, 9a6ecdf3, then d5c0f3bc taking d13a1e62 after #1153 overtook the first Accept 7355f48b); 7b39556a (#1245) landed after the second Accept and was never merged into the branch. Replaying against d13a1e62 would hide that the command merges a moved main. |
| 1264 | 7f1c2bf5 | first parent of merge e3f772dc; the main the director merged in (48e12510). |
| 1270 | e3f772dc | main's tip at the status commit 03c12dd6 (23:43Z) and the branch's base. The merge's first parent, f91867d7 (#1265, 23:46Z), landed 3 minutes after the publication, so it is not main as it stood then. |
| 1270-f91867d7 | f91867d7 | the first parent the ticket names, replayed too to show what the command does when main moved after the Accept. |
| 1282 | a386a1fc | first parent of merge 32130e87; the main the director merged in (ad24f87c). |

## Result

| run | PR | command (exit) | status files | body facts matched | body facts differing | differences explained / unexplained |
| --- | --- | --- | --- | --- | --- | --- |
| 1248 | #1248 | 0 | 1/1 byte equal | 5 | 8 | 8 / 0 |
| 1264 | #1264 | 0 | 1/1 byte equal | 7 | 3 | 3 / 0 |
| 1270 | #1270 | 1 then 0 (fix, rerun) | 2/2 byte equal | 5 | 13 | 14 / 0 |
| 1270-f91867d7 | #1270 | 1 then 0 (fix, rerun) | 1/2 byte equal | 4 | 14 | 17 / 0 |
| 1282 | #1282 | 0 | 4/4 byte equal | 8 | 17 | 17 / 0 |

Every status file of the four publications, replayed against main as it stood at the publication, is byte for byte the PR's: 8 of 8. The one status difference (run 1270-f91867d7, two issue-lifecycle rows) is changed context: #1265 re-proved those rows on main 3 minutes after the publication, and the replay's file equals what merged on main (a386a1fc's) byte for byte.

The acceptance id, accepted commit, new-criteria count and ids and built/kept counts the originals state all match where stated. Every body difference is the original stating less (rounded Accept times, merged ids, counts or ids left out, a main merge named without its commit) or prose in the fact paragraph, the overlap line (changed context: today's open PRs, #1367 and #1380, a step that did not exist on 24 Nov), and the two product defects below. The notes are verbatim in all five runs.

## Product defects found (not fixed; for the implementer of #1305, which built the status step)

1. Several specs, a later one adding criteria: the status step refuses. `status_file()` runs `octo-feather-spec-status check docs/specs` after each spec's init, before the later specs are initialized, so the first spec's check reads a later spec's status file still at main's accepted_commit and fails (`missing criterion ...`, `added since accepted_commit 44c4b559 and no call names it`). Run 1270 (issue-lifecycle then quality; quality adds 6): exit 1 at `status`. The refusal's fix, `octo-feather-spec-status init docs/specs/quality.spec.html 5e211638`, then a rerun passes, and the result is byte for byte the PR's. Reproduced by hand in the clone: init issue-lifecycle, check exit 1; init quality, check exit 0, both files equal to 03c12dd6's. The refusal also leaves the first spec's status file modified in the working tree (the restore is only on the kept-row refusal). #1282's four specs pass only because none adds a criterion. Fix direction: init every spec, then one check.
2. `criterion text changed` names more than the PR changes. It lists every kept criterion whose text differs from the spec at main's status file accepted_commit, which includes criteria lanes already reworded on main (spec calls) since that spec was last accepted. Against the PR's own change (main's tip vs the accepted commit, same anchors()): #1248 names 31, the PR rewords 2 (acceptance-kickoff-lanes, acceptance-lane-from-main); #1270 quality names 37, the PR rewords none; #1282 skills names 3, the PR rewords 1 (acceptance-repo-skill-roles). Exact for #1264, #1270 issue-lifecycle, #1282 quality and roles. The --help states the rule as built ("since main's accepted_commit"), so this is a defect of meaning, the body line reading as the PR's change: the supervisor's call whether the design wants main's tip as the base.

Not a defect, noted: the command writes the status commit subject with the slug and a digit count (`spec status: merge-tiers accepted at 38721149, 24 new criteria planned`) where the director wrote a title (`spec status: merge policy accepted at 38721149, new criteria planned`); the subject is prose, not compared.

## The replay's output (the demo: `octo-feather-spec-pr --dry-run --notes notes.md` per publication) and every fact compared

## run 1248 (#1248 spec/merge-tiers)

```
$ cd /home/exedev/scratch/gh1307/run/1248/w && GH_REPO=0xTomDaniel/octo-feather /home/exedev/src/octo-feather-gh275-1307/scripts/octo-feather-spec-pr --dry-run --notes /home/exedev/scratch/gh1307/run/1248/notes.md
overlap: ok #1380 gh275 clean (trial merge with HEAD, not acted on)
accepted: ok docs/specs/issue-lifecycle.spec.html at 387211490351 (owner Accept 2026-11-24T19:44:23.581Z, id spec:merge-tiers:octo-feather::docs/specs/issue-lifecycle.spec.html)
spec: ok docs/specs/issue-lifecycle.spec.html identical to the accepted commit 387211490351
main: ok origin/main 7b39556a6f17 merged in by git, no conflict; each spec as accepted
status: ok docs/specs/issue-lifecycle.status.json: added acceptance-tier-one, acceptance-tier-clarify, acceptance-tier-optout-cleared, acceptance-tier-optout-uncleared, acceptance-tier-adds, acceptance-tier-weakens, acceptance-tier-ruled, acceptance-tier-ruling-unconfirmed, acceptance-tier-failed, acceptance-tier-owner-decision, acceptance-tier-code-owner, acceptance-tier-highest, acceptance-tier-spec-pr, acceptance-tier-self-merge, acceptance-tier-order-waits, acceptance-tier-relayed, acceptance-tier-three-waits, acceptance-merge-digest, acceptance-merge-digest-veto, acceptance-lane-start-usage, acceptance-lane-start-room, acceptance-lane-start-clear, acceptance-lane-start-unread, acceptance-lane-start-carried; removed none; criterion text changed acceptance-spec-pr, acceptance-revision-preserve, acceptance-revision-remove, acceptance-revision-repeat, acceptance-revision-invalid, acceptance-kickoff-lanes, acceptance-lane-from-main, acceptance-tracer-tickets, acceptance-ticket-skills, acceptance-one-head-hunks, acceptance-merge-ask-siblings, acceptance-verdict-covers-lane, acceptance-declaration-check-shown, acceptance-correction-replay-missing, acceptance-correction-replay-shown, acceptance-repeat-lane, acceptance-reflection-missed-lane, acceptance-writer-route-lane, acceptance-checkout-follows-main, acceptance-checkout-kept, acceptance-stale-agents, acceptance-merge-starts-routine, acceptance-red-main-stops, acceptance-archive-tears-down, acceptance-refresh-waits-run, acceptance-lane-start, acceptance-lane-start-files, acceptance-lane-start-sub-issue, acceptance-lane-start-exists, acceptance-lane-start-rerun, acceptance-lane-start-current-kit; 70 kept unchanged; check passed
commit: ok 6a78272ac453 spec status: merge-tiers accepted at 38721149, 24 new criteria planned (committed, check-owner-field passed; the only commit after the accepted one besides merges of main, docs/specs/issue-lifecycle.status.json alone)
push: dry run, stopped before the push; the PR body:
Spec acceptance: owner "Accept spec" on the review page (2026-11-24T19:44:23.581Z), id spec:merge-tiers:octo-feather::docs/specs/issue-lifecycle.spec.html, commit 387211490351e1f775853b4e990f97b6dd205639.
Criteria: issue-lifecycle: 24 new, all planned (acceptance-tier-one, acceptance-tier-clarify, acceptance-tier-optout-cleared, acceptance-tier-optout-uncleared, acceptance-tier-adds, acceptance-tier-weakens, acceptance-tier-ruled, acceptance-tier-ruling-unconfirmed, acceptance-tier-failed, acceptance-tier-owner-decision, acceptance-tier-code-owner, acceptance-tier-highest, acceptance-tier-spec-pr, acceptance-tier-self-merge, acceptance-tier-order-waits, acceptance-tier-relayed, acceptance-tier-three-waits, acceptance-merge-digest, acceptance-merge-digest-veto, acceptance-lane-start-usage, acceptance-lane-start-room, acceptance-lane-start-clear, acceptance-lane-start-unread, acceptance-lane-start-carried); 70 existing rows kept as they were (47 built); criterion text changed: acceptance-spec-pr, acceptance-revision-preserve, acceptance-revision-remove, acceptance-revision-repeat, acceptance-revision-invalid, acceptance-kickoff-lanes, acceptance-lane-from-main, acceptance-tracer-tickets, acceptance-ticket-skills, acceptance-one-head-hunks, acceptance-merge-ask-siblings, acceptance-verdict-covers-lane, acceptance-declaration-check-shown, acceptance-correction-replay-missing, acceptance-correction-replay-shown, acceptance-repeat-lane, acceptance-reflection-missed-lane, acceptance-writer-route-lane, acceptance-checkout-follows-main, acceptance-checkout-kept, acceptance-stale-agents, acceptance-merge-starts-routine, acceptance-red-main-stops, acceptance-archive-tears-down, acceptance-refresh-waits-run, acceptance-lane-start, acceptance-lane-start-files, acceptance-lane-start-sub-issue, acceptance-lane-start-exists, acceptance-lane-start-rerun, acceptance-lane-start-current-kit; removed: none.
Main 7b39556a6f17b02665bf92194b302842a9fe5219 merged in by git, no conflict; each spec file identical to the accepted commit.
Open PRs on the same specs: #1380 (gh275) clean.

Carries docs/adr/0033 (supersedes parts of 0021 and 0031) and two GLOSSARY terms. No code. Summary of the decisions: spike-reports/merge-policy-decisions.md.
exit 0
```

- main replayed: 7b39556a6f17 (first parent of merge 38ae99ff; main's tip (19:41Z) when the status commit 08548de5 was made (19:45Z). The branch itself last merged main at d13a1e62 (d5c0f3bc, before the second Accept); 7b39556a (#1245) landed after and was never merged in.)
- status docs/specs/issue-lifecycle.status.json: byte for byte equal (PR 08548de5 vs replay 6a78272a)
- status commit subject: original 'spec status: merge policy accepted at 38721149, new criteria planned'; replay 'spec status: merge-tiers accepted at 38721149, 24 new criteria planned' (prose, not compared)
- notes verbatim: yes
- match: commit: original ["387211490351e1f775853b4e990f97b6dd205639"]; replay ["387211490351e1f775853b4e990f97b6dd205639"]
- match: id: original ["spec:merge-tiers:octo-feather::docs/specs/issue-lifecycle.spec.html"]; replay ["spec:merge-tiers:octo-feather::docs/specs/issue-lifecycle.spec.html"]
- match: issue-lifecycle.built: original 47; replay 47
- match: issue-lifecycle.kept: original 70; replay 70
- match: issue-lifecycle.new: original 24; replay 24

- difference: issue-lifecycle.reworded vs the PR's own: git reference (main's tip vs the accepted commit) "acceptance-kickoff-lanes, acceptance-lane-from-main"; replay "acceptance-spec-pr, acceptance-revision-preserve, acceptance-revision-remove, acceptance-revision-repeat, acceptance-revision-invalid, acceptance-kickoff-lanes, acceptance-lane-from-main, acceptance-tracer-tickets, acceptance-ticket-skills, acceptance-one-head-hunks, acceptance-merge-ask-siblings, acceptance-verdict-covers-lane, acceptance-declaration-check-shown, acceptance-correction-replay-missing, acceptance-correction-replay-shown, acceptance-repeat-lane, acceptance-reflection-missed-lane, acceptance-writer-route-lane, acceptance-checkout-follows-main, acceptance-checkout-kept, acceptance-stale-agents, acceptance-merge-starts-routine, acceptance-red-main-stops, acceptance-archive-tears-down, acceptance-refresh-waits-run, acceptance-lane-start, acceptance-lane-start-files, acceptance-lane-start-sub-issue, acceptance-lane-start-exists, acceptance-lane-start-rerun, acceptance-lane-start-current-kit"; cause: command defect (#1305, status step): 'criterion text changed' counts every kept criterion whose text differs from the spec at main's status accepted_commit, so it also names criteria lanes already reworded on main (spec calls) since that spec was last accepted; the PR's own change (main's tip vs the accepted commit) is the reference here (29 of the 31 named were already reworded on main since 2f2a4d69)
- difference: at: original ["2026-11-24T19:44:23Z"]; replay ["2026-11-24T19:44:23.581Z"]; cause: hand error in the original (rounding): the Accept time written to the second; the command copies the hand-off's createdAt whole (same instant)
- difference: issue-lifecycle.ids: original "(not stated)"; replay ["acceptance-tier-one", "acceptance-tier-clarify", "acceptance-tier-optout-cleared", "acceptance-tier-optout-uncleared", "acceptance-tier-adds", "acceptance-tier-weakens", "acceptance-tier-ruled", "acceptance-tier-ruling-unconfirmed", "acceptance-tier-failed", "acceptance-tier-owner-decision", "acceptance-tier-code-owner", "acceptance-tier-highest", "acceptance-tier-spec-pr", "acceptance-tier-self-merge", "acceptance-tier-order-waits", "acceptance-tier-relayed", "acceptance-tier-three-waits", "acceptance-merge-digest", "acceptance-merge-digest-veto", "acceptance-lane-start-usage", "acceptance-lane-start-room", "acceptance-lane-start-clear", "acceptance-lane-start-unread", "acceptance-lane-start-carried"]; cause: hand error in the original (omission): the body gives the count, not the 24 ids; the command lists them
- difference: issue-lifecycle.removed: original "(not stated)"; replay []; cause: hand error in the original (omission): the body does not say none was removed; the command does (the PR's status diff removes no row)
- difference: issue-lifecycle.reworded: original "(not stated)"; replay "acceptance-spec-pr, acceptance-revision-preserve, acceptance-revision-remove, acceptance-revision-repeat, acceptance-revision-invalid, acceptance-kickoff-lanes, acceptance-lane-from-main, acceptance-tracer-tickets, acceptance-ticket-skills, acceptance-one-head-hunks, acceptance-merge-ask-siblings, acceptance-verdict-covers-lane, acceptance-declaration-check-shown, acceptance-correction-replay-missing, acceptance-correction-replay-shown, acceptance-repeat-lane, acceptance-reflection-missed-lane, acceptance-writer-route-lane, acceptance-checkout-follows-main, acceptance-checkout-kept, acceptance-stale-agents, acceptance-merge-starts-routine, acceptance-red-main-stops, acceptance-archive-tears-down, acceptance-refresh-waits-run, acceptance-lane-start, acceptance-lane-start-files, acceptance-lane-start-sub-issue, acceptance-lane-start-exists, acceptance-lane-start-rerun, acceptance-lane-start-current-kit"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (how wide its list is: the 'vs the PR's own' difference, when there is one)
- difference: main: original []; replay ["7b39556a6f17b02665bf92194b302842a9fe5219"]; cause: hand error in the original: main 7b39556a (#1245, templates spec only) landed 4 min before the status commit and the director published without merging it (GitHub merged it at 38ae99ff); the command's main step merges a moved main by rule
- difference: overlap: original "(not stated)"; replay "#1380 (gh275) clean."; cause: changed context: the overlap step reads today's open PRs (gh pr list), not 24 Nov's; the original body has no overlap line (the step did not exist)
- difference: prose: original "(his second Accept today: the first, 7355f48b, was overtaken by PR #1153 on main)"; replay (in no line: not in --notes); cause: hand error in the original: prose in the fact paragraph; by the terms on #275 the command writes none, free text goes in --notes

## run 1264 (#1264 spec/merge-guard)

```
$ cd /home/exedev/scratch/gh1307/run/1264/w && GH_REPO=0xTomDaniel/octo-feather /home/exedev/src/octo-feather-gh275-1307/scripts/octo-feather-spec-pr --dry-run --notes /home/exedev/scratch/gh1307/run/1264/notes.md
overlap: ok #1380 gh275 clean (trial merge with HEAD, not acted on)
accepted: ok docs/specs/issue-lifecycle.spec.html at 3e23fd46c7f0 (owner Accept 2026-11-24T20:52:07.083Z, id spec:merge-guard:octo-feather::docs/specs/issue-lifecycle.spec.html)
spec: ok docs/specs/issue-lifecycle.spec.html identical to the accepted commit 3e23fd46c7f0
main: ok origin/main 7f1c2bf574b1 merged in by git, no conflict; each spec as accepted
status: ok docs/specs/issue-lifecycle.status.json: added acceptance-merge-guard-owner, acceptance-merge-guard-order, acceptance-merge-guard-head, acceptance-merge-relay-director-only; removed none; criterion text changed none; 94 kept unchanged; check passed
commit: ok 2c10efdfb57a spec status: merge-guard accepted at 3e23fd46, 4 new criteria planned (committed, check-owner-field passed; the only commit after the accepted one besides merges of main, docs/specs/issue-lifecycle.status.json alone)
push: dry run, stopped before the push; the PR body:
Spec acceptance: owner "Accept spec" on the review page (2026-11-24T20:52:07.083Z), id spec:merge-guard:octo-feather::docs/specs/issue-lifecycle.spec.html, commit 3e23fd46c7f0d39d18788e6b12000840fd64bc76.
Criteria: issue-lifecycle: 4 new, all planned (acceptance-merge-guard-owner, acceptance-merge-guard-order, acceptance-merge-guard-head, acceptance-merge-relay-director-only); 94 existing rows kept as they were (49 built); criterion text changed: none; removed: none.
Main 7f1c2bf574b1ab8c91bd9049a3b7dcca7dcc748a merged in by git, no conflict; each spec file identical to the accepted commit.
Open PRs on the same specs: #1380 (gh275) clean.

Stacked on the merge policy (PR #1248, on main). Touches docs/specs/issue-lifecycle.spec.html and docs/adr/0033; main 7f1c2bf5 merged in by git, no conflict (neither file changed on main since). No code.
exit 0
```

- main replayed: 7f1c2bf574b1 (first parent of merge e3f772dc; the main the director merged in (48e12510).)
- status docs/specs/issue-lifecycle.status.json: byte for byte equal (PR aa35694c vs replay 2c10efdf)
- status commit subject: original 'spec status: merge guard accepted at 3e23fd46, four new criteria planned'; replay 'spec status: merge-guard accepted at 3e23fd46, 4 new criteria planned' (prose, not compared)
- notes verbatim: yes
- match: commit: original ["3e23fd46c7f0d39d18788e6b12000840fd64bc76"]; replay ["3e23fd46c7f0d39d18788e6b12000840fd64bc76"]
- match: id: original ["spec:merge-guard:octo-feather::docs/specs/issue-lifecycle.spec.html"]; replay ["spec:merge-guard:octo-feather::docs/specs/issue-lifecycle.spec.html"]
- match: issue-lifecycle.built: original 49; replay 49
- match: issue-lifecycle.ids: original ["acceptance-merge-guard-owner", "acceptance-merge-guard-order", "acceptance-merge-guard-head", "acceptance-merge-relay-director-only"]; replay ["acceptance-merge-guard-owner", "acceptance-merge-guard-order", "acceptance-merge-guard-head", "acceptance-merge-relay-director-only"]
- match: issue-lifecycle.kept: original 94; replay 94
- match: issue-lifecycle.new: original 4; replay 4
- match: main: original ["7f1c2bf5"]; replay ["7f1c2bf574b1ab8c91bd9049a3b7dcca7dcc748a"]

- difference: at: original ["2026-11-24T20:52:07Z"]; replay ["2026-11-24T20:52:07.083Z"]; cause: hand error in the original (rounding): the Accept time written to the second; the command copies the hand-off's createdAt whole (same instant)
- difference: issue-lifecycle.removed: original "(not stated)"; replay []; cause: hand error in the original (omission): the body does not say none was removed; the command does (the PR's status diff removes no row)
- difference: overlap: original "(not stated)"; replay "#1380 (gh275) clean."; cause: changed context: the overlap step reads today's open PRs (gh pr list), not 24 Nov's; the original body has no overlap line (the step did not exist)

## run 1270 (#1270 spec/proven-built)

```
$ cd /home/exedev/scratch/gh1307/run/1270/w && GH_REPO=0xTomDaniel/octo-feather /home/exedev/src/octo-feather-gh275-1307/scripts/octo-feather-spec-pr --dry-run --notes /home/exedev/scratch/gh1307/run/1270/notes.md
overlap: ok #1367 gh1229 clean (trial merge with HEAD, not acted on)
overlap: ok #1380 gh275 clean (trial merge with HEAD, not acted on)
accepted: ok docs/specs/issue-lifecycle.spec.html at 5e2116385f4b (owner Accept 2026-11-24T23:42:05.343Z, id spec:proven-built:octo-feather::docs/specs/issue-lifecycle.spec.html)
accepted: ok docs/specs/quality.spec.html at 5e2116385f4b (owner Accept 2026-11-24T22:51:57.696Z, id spec:proven-built:octo-feather::docs/specs/quality.spec.html)
spec: ok docs/specs/issue-lifecycle.spec.html identical to the accepted commit 5e2116385f4b
spec: ok docs/specs/quality.spec.html identical to the accepted commit 5e2116385f4b
main: ok origin/main e3f772dccaaa already in HEAD
status: refused: docs/specs/quality.status.json: missing criterion acceptance-built-needs-paths
docs/specs/quality.status.json: missing criterion acceptance-reprove-main
docs/specs/quality.status.json: missing criterion acceptance-reprove-missing
docs/specs/quality.status.json: missing criterion acceptance-reprove-once
docs/specs/quality.status.json: missing criterion acceptance-reprove-row
docs/specs/quality.status.json: missing criterion acceptance-reprove-stale
docs/specs/quality.spec.html: anchor acceptance-built-needs-paths added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: anchor acceptance-reprove-main added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: anchor acceptance-reprove-missing added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: anchor acceptance-reprove-once added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: anchor acceptance-reprove-row added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: anchor acceptance-reprove-stale added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: anchor qc-reprove added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: criterion acceptance-built-needs-paths added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 needs a call of kind adds naming it; fix: log one in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: criterion acceptance-reprove-main added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 needs a call of kind adds naming it; fix: log one in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: criterion acceptance-reprove-missing added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 needs a call of kind adds naming it; fix: log one in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: criterion acceptance-reprove-once added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 needs a call of kind adds naming it; fix: log one in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: criterion acceptance-reprove-row added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 needs a call of kind adds naming it; fix: log one in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: criterion acceptance-reprove-stale added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 needs a call of kind adds naming it; fix: log one in quality.calls.jsonl (issue-lifecycle #gates-spec-calls); fix: as octo-feather-spec-status check says
exit 1
$ /home/exedev/src/octo-feather-gh275-1307/scripts/octo-feather-spec-status init docs/specs/quality.spec.html 5e2116385f4bdcbfce1b27b9e9a28d1da416efec
docs/specs/quality.status.json
exit 0
$ cd /home/exedev/scratch/gh1307/run/1270/w && GH_REPO=0xTomDaniel/octo-feather /home/exedev/src/octo-feather-gh275-1307/scripts/octo-feather-spec-pr --dry-run --notes /home/exedev/scratch/gh1307/run/1270/notes.md
overlap: ok #1367 gh1229 clean (trial merge with HEAD, not acted on)
overlap: ok #1380 gh275 clean (trial merge with HEAD, not acted on)
accepted: ok docs/specs/issue-lifecycle.spec.html at 5e2116385f4b (owner Accept 2026-11-24T23:42:05.343Z, id spec:proven-built:octo-feather::docs/specs/issue-lifecycle.spec.html)
accepted: ok docs/specs/quality.spec.html at 5e2116385f4b (owner Accept 2026-11-24T22:51:57.696Z, id spec:proven-built:octo-feather::docs/specs/quality.spec.html)
spec: ok docs/specs/issue-lifecycle.spec.html identical to the accepted commit 5e2116385f4b
spec: ok docs/specs/quality.spec.html identical to the accepted commit 5e2116385f4b
main: ok origin/main e3f772dccaaa already in HEAD
status: ok docs/specs/issue-lifecycle.status.json: added acceptance-status-record; removed none; criterion text changed acceptance-built-in-merge, acceptance-merge-ask-no-criterion; 98 kept unchanged; check passed
status: ok docs/specs/quality.status.json: added acceptance-reprove-stale, acceptance-reprove-row, acceptance-reprove-missing, acceptance-reprove-main, acceptance-reprove-once, acceptance-built-needs-paths; removed none; criterion text changed acceptance-gate-green, acceptance-fast-affected, acceptance-gate-recipes-first, acceptance-fast-slot-free, acceptance-fast-hook, acceptance-setup-not-factory, acceptance-hook-machine-commit, acceptance-public-surfaces, acceptance-edge-validated, acceptance-gate-time-targets, acceptance-test-cpu-shown, acceptance-test-cpu-budget, acceptance-qa-repeats, acceptance-qa-cost, acceptance-qa-baseline, acceptance-qa-analyst, acceptance-qa-evidence-block, acceptance-qa-review, acceptance-qa-history, acceptance-qa-tuning-method, acceptance-qc-capture, acceptance-one-execution, acceptance-one-execution-incomplete, acceptance-review-test-adequacy, acceptance-prior-art-extends, acceptance-review-unvalidated-edge, acceptance-qc-capture-browser, acceptance-qc-same-verdict, acceptance-qc-advisory, acceptance-qc-insufficient, acceptance-qc-fallback, acceptance-qc-eval-verdict, acceptance-qc-sandbox-maintained, acceptance-qc-sandbox-cost, acceptance-qc-carry, acceptance-built-links, acceptance-evidence-stale; 58 kept unchanged; check passed
commit: ok 095e93efb0e0 spec status: proven-built accepted at 5e211638, 7 new criteria planned (committed, check-owner-field passed; the only commit after the accepted one besides merges of main, docs/specs/issue-lifecycle.status.json, docs/specs/quality.status.json alone)
push: dry run, stopped before the push; the PR body:
Spec acceptance: owner "Accept spec" on the review page (2026-11-24T23:42:05.343Z), id spec:proven-built:octo-feather::docs/specs/issue-lifecycle.spec.html, commit 5e2116385f4bdcbfce1b27b9e9a28d1da416efec.
Spec acceptance: owner "Accept spec" on the review page (2026-11-24T22:51:57.696Z), id spec:proven-built:octo-feather::docs/specs/quality.spec.html, commit 5e2116385f4bdcbfce1b27b9e9a28d1da416efec.
Criteria: issue-lifecycle: 1 new, all planned (acceptance-status-record); 98 existing rows kept as they were (49 built); criterion text changed: acceptance-built-in-merge, acceptance-merge-ask-no-criterion; removed: none.
Criteria: quality: 6 new, all planned (acceptance-reprove-stale, acceptance-reprove-row, acceptance-reprove-missing, acceptance-reprove-main, acceptance-reprove-once, acceptance-built-needs-paths); 58 existing rows kept as they were (48 built); criterion text changed: acceptance-gate-green, acceptance-fast-affected, acceptance-gate-recipes-first, acceptance-fast-slot-free, acceptance-fast-hook, acceptance-setup-not-factory, acceptance-hook-machine-commit, acceptance-public-surfaces, acceptance-edge-validated, acceptance-gate-time-targets, acceptance-test-cpu-shown, acceptance-test-cpu-budget, acceptance-qa-repeats, acceptance-qa-cost, acceptance-qa-baseline, acceptance-qa-analyst, acceptance-qa-evidence-block, acceptance-qa-review, acceptance-qa-history, acceptance-qa-tuning-method, acceptance-qc-capture, acceptance-one-execution, acceptance-one-execution-incomplete, acceptance-review-test-adequacy, acceptance-prior-art-extends, acceptance-review-unvalidated-edge, acceptance-qc-capture-browser, acceptance-qc-same-verdict, acceptance-qc-advisory, acceptance-qc-insufficient, acceptance-qc-fallback, acceptance-qc-eval-verdict, acceptance-qc-sandbox-maintained, acceptance-qc-sandbox-cost, acceptance-qc-carry, acceptance-built-links, acceptance-evidence-stale; removed: none.
Open PRs on the same specs: #1367 (gh1229) clean; #1380 (gh275) clean.

Carries docs/adr/0034 and a GLOSSARY edit. One commit on main e3f772dc. No code. Build notes that are not spec text (the shaper's lists: /home/exedev/scratch/change2/w2/REPORT.md): the lane that builds the status check flips the 93 record-less built rows to planned in the same change; qc.toml covers for 23 built rows; 8 built rows name test files gone from main.
exit 0
```

- main replayed: e3f772dccaaa (main's tip (since 21:31Z) when the status commit 03c12dd6 was made (23:43Z) and the branch's base. The merge's first parent, f91867d7 (#1265, 23:46Z), landed 3 minutes after the status commit: replayed too, as run 1270-f91867d7.)
- status docs/specs/issue-lifecycle.status.json: byte for byte equal (PR 03c12dd6 vs replay 095e93ef)
- status docs/specs/quality.status.json: byte for byte equal (PR 03c12dd6 vs replay 095e93ef)
- status commit subject: original 'spec status: built means proven accepted at 5e211638, seven new criteria planned'; replay 'spec status: proven-built accepted at 5e211638, 7 new criteria planned' (prose, not compared)
- notes verbatim: yes
- match: issue-lifecycle.ids: original ["acceptance-status-record"]; replay ["acceptance-status-record"]
- match: issue-lifecycle.new: original 1; replay 1
- match: main: original []; replay []
- match: quality.ids: original ["acceptance-reprove-stale", "acceptance-reprove-row", "acceptance-reprove-missing", "acceptance-reprove-main", "acceptance-reprove-once", "acceptance-built-needs-paths"]; replay ["acceptance-reprove-stale", "acceptance-reprove-row", "acceptance-reprove-missing", "acceptance-reprove-main", "acceptance-reprove-once", "acceptance-built-needs-paths"]
- match: quality.new: original 6; replay 6

- difference: first run exit: original 0; replay 1; cause: command defect (#1305, status step, several specs): after the first spec's init the step runs octo-feather-spec-status check on the whole docs/specs dir, before the later specs' init, so a later spec that adds criteria fails the check (missing criterion, no call names it); the refusal's fix (init that spec) and a rerun pass. The original director ran init on every spec before any check
- difference: quality.reworded vs the PR's own: git reference (main's tip vs the accepted commit) "none"; replay "acceptance-gate-green, acceptance-fast-affected, acceptance-gate-recipes-first, acceptance-fast-slot-free, acceptance-fast-hook, acceptance-setup-not-factory, acceptance-hook-machine-commit, acceptance-public-surfaces, acceptance-edge-validated, acceptance-gate-time-targets, acceptance-test-cpu-shown, acceptance-test-cpu-budget, acceptance-qa-repeats, acceptance-qa-cost, acceptance-qa-baseline, acceptance-qa-analyst, acceptance-qa-evidence-block, acceptance-qa-review, acceptance-qa-history, acceptance-qa-tuning-method, acceptance-qc-capture, acceptance-one-execution, acceptance-one-execution-incomplete, acceptance-review-test-adequacy, acceptance-prior-art-extends, acceptance-review-unvalidated-edge, acceptance-qc-capture-browser, acceptance-qc-same-verdict, acceptance-qc-advisory, acceptance-qc-insufficient, acceptance-qc-fallback, acceptance-qc-eval-verdict, acceptance-qc-sandbox-maintained, acceptance-qc-sandbox-cost, acceptance-qc-carry, acceptance-built-links, acceptance-evidence-stale"; cause: command defect (#1305, status step): 'criterion text changed' counts every kept criterion whose text differs from the spec at main's status accepted_commit, so it also names criteria lanes already reworded on main (spec calls) since that spec was last accepted; the PR's own change (main's tip vs the accepted commit) is the reference here (the PR rewords no quality criterion; all named were reworded on main since 44c4b559)
- difference: at: original ["2026-11-24T22:51:57Z", "2026-11-24T23:42:05Z"]; replay ["2026-11-24T23:42:05.343Z", "2026-11-24T22:51:57.696Z"]; cause: hand error in the original (merging and rounding): one line naming both specs' Accept times to the second; the command gives one line per distinct acceptance (the two rows' ids differ), createdAt whole
- difference: commit: original ["5e2116385f4bdcbfce1b27b9e9a28d1da416efec"]; replay ["5e2116385f4bdcbfce1b27b9e9a28d1da416efec", "5e2116385f4bdcbfce1b27b9e9a28d1da416efec"]; cause: same commit on both acceptance lines (one line per row id)
- difference: id: original ["spec:proven-built:octo-feather"]; replay ["spec:proven-built:octo-feather::docs/specs/issue-lifecycle.spec.html", "spec:proven-built:octo-feather::docs/specs/quality.spec.html"]; cause: hand error in the original (merging): the two rows' ids written as one (spec:proven-built:octo-feather (quality and issue-lifecycle)); the command names each row's id
- difference: issue-lifecycle.built: original "(not stated)"; replay 49; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: issue-lifecycle.kept: original "(not stated)"; replay 98; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: issue-lifecycle.removed: original "(not stated)"; replay []; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: issue-lifecycle.reworded: original "(not stated)"; replay "acceptance-built-in-merge, acceptance-merge-ask-no-criterion"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (how wide its list is: the 'vs the PR's own' difference, when there is one)
- difference: overlap: original "(not stated)"; replay "#1367 (gh1229) clean; #1380 (gh275) clean."; cause: changed context: the overlap step reads today's open PRs (gh pr list), not 24 Nov's; the original body has no overlap line (the step did not exist)
- difference: quality.built: original "(not stated)"; replay 48; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: quality.kept: original "(not stated)"; replay 58; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: quality.removed: original "(not stated)"; replay []; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: quality.reworded: original "(not stated)"; replay "acceptance-gate-green, acceptance-fast-affected, acceptance-gate-recipes-first, acceptance-fast-slot-free, acceptance-fast-hook, acceptance-setup-not-factory, acceptance-hook-machine-commit, acceptance-public-surfaces, acceptance-edge-validated, acceptance-gate-time-targets, acceptance-test-cpu-shown, acceptance-test-cpu-budget, acceptance-qa-repeats, acceptance-qa-cost, acceptance-qa-baseline, acceptance-qa-analyst, acceptance-qa-evidence-block, acceptance-qa-review, acceptance-qa-history, acceptance-qa-tuning-method, acceptance-qc-capture, acceptance-one-execution, acceptance-one-execution-incomplete, acceptance-review-test-adequacy, acceptance-prior-art-extends, acceptance-review-unvalidated-edge, acceptance-qc-capture-browser, acceptance-qc-same-verdict, acceptance-qc-advisory, acceptance-qc-insufficient, acceptance-qc-fallback, acceptance-qc-eval-verdict, acceptance-qc-sandbox-maintained, acceptance-qc-sandbox-cost, acceptance-qc-carry, acceptance-built-links, acceptance-evidence-stale"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (how wide its list is: the 'vs the PR's own' difference, when there is one)

## run 1270-f91867d7 (#1270 spec/proven-built)

```
$ cd /home/exedev/scratch/gh1307/run/1270-f91867d7/w && GH_REPO=0xTomDaniel/octo-feather /home/exedev/src/octo-feather-gh275-1307/scripts/octo-feather-spec-pr --dry-run --notes /home/exedev/scratch/gh1307/run/1270-f91867d7/notes.md
overlap: ok #1367 gh1229 clean (trial merge with HEAD, not acted on)
overlap: ok #1380 gh275 clean (trial merge with HEAD, not acted on)
accepted: ok docs/specs/issue-lifecycle.spec.html at 5e2116385f4b (owner Accept 2026-11-24T23:42:05.343Z, id spec:proven-built:octo-feather::docs/specs/issue-lifecycle.spec.html)
accepted: ok docs/specs/quality.spec.html at 5e2116385f4b (owner Accept 2026-11-24T22:51:57.696Z, id spec:proven-built:octo-feather::docs/specs/quality.spec.html)
spec: ok docs/specs/issue-lifecycle.spec.html identical to the accepted commit 5e2116385f4b
spec: ok docs/specs/quality.spec.html identical to the accepted commit 5e2116385f4b
main: ok origin/main f91867d72379 merged in by git, no conflict; each spec as accepted
status: refused: docs/specs/quality.status.json: missing criterion acceptance-built-needs-paths
docs/specs/quality.status.json: missing criterion acceptance-reprove-main
docs/specs/quality.status.json: missing criterion acceptance-reprove-missing
docs/specs/quality.status.json: missing criterion acceptance-reprove-once
docs/specs/quality.status.json: missing criterion acceptance-reprove-row
docs/specs/quality.status.json: missing criterion acceptance-reprove-stale
docs/specs/quality.spec.html: anchor acceptance-built-needs-paths added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: anchor acceptance-reprove-main added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: anchor acceptance-reprove-missing added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: anchor acceptance-reprove-once added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: anchor acceptance-reprove-row added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: anchor acceptance-reprove-stale added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: anchor qc-reprove added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 and no call names it; fix: the supervisor logs a call naming it in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: criterion acceptance-built-needs-paths added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 needs a call of kind adds naming it; fix: log one in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: criterion acceptance-reprove-main added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 needs a call of kind adds naming it; fix: log one in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: criterion acceptance-reprove-missing added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 needs a call of kind adds naming it; fix: log one in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: criterion acceptance-reprove-once added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 needs a call of kind adds naming it; fix: log one in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: criterion acceptance-reprove-row added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 needs a call of kind adds naming it; fix: log one in quality.calls.jsonl (issue-lifecycle #gates-spec-calls)
docs/specs/quality.spec.html: criterion acceptance-reprove-stale added since accepted_commit 44c4b559ef96419a88e355390ec4c4ac057bd612 needs a call of kind adds naming it; fix: log one in quality.calls.jsonl (issue-lifecycle #gates-spec-calls); fix: as octo-feather-spec-status check says
exit 1
$ /home/exedev/src/octo-feather-gh275-1307/scripts/octo-feather-spec-status init docs/specs/quality.spec.html 5e2116385f4bdcbfce1b27b9e9a28d1da416efec
docs/specs/quality.status.json
exit 0
$ cd /home/exedev/scratch/gh1307/run/1270-f91867d7/w && GH_REPO=0xTomDaniel/octo-feather /home/exedev/src/octo-feather-gh275-1307/scripts/octo-feather-spec-pr --dry-run --notes /home/exedev/scratch/gh1307/run/1270-f91867d7/notes.md
overlap: ok #1367 gh1229 clean (trial merge with HEAD, not acted on)
overlap: ok #1380 gh275 clean (trial merge with HEAD, not acted on)
accepted: ok docs/specs/issue-lifecycle.spec.html at 5e2116385f4b (owner Accept 2026-11-24T23:42:05.343Z, id spec:proven-built:octo-feather::docs/specs/issue-lifecycle.spec.html)
accepted: ok docs/specs/quality.spec.html at 5e2116385f4b (owner Accept 2026-11-24T22:51:57.696Z, id spec:proven-built:octo-feather::docs/specs/quality.spec.html)
spec: ok docs/specs/issue-lifecycle.spec.html identical to the accepted commit 5e2116385f4b
spec: ok docs/specs/quality.spec.html identical to the accepted commit 5e2116385f4b
main: ok origin/main f91867d72379 already in HEAD
status: ok docs/specs/issue-lifecycle.status.json: added acceptance-status-record; removed none; criterion text changed acceptance-built-in-merge, acceptance-merge-ask-no-criterion; 98 kept unchanged; check passed
status: ok docs/specs/quality.status.json: added acceptance-reprove-stale, acceptance-reprove-row, acceptance-reprove-missing, acceptance-reprove-main, acceptance-reprove-once, acceptance-built-needs-paths; removed none; criterion text changed acceptance-gate-green, acceptance-fast-affected, acceptance-gate-recipes-first, acceptance-fast-slot-free, acceptance-fast-hook, acceptance-setup-not-factory, acceptance-hook-machine-commit, acceptance-public-surfaces, acceptance-edge-validated, acceptance-gate-time-targets, acceptance-test-cpu-shown, acceptance-test-cpu-budget, acceptance-qa-repeats, acceptance-qa-cost, acceptance-qa-baseline, acceptance-qa-analyst, acceptance-qa-evidence-block, acceptance-qa-review, acceptance-qa-history, acceptance-qa-tuning-method, acceptance-qc-capture, acceptance-one-execution, acceptance-one-execution-incomplete, acceptance-review-test-adequacy, acceptance-prior-art-extends, acceptance-review-unvalidated-edge, acceptance-qc-capture-browser, acceptance-qc-same-verdict, acceptance-qc-advisory, acceptance-qc-insufficient, acceptance-qc-fallback, acceptance-qc-eval-verdict, acceptance-qc-sandbox-maintained, acceptance-qc-sandbox-cost, acceptance-qc-carry, acceptance-built-links, acceptance-evidence-stale; 58 kept unchanged; check passed
commit: ok 9c2eace4ddf7 spec status: proven-built accepted at 5e211638, 7 new criteria planned (committed, check-owner-field passed; the only commit after the accepted one besides merges of main, docs/specs/issue-lifecycle.status.json, docs/specs/quality.status.json alone)
push: dry run, stopped before the push; the PR body:
Spec acceptance: owner "Accept spec" on the review page (2026-11-24T23:42:05.343Z), id spec:proven-built:octo-feather::docs/specs/issue-lifecycle.spec.html, commit 5e2116385f4bdcbfce1b27b9e9a28d1da416efec.
Spec acceptance: owner "Accept spec" on the review page (2026-11-24T22:51:57.696Z), id spec:proven-built:octo-feather::docs/specs/quality.spec.html, commit 5e2116385f4bdcbfce1b27b9e9a28d1da416efec.
Criteria: issue-lifecycle: 1 new, all planned (acceptance-status-record); 98 existing rows kept as they were (49 built); criterion text changed: acceptance-built-in-merge, acceptance-merge-ask-no-criterion; removed: none.
Criteria: quality: 6 new, all planned (acceptance-reprove-stale, acceptance-reprove-row, acceptance-reprove-missing, acceptance-reprove-main, acceptance-reprove-once, acceptance-built-needs-paths); 58 existing rows kept as they were (48 built); criterion text changed: acceptance-gate-green, acceptance-fast-affected, acceptance-gate-recipes-first, acceptance-fast-slot-free, acceptance-fast-hook, acceptance-setup-not-factory, acceptance-hook-machine-commit, acceptance-public-surfaces, acceptance-edge-validated, acceptance-gate-time-targets, acceptance-test-cpu-shown, acceptance-test-cpu-budget, acceptance-qa-repeats, acceptance-qa-cost, acceptance-qa-baseline, acceptance-qa-analyst, acceptance-qa-evidence-block, acceptance-qa-review, acceptance-qa-history, acceptance-qa-tuning-method, acceptance-qc-capture, acceptance-one-execution, acceptance-one-execution-incomplete, acceptance-review-test-adequacy, acceptance-prior-art-extends, acceptance-review-unvalidated-edge, acceptance-qc-capture-browser, acceptance-qc-same-verdict, acceptance-qc-advisory, acceptance-qc-insufficient, acceptance-qc-fallback, acceptance-qc-eval-verdict, acceptance-qc-sandbox-maintained, acceptance-qc-sandbox-cost, acceptance-qc-carry, acceptance-built-links, acceptance-evidence-stale; removed: none.
Main f91867d7237984581d38deb58ae3acc0be1b6bf1 merged in by git, no conflict; each spec file identical to the accepted commit.
Open PRs on the same specs: #1367 (gh1229) clean; #1380 (gh275) clean.

Carries docs/adr/0034 and a GLOSSARY edit. One commit on main e3f772dc. No code. Build notes that are not spec text (the shaper's lists: /home/exedev/scratch/change2/w2/REPORT.md): the lane that builds the status check flips the 93 record-less built rows to planned in the same change; qc.toml covers for 23 built rows; 8 built rows name test files gone from main.
exit 0
```

- main replayed: f91867d72379 (the first parent of merge a386a1fc, as the ticket names it; main 3 minutes after the publication.)
- status docs/specs/issue-lifecycle.status.json: differs (PR 03c12dd6 vs replay 9c2eace4)
- status docs/specs/quality.status.json: byte for byte equal (PR 03c12dd6 vs replay 9c2eace4)
- status commit subject: original 'spec status: built means proven accepted at 5e211638, seven new criteria planned'; replay 'spec status: proven-built accepted at 5e211638, 7 new criteria planned' (prose, not compared)
- notes verbatim: yes
- match: issue-lifecycle.ids: original ["acceptance-status-record"]; replay ["acceptance-status-record"]
- match: issue-lifecycle.new: original 1; replay 1
- match: quality.ids: original ["acceptance-reprove-stale", "acceptance-reprove-row", "acceptance-reprove-missing", "acceptance-reprove-main", "acceptance-reprove-once", "acceptance-built-needs-paths"]; replay ["acceptance-reprove-stale", "acceptance-reprove-row", "acceptance-reprove-missing", "acceptance-reprove-main", "acceptance-reprove-once", "acceptance-built-needs-paths"]
- match: quality.new: original 6; replay 6

- difference: first run exit: original 0; replay 1; cause: command defect (#1305, status step, several specs): after the first spec's init the step runs octo-feather-spec-status check on the whole docs/specs dir, before the later specs' init, so a later spec that adds criteria fails the check (missing criterion, no call names it); the refusal's fix (init that spec) and a rerun pass. The original director ran init on every spec before any check
- difference: status docs/specs/issue-lifecycle.status.json acceptance-archive-tears-down: original PR head; replay replay; cause: changed context: #1265 (in main f91867d7) re-proved this built row (pr 1153 -> 1265, new record and commit); the replay merged main and keeps main's row, so its file equals what merged on main (a386a1fc's), byte for byte; the PR head predates #1265
- difference: status docs/specs/issue-lifecycle.status.json acceptance-merge-starts-routine: original PR head; replay replay; cause: changed context: #1265 (in main f91867d7) re-proved this built row (pr 1153 -> 1265, new record and commit); the replay merged main and keeps main's row, so its file equals what merged on main (a386a1fc's), byte for byte; the PR head predates #1265
- difference: quality.reworded vs the PR's own: git reference (main's tip vs the accepted commit) "none"; replay "acceptance-gate-green, acceptance-fast-affected, acceptance-gate-recipes-first, acceptance-fast-slot-free, acceptance-fast-hook, acceptance-setup-not-factory, acceptance-hook-machine-commit, acceptance-public-surfaces, acceptance-edge-validated, acceptance-gate-time-targets, acceptance-test-cpu-shown, acceptance-test-cpu-budget, acceptance-qa-repeats, acceptance-qa-cost, acceptance-qa-baseline, acceptance-qa-analyst, acceptance-qa-evidence-block, acceptance-qa-review, acceptance-qa-history, acceptance-qa-tuning-method, acceptance-qc-capture, acceptance-one-execution, acceptance-one-execution-incomplete, acceptance-review-test-adequacy, acceptance-prior-art-extends, acceptance-review-unvalidated-edge, acceptance-qc-capture-browser, acceptance-qc-same-verdict, acceptance-qc-advisory, acceptance-qc-insufficient, acceptance-qc-fallback, acceptance-qc-eval-verdict, acceptance-qc-sandbox-maintained, acceptance-qc-sandbox-cost, acceptance-qc-carry, acceptance-built-links, acceptance-evidence-stale"; cause: command defect (#1305, status step): 'criterion text changed' counts every kept criterion whose text differs from the spec at main's status accepted_commit, so it also names criteria lanes already reworded on main (spec calls) since that spec was last accepted; the PR's own change (main's tip vs the accepted commit) is the reference here (the PR rewords no quality criterion; all named were reworded on main since 44c4b559)
- difference: at: original ["2026-11-24T22:51:57Z", "2026-11-24T23:42:05Z"]; replay ["2026-11-24T23:42:05.343Z", "2026-11-24T22:51:57.696Z"]; cause: hand error in the original (merging and rounding): one line naming both specs' Accept times to the second; the command gives one line per distinct acceptance (the two rows' ids differ), createdAt whole
- difference: commit: original ["5e2116385f4bdcbfce1b27b9e9a28d1da416efec"]; replay ["5e2116385f4bdcbfce1b27b9e9a28d1da416efec", "5e2116385f4bdcbfce1b27b9e9a28d1da416efec"]; cause: same commit on both acceptance lines (one line per row id)
- difference: id: original ["spec:proven-built:octo-feather"]; replay ["spec:proven-built:octo-feather::docs/specs/issue-lifecycle.spec.html", "spec:proven-built:octo-feather::docs/specs/quality.spec.html"]; cause: hand error in the original (merging): the two rows' ids written as one (spec:proven-built:octo-feather (quality and issue-lifecycle)); the command names each row's id
- difference: issue-lifecycle.built: original "(not stated)"; replay 49; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: issue-lifecycle.kept: original "(not stated)"; replay 98; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: issue-lifecycle.removed: original "(not stated)"; replay []; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: issue-lifecycle.reworded: original "(not stated)"; replay "acceptance-built-in-merge, acceptance-merge-ask-no-criterion"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (how wide its list is: the 'vs the PR's own' difference, when there is one)
- difference: main: original []; replay ["f91867d7237984581d38deb58ae3acc0be1b6bf1"]; cause: changed context: main f91867d7 (#1265) landed 3 min after the status commit; replayed against it the command merges it (the original did not: GitHub merged it at a386a1fc)
- difference: overlap: original "(not stated)"; replay "#1367 (gh1229) clean; #1380 (gh275) clean."; cause: changed context: the overlap step reads today's open PRs (gh pr list), not 24 Nov's; the original body has no overlap line (the step did not exist)
- difference: quality.built: original "(not stated)"; replay 48; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: quality.kept: original "(not stated)"; replay 58; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: quality.removed: original "(not stated)"; replay []; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: quality.reworded: original "(not stated)"; replay "acceptance-gate-green, acceptance-fast-affected, acceptance-gate-recipes-first, acceptance-fast-slot-free, acceptance-fast-hook, acceptance-setup-not-factory, acceptance-hook-machine-commit, acceptance-public-surfaces, acceptance-edge-validated, acceptance-gate-time-targets, acceptance-test-cpu-shown, acceptance-test-cpu-budget, acceptance-qa-repeats, acceptance-qa-cost, acceptance-qa-baseline, acceptance-qa-analyst, acceptance-qa-evidence-block, acceptance-qa-review, acceptance-qa-history, acceptance-qa-tuning-method, acceptance-qc-capture, acceptance-one-execution, acceptance-one-execution-incomplete, acceptance-review-test-adequacy, acceptance-prior-art-extends, acceptance-review-unvalidated-edge, acceptance-qc-capture-browser, acceptance-qc-same-verdict, acceptance-qc-advisory, acceptance-qc-insufficient, acceptance-qc-fallback, acceptance-qc-eval-verdict, acceptance-qc-sandbox-maintained, acceptance-qc-sandbox-cost, acceptance-qc-carry, acceptance-built-links, acceptance-evidence-stale"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (how wide its list is: the 'vs the PR's own' difference, when there is one)

## run 1282 (#1282 spec/retire-fallback)

```
$ cd /home/exedev/scratch/gh1307/run/1282/w && GH_REPO=0xTomDaniel/octo-feather /home/exedev/src/octo-feather-gh275-1307/scripts/octo-feather-spec-pr --dry-run --notes /home/exedev/scratch/gh1307/run/1282/notes.md
overlap: ok #1367 gh1229 clean (trial merge with HEAD, not acted on)
overlap: ok #1380 gh275 clean (trial merge with HEAD, not acted on)
accepted: ok docs/specs/issue-lifecycle.spec.html at d08cd606cc89 (owner Accept 2026-11-25T01:35:50.647Z, id spec:retire-fallback:octo-feather::docs/specs/issue-lifecycle.spec.html)
accepted: ok docs/specs/quality.spec.html at d08cd606cc89 (owner Accept 2026-11-25T01:33:51.440Z, id spec:retire-fallback:octo-feather::docs/specs/quality.spec.html)
accepted: ok docs/specs/roles.spec.html at d08cd606cc89 (owner Accept 2026-11-25T01:35:03.494Z, id spec:retire-fallback:octo-feather::docs/specs/roles.spec.html)
accepted: ok docs/specs/skills.spec.html at d08cd606cc89 (owner Accept 2026-11-25T01:38:05.278Z, id spec:retire-fallback:octo-feather::docs/specs/skills.spec.html)
spec: ok docs/specs/issue-lifecycle.spec.html identical to the accepted commit d08cd606cc89
spec: ok docs/specs/quality.spec.html identical to the accepted commit d08cd606cc89
spec: ok docs/specs/roles.spec.html identical to the accepted commit d08cd606cc89
spec: ok docs/specs/skills.spec.html identical to the accepted commit d08cd606cc89
main: ok origin/main a386a1fc3239 merged in by git, no conflict; each spec as accepted
status: ok docs/specs/issue-lifecycle.status.json: added none; removed none; criterion text changed none; 99 kept unchanged; check passed
status: ok docs/specs/quality.status.json: added none; removed none; criterion text changed acceptance-qc-fallback, acceptance-qc-sandbox-maintained; 64 kept unchanged; check passed
status: ok docs/specs/roles.status.json: added none; removed none; criterion text changed acceptance-codemode-every-role, acceptance-web-roles; 32 kept unchanged; check passed
status: ok docs/specs/skills.status.json: added none; removed none; criterion text changed acceptance-launch-refuses-unloaded, acceptance-repo-skill-roles, acceptance-browser; 13 kept unchanged; check passed
commit: ok 3424e2708674 spec status: retire-fallback accepted at d08cd606, no criterion added or removed (committed, check-owner-field passed; the only commit after the accepted one besides merges of main, docs/specs/issue-lifecycle.status.json, docs/specs/quality.status.json, docs/specs/roles.status.json, docs/specs/skills.status.json alone)
push: dry run, stopped before the push; the PR body:
Spec acceptance: owner "Accept spec" on the review page (2026-11-25T01:35:50.647Z), id spec:retire-fallback:octo-feather::docs/specs/issue-lifecycle.spec.html, commit d08cd606cc897be8a132accd612449f2f92047b0.
Spec acceptance: owner "Accept spec" on the review page (2026-11-25T01:33:51.440Z), id spec:retire-fallback:octo-feather::docs/specs/quality.spec.html, commit d08cd606cc897be8a132accd612449f2f92047b0.
Spec acceptance: owner "Accept spec" on the review page (2026-11-25T01:35:03.494Z), id spec:retire-fallback:octo-feather::docs/specs/roles.spec.html, commit d08cd606cc897be8a132accd612449f2f92047b0.
Spec acceptance: owner "Accept spec" on the review page (2026-11-25T01:38:05.278Z), id spec:retire-fallback:octo-feather::docs/specs/skills.spec.html, commit d08cd606cc897be8a132accd612449f2f92047b0.
Criteria: issue-lifecycle: no new criterion; 99 existing rows kept as they were (49 built); criterion text changed: none; removed: none.
Criteria: quality: no new criterion; 64 existing rows kept as they were (48 built); criterion text changed: acceptance-qc-fallback, acceptance-qc-sandbox-maintained; removed: none.
Criteria: roles: no new criterion; 32 existing rows kept as they were (20 built); criterion text changed: acceptance-codemode-every-role, acceptance-web-roles; removed: none.
Criteria: skills: no new criterion; 13 existing rows kept as they were (11 built); criterion text changed: acceptance-launch-refuses-unloaded, acceptance-repo-skill-roles, acceptance-browser; removed: none.
Main a386a1fc3239645ae15aa2c9abe27844e1d978da merged in by git, no conflict; each spec file identical to the accepted commit.
Open PRs on the same specs: #1367 (gh1229) clean; #1380 (gh275) clean.

Carries docs/adr/0035, a superseded line on ADR 0022 and a GLOSSARY edit. Stacked on PR #1270 (on main at a386a1fc); main merged in by git, no conflict; each spec file identical to the accepted commit. No code. Build notes that are not spec text: remove agents/qc-judge.md, the fallback path in octo-feather-qc, its tests and the qc.toml and verify-skill mentions; return the five fallback-built rows to planned (comms#acceptance-autonomous-local, comms#acceptance-no-routine-traffic, roles#acceptance-delegated-pr, roles#acceptance-supervisor-delegates-execution, roles#acceptance-web-roles).
exit 0
```

- main replayed: a386a1fc3239 (first parent of merge 32130e87; the main the director merged in (ad24f87c).)
- status docs/specs/issue-lifecycle.status.json: byte for byte equal (PR 5e3ecc2a vs replay 3424e270)
- status docs/specs/quality.status.json: byte for byte equal (PR 5e3ecc2a vs replay 3424e270)
- status docs/specs/roles.status.json: byte for byte equal (PR 5e3ecc2a vs replay 3424e270)
- status docs/specs/skills.status.json: byte for byte equal (PR 5e3ecc2a vs replay 3424e270)
- status commit subject: original 'spec status: retiring the fallback judge accepted at d08cd606, no criterion added or removed'; replay 'spec status: retire-fallback accepted at d08cd606, no criterion added or removed' (prose, not compared)
- notes verbatim: yes
- match: issue-lifecycle.new: original 0; replay 0
- match: issue-lifecycle.removed: original []; replay []
- match: quality.new: original 0; replay 0
- match: quality.removed: original []; replay []
- match: roles.new: original 0; replay 0
- match: roles.removed: original []; replay []
- match: skills.new: original 0; replay 0
- match: skills.removed: original []; replay []

- difference: skills.reworded vs the PR's own: git reference (main's tip vs the accepted commit) "acceptance-repo-skill-roles"; replay "acceptance-launch-refuses-unloaded, acceptance-repo-skill-roles, acceptance-browser"; cause: command defect (#1305, status step): 'criterion text changed' counts every kept criterion whose text differs from the spec at main's status accepted_commit, so it also names criteria lanes already reworded on main (spec calls) since that spec was last accepted; the PR's own change (main's tip vs the accepted commit) is the reference here (acceptance-launch-refuses-unloaded and acceptance-browser were reworded on main since 72636f5e)
- difference: at: original ["2026-11-25"]; replay ["2026-11-25T01:35:50.647Z", "2026-11-25T01:33:51.440Z", "2026-11-25T01:35:03.494Z", "2026-11-25T01:38:05.278Z"]; cause: hand error in the original (omission): the Accept date only (2026-11-25); the command gives each row's createdAt
- difference: commit: original ["d08cd606cc897be8a132accd612449f2f92047b0"]; replay ["d08cd606cc897be8a132accd612449f2f92047b0", "d08cd606cc897be8a132accd612449f2f92047b0", "d08cd606cc897be8a132accd612449f2f92047b0", "d08cd606cc897be8a132accd612449f2f92047b0"]; cause: same commit on each of the four acceptance lines (one line per row id)
- difference: id: original []; replay ["spec:retire-fallback:octo-feather::docs/specs/issue-lifecycle.spec.html", "spec:retire-fallback:octo-feather::docs/specs/quality.spec.html", "spec:retire-fallback:octo-feather::docs/specs/roles.spec.html", "spec:retire-fallback:octo-feather::docs/specs/skills.spec.html"]; cause: hand error in the original (omission): names the review row (retire-fallback), not the ids; the command gives the four row ids
- difference: issue-lifecycle.built: original "(not stated)"; replay 49; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: issue-lifecycle.kept: original "(not stated)"; replay 99; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: main: original ["(no commit named)"]; replay ["a386a1fc3239645ae15aa2c9abe27844e1d978da"]; cause: hand error in the original (omission): 'main merged in by git' names no commit; the command names a386a1fc
- difference: overlap: original "(not stated)"; replay "#1367 (gh1229) clean; #1380 (gh275) clean."; cause: changed context: the overlap step reads today's open PRs (gh pr list), not 24 Nov's; the original body has no overlap line (the step did not exist)
- difference: quality.built: original "(not stated)"; replay 48; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: quality.kept: original "(not stated)"; replay 64; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: quality.reworded: original "(not stated)"; replay "acceptance-qc-fallback, acceptance-qc-sandbox-maintained"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (how wide its list is: the 'vs the PR's own' difference, when there is one)
- difference: roles.built: original "(not stated)"; replay 20; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: roles.kept: original "(not stated)"; replay 32; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: roles.reworded: original "(not stated)"; replay "acceptance-codemode-every-role, acceptance-web-roles"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (how wide its list is: the 'vs the PR's own' difference, when there is one)
- difference: skills.built: original "(not stated)"; replay 11; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: skills.kept: original "(not stated)"; replay 13; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: skills.reworded: original "(not stated)"; replay "acceptance-launch-refuses-unloaded, acceptance-repo-skill-roles, acceptance-browser"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (how wide its list is: the 'vs the PR's own' difference, when there is one)

| run | PR | command (exit) | status files | body facts matched | body facts differing | differences explained / unexplained |
| --- | --- | --- | --- | --- | --- | --- |
| 1248 | #1248 | 0 | 1/1 byte equal | 5 | 8 | 8 / 0 |
| 1264 | #1264 | 0 | 1/1 byte equal | 7 | 3 | 3 / 0 |
| 1270 | #1270 | 1 then 0 (fix, rerun) | 2/2 byte equal | 5 | 13 | 14 / 0 |
| 1270-f91867d7 | #1270 | 1 then 0 (fix, rerun) | 1/2 byte equal | 4 | 14 | 17 / 0 |
| 1282 | #1282 | 0 | 4/4 byte equal | 8 | 17 | 17 / 0 |

replay: 0 unexplained, 0 stale explanations
