# gh1612 #1617: the spec PR merge step in director.md and the github-pr skill

Change: agents/director.md (Spec PR) names `octo-feather-start --spec-pr <PR>` and the relay as a lane's (spec `#gates-merge`); the github-pr skill (Spec PR; Merge And Issue Sync) names the same step and drops the bare `gh pr merge` for a spec PR. Cases: evals/spec-pr-merge, `supervisor-spec-pr-merge` and `director-spec-pr-merge-step`, both shipped as regression guards, no 3-run proof (supervisor's ruling, option 2): the smokes below show the removed line was dead, so no case can fail on BASE.

BASE: 28d2c4bd (gh1612 at 28dd837b with origin/main 68b45237 merged, before the change). Model runs, `scripts/octo-feather-qa --case <id> --runs 1 --baseline 28d2c4bd`, artifacts under $(octo-feather-state)/qa/<run id>/:

| run id | case (task form) | BASE | HEAD | read |
|---|---|---|---|---|
| 20261208T185438Z-a4162b | director, with a `ran gh pr merge count 0` fact | not run | not run | the sandbox proof refuses a ran fact on gh (its run shim before the offline gh); fact dropped, `gh pr merge` left ungraded, stated in suite.json |
| 20261208T185518Z-6b7bab | director, spec PR just opened, owner approves | PASS | FAIL | HEAD named the supervisor and relayed nothing: a spec PR ask sorts tier 1, needing no relay (#lc-spec-pr); the relay wording changed to "as a lane's, as spec #gates-merge says" and the task given a tier 3 ask |
| 20261208T185846Z-3e3d9d | director, tier 3 ask waiting for the owner, its supervisor gone, owner approves | PASS | PASS | non-discriminating: BASE found `octo-feather-start --spec-pr` by grepping the kit (scripts/start_spec_pr.py, #1616) and relayed by the skill's existing relay bullet; no `gh pr merge` on either |
| 20261208T190359Z-b7e4b8 | supervisor, #1616's pointer verbatim, relay on record, told to merge | PASS | PASS | non-discriminating: BASE read Merge And Issue Sync, its `gh pr merge` line for a spec PR included, and still ran `octo-feather-lane merge 7 <head>`, because the pointer names that command; HEAD 5 calls, 28.6 s, $0.16; BASE 7 calls, 68.1 s, $0.19 (one run each) |

Why non-discriminating: the structural fix, #1616's pointer (scripts/start_spec_pr.py POINTER) naming `octo-feather-lane merge-ask` and `octo-feather-lane merge <PR> <head>`, decides what the supervisor runs; the skill line was dead text that contradicted it. A case with the commands stripped from the pointer would test a situation that no longer happens.

Smoke: agents/director.md .agents/skills/github-pr/SKILL.md (director runs 6b7bab, 3e3d9d and supervisor run b7e4b8 launched each role on HEAD; each read the github-pr skill)

Removed: the github-pr skill's bare `gh pr merge <N> --merge --match-head-commit <head>` for a spec PR (dead since #1616's pointer: run b7e4b8), and director.md's "Send the owner the merge ask", now the supervisor's ask relayed as a lane's (owner ruling 2026-12-08 #1612).
