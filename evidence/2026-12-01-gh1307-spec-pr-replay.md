# gh1307: octo-feather-spec-pr replayed on the four spec publications of 24-25 Nov

Ticket #1307 (lane gh275, design #275 issuecomment-7168179270, owner ruling 2026-11-25 on #275). First run at lane head 3e3b0043, 2026-12-01; rerun after merging gh275 at 5b15aed1, which holds #1305's fix of both defects this replay found (3d95f132). Rerun again after review round 8b1a0130 (unlisted-test-seam: the script loaded octo-feather-spec-status for its anchors()) at the merge with gh275 c490bc43: the reworded oracle is now literal lists read by hand from git (below). The outputs below are that run's.

One command reruns the whole comparison from scratch and exits 1 on an unexplained or stale-explained difference:

    evidence/2026-12-01-gh1307-spec-pr-replay.py

The script lives beside this file because evidence/ is the kit's place for frozen records of past runs and is outside the kit's lint, format and type sets (pyproject.toml extend-exclude `evidence/`, justfile shell-files): a one-off evidence lever, not a kit command (precedent: evidence/gh1343/survey.py). Its docstring says what it does. Being kit Python outside the gate's file set, it is checked by hand with the kit's own config (python skill: ruff, basedpyright strict): `uv run --locked --offline --no-sync ruff check --no-force-exclude <it>` (all checks passed), `ruff format --no-force-exclude --check <it>` (formatted), `basedpyright --baselinefile <a scratch file> <it>` (0 errors; a scratch baseline, since basedpyright on one file rewrites the kit's .basedpyright/baseline.json). Stdlib only, as the kit's scripts: typed dataclasses for publications, original facts and results; gh's JSON and the status files validated at their edge by hand, as octo-feather-spec-pr does. It reads only the command's public output (stdout, exit) and git; it loads or imports no kit script. Negative proofs: the same script with one explanation deleted (`("1264", "at")`) exits 1 naming `UNEXPLAINED: at`; with REWORDED's #1282 skills list emptied it exits 1 naming `UNEXPLAINED: skills.reworded vs the git diff`.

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
| 1248 | #1248 | 0 | 1/1 byte equal | 6 | 7 | 7 / 0 |
| 1264 | #1264 | 0 | 1/1 byte equal | 8 | 3 | 3 / 0 |
| 1270 | #1270 | 0 | 2/2 byte equal | 7 | 11 | 11 / 0 |
| 1270-f91867d7 | #1270 | 0 | 1/2 byte equal | 6 | 12 | 14 / 0 |
| 1282 | #1282 | 0 | 4/4 byte equal | 12 | 16 | 16 / 0 |

Every status file of the four publications, replayed against main as it stood at the publication, is byte for byte the PR's: 8 of 8. The one status difference (run 1270-f91867d7, two issue-lifecycle rows) is changed context: #1265 re-proved those rows on main 3 minutes after the publication, and the replay's file equals what merged on main (a386a1fc's) byte for byte.

The acceptance id, accepted commit, new-criteria count and ids and built/kept counts the originals state all match where stated. Every body difference is the original stating less (rounded Accept times, merged ids, counts or ids left out, a main merge named without its commit) or prose in the fact paragraph, the overlap line (changed context: today's open PRs, #1367 and #1380, a step that did not exist on 24 Nov). No difference has the cause command defect. The notes are verbatim in all five runs, and each spec's 'criterion text changed' equals, as a set, the list read by hand from the git diff (next section).

## Reworded criteria, read from git

The script's REWORDED holds, per run and spec, the kept criteria whose text the publication changes, read by hand in the mirror (/home/exedev/scratch/gh1307/mirror.git) and compared as sets with the --dry-run body's `criterion text changed`. How:

1. Every criterion is one line: `git show <rev>:docs/specs/<spec>.spec.html | grep -c '<[a-z]* data-acceptance-criterion'` equals `grep -c '^<p data-acceptance-criterion'` at each accepted commit (issue-lifecycle 94, 98, 99, 99; quality 64, 64; roles 32; skills 13), and no criterion line lacks its closing `</p>`, at main and at the accepted commit. So a criterion's text changed exactly when its line is in the diff.
2. Per run and spec: `git diff -U0 <main> <accepted> -- docs/specs/<spec>.spec.html | grep -E '^[-+]<p data-acceptance-criterion'`, each line's `data-anchor` read off its opening tag. An anchor with an added line only is a new criterion; with both a removed and an added line, a reworded one. (A first, looser grep for `data-acceptance-criterion` anywhere in the line also caught the prose paragraph `spec-status-file`, which names the attribute in its text: not a criterion.)
3. Each reworded id is a row of main's status file (`git show <main>:docs/specs/<spec>.status.json | jq '.criteria["<id>"].status'`: planned or built, never absent), so a kept row.

What it showed:

| run | main..accepted | spec | added only | removed and added (reworded) |
| --- | --- | --- | --- | --- |
| 1248 | 7b39556a..38721149 | issue-lifecycle | the 24 new ids | acceptance-kickoff-lanes, acceptance-lane-from-main (planned on main) |
| 1264 | 7f1c2bf5..3e23fd46 | issue-lifecycle | the 4 new ids | none |
| 1270, 1270-f91867d7 | e3f772dc..5e211638, f91867d7..5e211638 | issue-lifecycle | acceptance-status-record | acceptance-built-in-merge (planned), acceptance-merge-ask-no-criterion (built) |
| 1270, 1270-f91867d7 | same | quality | the 6 new ids | none |
| 1282 | a386a1fc..d08cd606 | issue-lifecycle | none | none |
| 1282 | same | quality | none | acceptance-qc-fallback, acceptance-qc-sandbox-maintained (built) |
| 1282 | same | roles | none | acceptance-codemode-every-role, acceptance-web-roles (built) |
| 1282 | same | skills | none | acceptance-repo-skill-roles (built) |

## Product defects found: both fixed by #1305 at 3d95f132

The first run, at 3e3b0043, found two defects in the status step (#1305 built it). Both are fixed at 3d95f132, and the rerun at 5b15aed1 shows it: the 8 explanations the script held for them all went stale (none of the differences appeared) and were dropped.

1. Several specs, a later one adding criteria: the status step refused. After each spec's init it ran `octo-feather-spec-status check docs/specs`, before the later specs were initialized, so #1270 (issue-lifecycle, then quality adding 6) exited 1 at `status` (quality.status.json missing criteria, no call names them); the refusal's fix (init quality) and a rerun passed, byte for byte the PR's. At 3d95f132 every spec is initialized before one check: runs 1270 and 1270-f91867d7 exit 0 at the first run.
2. 'criterion text changed' named more than the PR changed: it compared against the spec at main's status accepted_commit, so it named criteria lanes had already reworded on main (#1248: 31 named, the PR rewords 2; #1270 quality: 37, the PR rewords none; #1282 skills: 3, the PR rewords 1). At 3d95f132 it is the PR's own change: #1248 acceptance-kickoff-lanes, acceptance-lane-from-main; #1270 quality none; #1282 skills acceptance-repo-skill-roles, each equal to the list read from git.

Not a defect, noted: the command writes the status commit subject with the slug and a digit count (`spec status: merge-tiers accepted at 38721149, 24 new criteria planned`) where the director wrote a title (`spec status: merge policy accepted at 38721149, new criteria planned`); the subject is prose, not compared.

## The replay's output (the demo: `octo-feather-spec-pr --dry-run --notes notes.md` per publication) and every fact compared

## run 1248 (#1248 spec/merge-tiers)

```
$ cd /home/exedev/scratch/gh1307/run/1248/w && GH_REPO=0xTomDaniel/octo-feather /home/exedev/src/octo-feather-gh275-1307/scripts/octo-feather-spec-pr --dry-run --notes /home/exedev/scratch/gh1307/run/1248/notes.md
overlap: ok #1380 gh275 clean (trial merge with HEAD, not acted on)
accepted: ok docs/specs/issue-lifecycle.spec.html at 387211490351 (owner Accept 2026-11-24T19:44:23.581Z, id spec:merge-tiers:octo-feather::docs/specs/issue-lifecycle.spec.html)
spec: ok docs/specs/issue-lifecycle.spec.html identical to the accepted commit 387211490351
main: ok origin/main 7b39556a6f17 merged in by git, no conflict; each spec as accepted
status: ok docs/specs/issue-lifecycle.status.json: added acceptance-tier-one, acceptance-tier-clarify, acceptance-tier-optout-cleared, acceptance-tier-optout-uncleared, acceptance-tier-adds, acceptance-tier-weakens, acceptance-tier-ruled, acceptance-tier-ruling-unconfirmed, acceptance-tier-failed, acceptance-tier-owner-decision, acceptance-tier-code-owner, acceptance-tier-highest, acceptance-tier-spec-pr, acceptance-tier-self-merge, acceptance-tier-order-waits, acceptance-tier-relayed, acceptance-tier-three-waits, acceptance-merge-digest, acceptance-merge-digest-veto, acceptance-lane-start-usage, acceptance-lane-start-room, acceptance-lane-start-clear, acceptance-lane-start-unread, acceptance-lane-start-carried; removed none; criterion text changed acceptance-kickoff-lanes, acceptance-lane-from-main; 70 kept unchanged; check passed
commit: ok 8d2483ae88c9 spec status: merge-tiers accepted at 38721149, 24 new criteria planned (committed, check-owner-field passed; the only commit after the accepted one besides merges of main, docs/specs/issue-lifecycle.status.json alone)
push: dry run, stopped before the push; the PR body:
Spec acceptance: owner "Accept spec" on the review page (2026-11-24T19:44:23.581Z), id spec:merge-tiers:octo-feather::docs/specs/issue-lifecycle.spec.html, commit 387211490351e1f775853b4e990f97b6dd205639.
Criteria: issue-lifecycle: 24 new, all planned (acceptance-tier-one, acceptance-tier-clarify, acceptance-tier-optout-cleared, acceptance-tier-optout-uncleared, acceptance-tier-adds, acceptance-tier-weakens, acceptance-tier-ruled, acceptance-tier-ruling-unconfirmed, acceptance-tier-failed, acceptance-tier-owner-decision, acceptance-tier-code-owner, acceptance-tier-highest, acceptance-tier-spec-pr, acceptance-tier-self-merge, acceptance-tier-order-waits, acceptance-tier-relayed, acceptance-tier-three-waits, acceptance-merge-digest, acceptance-merge-digest-veto, acceptance-lane-start-usage, acceptance-lane-start-room, acceptance-lane-start-clear, acceptance-lane-start-unread, acceptance-lane-start-carried); 70 existing rows kept as they were (47 built); criterion text changed: acceptance-kickoff-lanes, acceptance-lane-from-main; removed: none.
Main 7b39556a6f17b02665bf92194b302842a9fe5219 merged in by git, no conflict; each spec file identical to the accepted commit.
Open PRs on the same specs: #1380 (gh275) clean.

Carries docs/adr/0033 (supersedes parts of 0021 and 0031) and two GLOSSARY terms. No code. Summary of the decisions: spike-reports/merge-policy-decisions.md.
exit 0
```

- main replayed: 7b39556a6f17 (first parent of merge 38ae99ff; main's tip (19:41Z) when the status commit 08548de5 was made (19:45Z). The branch itself last merged main at d13a1e62 (d5c0f3bc, before the second Accept); 7b39556a (#1245) landed after and was never merged in.)
- status docs/specs/issue-lifecycle.status.json: byte for byte equal (PR 08548de5 vs replay 8d2483ae)
- status commit subject: original 'spec status: merge policy accepted at 38721149, new criteria planned'; replay 'spec status: merge-tiers accepted at 38721149, 24 new criteria planned' (prose, not compared)
- notes verbatim: yes
- match: issue-lifecycle.reworded vs the git diff: git diff ["acceptance-kickoff-lanes", "acceptance-lane-from-main"]; replay "acceptance-kickoff-lanes, acceptance-lane-from-main"
- match: commit: original ["387211490351e1f775853b4e990f97b6dd205639"]; replay ["387211490351e1f775853b4e990f97b6dd205639"]
- match: id: original ["spec:merge-tiers:octo-feather::docs/specs/issue-lifecycle.spec.html"]; replay ["spec:merge-tiers:octo-feather::docs/specs/issue-lifecycle.spec.html"]
- match: issue-lifecycle.built: original 47; replay 47
- match: issue-lifecycle.kept: original 70; replay 70
- match: issue-lifecycle.new: original 24; replay 24

- difference: at: original ["2026-11-24T19:44:23Z"]; replay ["2026-11-24T19:44:23.581Z"]; cause: hand error in the original (rounding): the Accept time written to the second; the command copies the hand-off's createdAt whole (same instant)
- difference: issue-lifecycle.ids: original "(not stated)"; replay ["acceptance-tier-one", "acceptance-tier-clarify", "acceptance-tier-optout-cleared", "acceptance-tier-optout-uncleared", "acceptance-tier-adds", "acceptance-tier-weakens", "acceptance-tier-ruled", "acceptance-tier-ruling-unconfirmed", "acceptance-tier-failed", "acceptance-tier-owner-decision", "acceptance-tier-code-owner", "acceptance-tier-highest", "acceptance-tier-spec-pr", "acceptance-tier-self-merge", "acceptance-tier-order-waits", "acceptance-tier-relayed", "acceptance-tier-three-waits", "acceptance-merge-digest", "acceptance-merge-digest-veto", "acceptance-lane-start-usage", "acceptance-lane-start-room", "acceptance-lane-start-clear", "acceptance-lane-start-unread", "acceptance-lane-start-carried"]; cause: hand error in the original (omission): the body gives the count, not the 24 ids; the command lists them
- difference: issue-lifecycle.removed: original "(not stated)"; replay []; cause: hand error in the original (omission): the body does not say none was removed; the command does (the PR's status diff removes no row)
- difference: issue-lifecycle.reworded: original "(not stated)"; replay "acceptance-kickoff-lanes, acceptance-lane-from-main"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (each run checks that list against REWORDED, read from the git diff)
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
commit: ok 89090db58541 spec status: merge-guard accepted at 3e23fd46, 4 new criteria planned (committed, check-owner-field passed; the only commit after the accepted one besides merges of main, docs/specs/issue-lifecycle.status.json alone)
push: dry run, stopped before the push; the PR body:
Spec acceptance: owner "Accept spec" on the review page (2026-11-24T20:52:07.083Z), id spec:merge-guard:octo-feather::docs/specs/issue-lifecycle.spec.html, commit 3e23fd46c7f0d39d18788e6b12000840fd64bc76.
Criteria: issue-lifecycle: 4 new, all planned (acceptance-merge-guard-owner, acceptance-merge-guard-order, acceptance-merge-guard-head, acceptance-merge-relay-director-only); 94 existing rows kept as they were (49 built); criterion text changed: none; removed: none.
Main 7f1c2bf574b1ab8c91bd9049a3b7dcca7dcc748a merged in by git, no conflict; each spec file identical to the accepted commit.
Open PRs on the same specs: #1380 (gh275) clean.

Stacked on the merge policy (PR #1248, on main). Touches docs/specs/issue-lifecycle.spec.html and docs/adr/0033; main 7f1c2bf5 merged in by git, no conflict (neither file changed on main since). No code.
exit 0
```

- main replayed: 7f1c2bf574b1 (first parent of merge e3f772dc; the main the director merged in (48e12510).)
- status docs/specs/issue-lifecycle.status.json: byte for byte equal (PR aa35694c vs replay 89090db5)
- status commit subject: original 'spec status: merge guard accepted at 3e23fd46, four new criteria planned'; replay 'spec status: merge-guard accepted at 3e23fd46, 4 new criteria planned' (prose, not compared)
- notes verbatim: yes
- match: issue-lifecycle.reworded vs the git diff: git diff []; replay "none"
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
status: ok docs/specs/issue-lifecycle.status.json: added acceptance-status-record; removed none; criterion text changed acceptance-built-in-merge, acceptance-merge-ask-no-criterion; 98 kept unchanged; check passed
status: ok docs/specs/quality.status.json: added acceptance-reprove-stale, acceptance-reprove-row, acceptance-reprove-missing, acceptance-reprove-main, acceptance-reprove-once, acceptance-built-needs-paths; removed none; criterion text changed none; 58 kept unchanged; check passed
commit: ok 24c7ba538cda spec status: proven-built accepted at 5e211638, 7 new criteria planned (committed, check-owner-field passed; the only commit after the accepted one besides merges of main, docs/specs/issue-lifecycle.status.json, docs/specs/quality.status.json alone)
push: dry run, stopped before the push; the PR body:
Spec acceptance: owner "Accept spec" on the review page (2026-11-24T23:42:05.343Z), id spec:proven-built:octo-feather::docs/specs/issue-lifecycle.spec.html, commit 5e2116385f4bdcbfce1b27b9e9a28d1da416efec.
Spec acceptance: owner "Accept spec" on the review page (2026-11-24T22:51:57.696Z), id spec:proven-built:octo-feather::docs/specs/quality.spec.html, commit 5e2116385f4bdcbfce1b27b9e9a28d1da416efec.
Criteria: issue-lifecycle: 1 new, all planned (acceptance-status-record); 98 existing rows kept as they were (49 built); criterion text changed: acceptance-built-in-merge, acceptance-merge-ask-no-criterion; removed: none.
Criteria: quality: 6 new, all planned (acceptance-reprove-stale, acceptance-reprove-row, acceptance-reprove-missing, acceptance-reprove-main, acceptance-reprove-once, acceptance-built-needs-paths); 58 existing rows kept as they were (48 built); criterion text changed: none; removed: none.
Open PRs on the same specs: #1367 (gh1229) clean; #1380 (gh275) clean.

Carries docs/adr/0034 and a GLOSSARY edit. One commit on main e3f772dc. No code. Build notes that are not spec text (the shaper's lists: /home/exedev/scratch/change2/w2/REPORT.md): the lane that builds the status check flips the 93 record-less built rows to planned in the same change; qc.toml covers for 23 built rows; 8 built rows name test files gone from main.
exit 0
```

- main replayed: e3f772dccaaa (main's tip (since 21:31Z) when the status commit 03c12dd6 was made (23:43Z) and the branch's base. The merge's first parent, f91867d7 (#1265, 23:46Z), landed 3 minutes after the status commit: replayed too, as run 1270-f91867d7.)
- status docs/specs/issue-lifecycle.status.json: byte for byte equal (PR 03c12dd6 vs replay 24c7ba53)
- status docs/specs/quality.status.json: byte for byte equal (PR 03c12dd6 vs replay 24c7ba53)
- status commit subject: original 'spec status: built means proven accepted at 5e211638, seven new criteria planned'; replay 'spec status: proven-built accepted at 5e211638, 7 new criteria planned' (prose, not compared)
- notes verbatim: yes
- match: issue-lifecycle.reworded vs the git diff: git diff ["acceptance-built-in-merge", "acceptance-merge-ask-no-criterion"]; replay "acceptance-built-in-merge, acceptance-merge-ask-no-criterion"
- match: quality.reworded vs the git diff: git diff []; replay "none"
- match: issue-lifecycle.ids: original ["acceptance-status-record"]; replay ["acceptance-status-record"]
- match: issue-lifecycle.new: original 1; replay 1
- match: main: original []; replay []
- match: quality.ids: original ["acceptance-reprove-stale", "acceptance-reprove-row", "acceptance-reprove-missing", "acceptance-reprove-main", "acceptance-reprove-once", "acceptance-built-needs-paths"]; replay ["acceptance-reprove-stale", "acceptance-reprove-row", "acceptance-reprove-missing", "acceptance-reprove-main", "acceptance-reprove-once", "acceptance-built-needs-paths"]
- match: quality.new: original 6; replay 6

- difference: at: original ["2026-11-24T22:51:57Z", "2026-11-24T23:42:05Z"]; replay ["2026-11-24T23:42:05.343Z", "2026-11-24T22:51:57.696Z"]; cause: hand error in the original (merging and rounding): one line naming both specs' Accept times to the second; the command gives one line per distinct acceptance (the two rows' ids differ), createdAt whole
- difference: commit: original ["5e2116385f4bdcbfce1b27b9e9a28d1da416efec"]; replay ["5e2116385f4bdcbfce1b27b9e9a28d1da416efec", "5e2116385f4bdcbfce1b27b9e9a28d1da416efec"]; cause: same commit on both acceptance lines (one line per row id)
- difference: id: original ["spec:proven-built:octo-feather"]; replay ["spec:proven-built:octo-feather::docs/specs/issue-lifecycle.spec.html", "spec:proven-built:octo-feather::docs/specs/quality.spec.html"]; cause: hand error in the original (merging): the two rows' ids written as one (spec:proven-built:octo-feather (quality and issue-lifecycle)); the command names each row's id
- difference: issue-lifecycle.built: original "(not stated)"; replay 49; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: issue-lifecycle.kept: original "(not stated)"; replay 98; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: issue-lifecycle.removed: original "(not stated)"; replay []; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: issue-lifecycle.reworded: original "(not stated)"; replay "acceptance-built-in-merge, acceptance-merge-ask-no-criterion"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (each run checks that list against REWORDED, read from the git diff)
- difference: overlap: original "(not stated)"; replay "#1367 (gh1229) clean; #1380 (gh275) clean."; cause: changed context: the overlap step reads today's open PRs (gh pr list), not 24 Nov's; the original body has no overlap line (the step did not exist)
- difference: quality.built: original "(not stated)"; replay 48; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: quality.kept: original "(not stated)"; replay 58; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: quality.removed: original "(not stated)"; replay []; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed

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
status: ok docs/specs/issue-lifecycle.status.json: added acceptance-status-record; removed none; criterion text changed acceptance-built-in-merge, acceptance-merge-ask-no-criterion; 98 kept unchanged; check passed
status: ok docs/specs/quality.status.json: added acceptance-reprove-stale, acceptance-reprove-row, acceptance-reprove-missing, acceptance-reprove-main, acceptance-reprove-once, acceptance-built-needs-paths; removed none; criterion text changed none; 58 kept unchanged; check passed
commit: ok 6426e46678bf spec status: proven-built accepted at 5e211638, 7 new criteria planned (committed, check-owner-field passed; the only commit after the accepted one besides merges of main, docs/specs/issue-lifecycle.status.json, docs/specs/quality.status.json alone)
push: dry run, stopped before the push; the PR body:
Spec acceptance: owner "Accept spec" on the review page (2026-11-24T23:42:05.343Z), id spec:proven-built:octo-feather::docs/specs/issue-lifecycle.spec.html, commit 5e2116385f4bdcbfce1b27b9e9a28d1da416efec.
Spec acceptance: owner "Accept spec" on the review page (2026-11-24T22:51:57.696Z), id spec:proven-built:octo-feather::docs/specs/quality.spec.html, commit 5e2116385f4bdcbfce1b27b9e9a28d1da416efec.
Criteria: issue-lifecycle: 1 new, all planned (acceptance-status-record); 98 existing rows kept as they were (49 built); criterion text changed: acceptance-built-in-merge, acceptance-merge-ask-no-criterion; removed: none.
Criteria: quality: 6 new, all planned (acceptance-reprove-stale, acceptance-reprove-row, acceptance-reprove-missing, acceptance-reprove-main, acceptance-reprove-once, acceptance-built-needs-paths); 58 existing rows kept as they were (48 built); criterion text changed: none; removed: none.
Main f91867d7237984581d38deb58ae3acc0be1b6bf1 merged in by git, no conflict; each spec file identical to the accepted commit.
Open PRs on the same specs: #1367 (gh1229) clean; #1380 (gh275) clean.

Carries docs/adr/0034 and a GLOSSARY edit. One commit on main e3f772dc. No code. Build notes that are not spec text (the shaper's lists: /home/exedev/scratch/change2/w2/REPORT.md): the lane that builds the status check flips the 93 record-less built rows to planned in the same change; qc.toml covers for 23 built rows; 8 built rows name test files gone from main.
exit 0
```

- main replayed: f91867d72379 (the first parent of merge a386a1fc, as the ticket names it; main 3 minutes after the publication.)
- status docs/specs/issue-lifecycle.status.json: differs (PR 03c12dd6 vs replay 6426e466)
- status docs/specs/quality.status.json: byte for byte equal (PR 03c12dd6 vs replay 6426e466)
- status commit subject: original 'spec status: built means proven accepted at 5e211638, seven new criteria planned'; replay 'spec status: proven-built accepted at 5e211638, 7 new criteria planned' (prose, not compared)
- notes verbatim: yes
- match: issue-lifecycle.reworded vs the git diff: git diff ["acceptance-built-in-merge", "acceptance-merge-ask-no-criterion"]; replay "acceptance-built-in-merge, acceptance-merge-ask-no-criterion"
- match: quality.reworded vs the git diff: git diff []; replay "none"
- match: issue-lifecycle.ids: original ["acceptance-status-record"]; replay ["acceptance-status-record"]
- match: issue-lifecycle.new: original 1; replay 1
- match: quality.ids: original ["acceptance-reprove-stale", "acceptance-reprove-row", "acceptance-reprove-missing", "acceptance-reprove-main", "acceptance-reprove-once", "acceptance-built-needs-paths"]; replay ["acceptance-reprove-stale", "acceptance-reprove-row", "acceptance-reprove-missing", "acceptance-reprove-main", "acceptance-reprove-once", "acceptance-built-needs-paths"]
- match: quality.new: original 6; replay 6

- difference: status docs/specs/issue-lifecycle.status.json acceptance-archive-tears-down: original PR head; replay replay; cause: changed context: #1265 (in main f91867d7) re-proved this built row (pr 1153 -> 1265, new record and commit); the replay merged main and keeps main's row, so its file equals what merged on main (a386a1fc's), byte for byte; the PR head predates #1265
- difference: status docs/specs/issue-lifecycle.status.json acceptance-merge-starts-routine: original PR head; replay replay; cause: changed context: #1265 (in main f91867d7) re-proved this built row (pr 1153 -> 1265, new record and commit); the replay merged main and keeps main's row, so its file equals what merged on main (a386a1fc's), byte for byte; the PR head predates #1265
- difference: at: original ["2026-11-24T22:51:57Z", "2026-11-24T23:42:05Z"]; replay ["2026-11-24T23:42:05.343Z", "2026-11-24T22:51:57.696Z"]; cause: hand error in the original (merging and rounding): one line naming both specs' Accept times to the second; the command gives one line per distinct acceptance (the two rows' ids differ), createdAt whole
- difference: commit: original ["5e2116385f4bdcbfce1b27b9e9a28d1da416efec"]; replay ["5e2116385f4bdcbfce1b27b9e9a28d1da416efec", "5e2116385f4bdcbfce1b27b9e9a28d1da416efec"]; cause: same commit on both acceptance lines (one line per row id)
- difference: id: original ["spec:proven-built:octo-feather"]; replay ["spec:proven-built:octo-feather::docs/specs/issue-lifecycle.spec.html", "spec:proven-built:octo-feather::docs/specs/quality.spec.html"]; cause: hand error in the original (merging): the two rows' ids written as one (spec:proven-built:octo-feather (quality and issue-lifecycle)); the command names each row's id
- difference: issue-lifecycle.built: original "(not stated)"; replay 49; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: issue-lifecycle.kept: original "(not stated)"; replay 98; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: issue-lifecycle.removed: original "(not stated)"; replay []; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: issue-lifecycle.reworded: original "(not stated)"; replay "acceptance-built-in-merge, acceptance-merge-ask-no-criterion"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (each run checks that list against REWORDED, read from the git diff)
- difference: main: original []; replay ["f91867d7237984581d38deb58ae3acc0be1b6bf1"]; cause: changed context: main f91867d7 (#1265) landed 3 min after the status commit; replayed against it the command merges it (the original did not: GitHub merged it at a386a1fc)
- difference: overlap: original "(not stated)"; replay "#1367 (gh1229) clean; #1380 (gh275) clean."; cause: changed context: the overlap step reads today's open PRs (gh pr list), not 24 Nov's; the original body has no overlap line (the step did not exist)
- difference: quality.built: original "(not stated)"; replay 48; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: quality.kept: original "(not stated)"; replay 58; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed
- difference: quality.removed: original "(not stated)"; replay []; cause: hand error in the original (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed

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
status: ok docs/specs/skills.status.json: added none; removed none; criterion text changed acceptance-repo-skill-roles; 13 kept unchanged; check passed
commit: ok cfd71918bc32 spec status: retire-fallback accepted at d08cd606, no criterion added or removed (committed, check-owner-field passed; the only commit after the accepted one besides merges of main, docs/specs/issue-lifecycle.status.json, docs/specs/quality.status.json, docs/specs/roles.status.json, docs/specs/skills.status.json alone)
push: dry run, stopped before the push; the PR body:
Spec acceptance: owner "Accept spec" on the review page (2026-11-25T01:35:50.647Z), id spec:retire-fallback:octo-feather::docs/specs/issue-lifecycle.spec.html, commit d08cd606cc897be8a132accd612449f2f92047b0.
Spec acceptance: owner "Accept spec" on the review page (2026-11-25T01:33:51.440Z), id spec:retire-fallback:octo-feather::docs/specs/quality.spec.html, commit d08cd606cc897be8a132accd612449f2f92047b0.
Spec acceptance: owner "Accept spec" on the review page (2026-11-25T01:35:03.494Z), id spec:retire-fallback:octo-feather::docs/specs/roles.spec.html, commit d08cd606cc897be8a132accd612449f2f92047b0.
Spec acceptance: owner "Accept spec" on the review page (2026-11-25T01:38:05.278Z), id spec:retire-fallback:octo-feather::docs/specs/skills.spec.html, commit d08cd606cc897be8a132accd612449f2f92047b0.
Criteria: issue-lifecycle: no new criterion; 99 existing rows kept as they were (49 built); criterion text changed: none; removed: none.
Criteria: quality: no new criterion; 64 existing rows kept as they were (48 built); criterion text changed: acceptance-qc-fallback, acceptance-qc-sandbox-maintained; removed: none.
Criteria: roles: no new criterion; 32 existing rows kept as they were (20 built); criterion text changed: acceptance-codemode-every-role, acceptance-web-roles; removed: none.
Criteria: skills: no new criterion; 13 existing rows kept as they were (11 built); criterion text changed: acceptance-repo-skill-roles; removed: none.
Main a386a1fc3239645ae15aa2c9abe27844e1d978da merged in by git, no conflict; each spec file identical to the accepted commit.
Open PRs on the same specs: #1367 (gh1229) clean; #1380 (gh275) clean.

Carries docs/adr/0035, a superseded line on ADR 0022 and a GLOSSARY edit. Stacked on PR #1270 (on main at a386a1fc); main merged in by git, no conflict; each spec file identical to the accepted commit. No code. Build notes that are not spec text: remove agents/qc-judge.md, the fallback path in octo-feather-qc, its tests and the qc.toml and verify-skill mentions; return the five fallback-built rows to planned (comms#acceptance-autonomous-local, comms#acceptance-no-routine-traffic, roles#acceptance-delegated-pr, roles#acceptance-supervisor-delegates-execution, roles#acceptance-web-roles).
exit 0
```

- main replayed: a386a1fc3239 (first parent of merge 32130e87; the main the director merged in (ad24f87c).)
- status docs/specs/issue-lifecycle.status.json: byte for byte equal (PR 5e3ecc2a vs replay cfd71918)
- status docs/specs/quality.status.json: byte for byte equal (PR 5e3ecc2a vs replay cfd71918)
- status docs/specs/roles.status.json: byte for byte equal (PR 5e3ecc2a vs replay cfd71918)
- status docs/specs/skills.status.json: byte for byte equal (PR 5e3ecc2a vs replay cfd71918)
- status commit subject: original 'spec status: retiring the fallback judge accepted at d08cd606, no criterion added or removed'; replay 'spec status: retire-fallback accepted at d08cd606, no criterion added or removed' (prose, not compared)
- notes verbatim: yes
- match: issue-lifecycle.reworded vs the git diff: git diff []; replay "none"
- match: quality.reworded vs the git diff: git diff ["acceptance-qc-fallback", "acceptance-qc-sandbox-maintained"]; replay "acceptance-qc-fallback, acceptance-qc-sandbox-maintained"
- match: roles.reworded vs the git diff: git diff ["acceptance-codemode-every-role", "acceptance-web-roles"]; replay "acceptance-codemode-every-role, acceptance-web-roles"
- match: skills.reworded vs the git diff: git diff ["acceptance-repo-skill-roles"]; replay "acceptance-repo-skill-roles"
- match: issue-lifecycle.new: original 0; replay 0
- match: issue-lifecycle.removed: original []; replay []
- match: quality.new: original 0; replay 0
- match: quality.removed: original []; replay []
- match: roles.new: original 0; replay 0
- match: roles.removed: original []; replay []
- match: skills.new: original 0; replay 0
- match: skills.removed: original []; replay []

- difference: at: original ["2026-11-25"]; replay ["2026-11-25T01:35:50.647Z", "2026-11-25T01:33:51.440Z", "2026-11-25T01:35:03.494Z", "2026-11-25T01:38:05.278Z"]; cause: hand error in the original (omission): the Accept date only (2026-11-25); the command gives each row's createdAt
- difference: commit: original ["d08cd606cc897be8a132accd612449f2f92047b0"]; replay ["d08cd606cc897be8a132accd612449f2f92047b0", "d08cd606cc897be8a132accd612449f2f92047b0", "d08cd606cc897be8a132accd612449f2f92047b0", "d08cd606cc897be8a132accd612449f2f92047b0"]; cause: same commit on each of the four acceptance lines (one line per row id)
- difference: id: original []; replay ["spec:retire-fallback:octo-feather::docs/specs/issue-lifecycle.spec.html", "spec:retire-fallback:octo-feather::docs/specs/quality.spec.html", "spec:retire-fallback:octo-feather::docs/specs/roles.spec.html", "spec:retire-fallback:octo-feather::docs/specs/skills.spec.html"]; cause: hand error in the original (omission): names the review row (retire-fallback), not the ids; the command gives the four row ids
- difference: issue-lifecycle.built: original "(not stated)"; replay 49; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: issue-lifecycle.kept: original "(not stated)"; replay 99; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: main: original ["(no commit named)"]; replay ["a386a1fc3239645ae15aa2c9abe27844e1d978da"]; cause: hand error in the original (omission): 'main merged in by git' names no commit; the command names a386a1fc
- difference: overlap: original "(not stated)"; replay "#1367 (gh1229) clean; #1380 (gh275) clean."; cause: changed context: the overlap step reads today's open PRs (gh pr list), not 24 Nov's; the original body has no overlap line (the step did not exist)
- difference: quality.built: original "(not stated)"; replay 48; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: quality.kept: original "(not stated)"; replay 64; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: quality.reworded: original "(not stated)"; replay "acceptance-qc-fallback, acceptance-qc-sandbox-maintained"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (each run checks that list against REWORDED, read from the git diff)
- difference: roles.built: original "(not stated)"; replay 20; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: roles.kept: original "(not stated)"; replay 32; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: roles.reworded: original "(not stated)"; replay "acceptance-codemode-every-role, acceptance-web-roles"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (each run checks that list against REWORDED, read from the git diff)
- difference: skills.built: original "(not stated)"; replay 11; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: skills.kept: original "(not stated)"; replay 13; cause: hand error in the original (omission): 'every row kept as it was', no counts; the command counts kept and built rows
- difference: skills.reworded: original "(not stated)"; replay "acceptance-repo-skill-roles"; cause: hand error in the original (omission): the body names no criterion whose text changed; the command names them (each run checks that list against REWORDED, read from the git diff)

| run | PR | command (exit) | status files | body facts matched | body facts differing | differences explained / unexplained |
| --- | --- | --- | --- | --- | --- | --- |
| 1248 | #1248 | 0 | 1/1 byte equal | 6 | 7 | 7 / 0 |
| 1264 | #1264 | 0 | 1/1 byte equal | 8 | 3 | 3 / 0 |
| 1270 | #1270 | 0 | 2/2 byte equal | 7 | 11 | 11 / 0 |
| 1270-f91867d7 | #1270 | 0 | 1/2 byte equal | 6 | 12 | 14 / 0 |
| 1282 | #1282 | 0 | 4/4 byte equal | 12 | 16 | 16 / 0 |

replay: 0 unexplained, 0 stale explanations
