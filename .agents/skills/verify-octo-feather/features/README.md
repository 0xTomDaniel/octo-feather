# octo-feather kit verification map

This directory is the maintained source for verifying the kit's own user-facing commands, as an owner or agent runs them. Read the index before driving the kit, then use the matching feature file as the recipe.

## Baseline preconditions

- `bash`, `python3` 3.11+, `git` and `just` on PATH; `verify-octo-feather launch` has run and printed `ready`.
- `verify-octo-feather doctor` exits 0 for this checkout; read its WARN lines before driving the feature they name.
- Each case runs in its own empty working directory under `$VERIFY_OCTO_FEATHER_RUN_DIR/scratch/cwd`.
- Never drive a kit command other than this checkout's, as the contract's entry puts it on PATH (doctor checks each resolves here).

## Driving conventions

- Drive through the helper: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive <feature>`.
- Scratch only, as [SKILL.md](../SKILL.md) states it.
- Treat every command as literal; keep paths and flags unchanged.

## Proof and skip reporting

- Proof per case: the command as typed, stdout, stderr, exit code, the files it left in its cwd (none expected), the kit's git status change (none expected), and the observed facts (`<case>.obs.<key>`), under `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/<feature>/`.
- Report an unreachable case with the attempted command and the unmet precondition.
- Do not report a skipped entry point as verified through a different path.

## Acceptance criteria

The kit's specs are in `docs/specs/`. Each feature file links its criteria by anchor (`docs/specs/<name>.spec.html#<anchor>`) and never restates them.

## Feature entry contract

Each feature file has an H1 title, its criteria links, then exactly four H2s in order: `Sub-features`, `How to get to it (user POV)`, `Driving it with verify-octo-feather`, `Gotchas`. Criteria are linked by anchor, never restated. One line, ``Drive criterion: `<spec>#<anchor>` ``, after the criteria links names the criterion the feature's drive serves, its evidence record's criterion id; a drive serving several has one line each, and one record per line.

## Features

- [new-repo](./new-repo.md) covers creating a target repo from a template (`just new-repo`) and its refusals.
- [install-check](./install-check.md) covers the box's install check (`just install-check`).
- [contract](./contract.md) covers the app-driver contract validator (`octo-feather-contract`).
- [evidence](./evidence.md) covers the evidence store command (`octo-feather-evidence append`, `read`).
- [lane-archive](./lane-archive.md) covers closing a lane (`octo-feather-lane archive`) and the lane reflection it runs first (`octo-feather-lane reflect`).
- [director-reflection](./director-reflection.md) covers the director reflection (`octo-feather-lane reflect --director`), which archive and start run.
- [correction-lane](./correction-lane.md) covers the correction lane issues the reflection files at archive.
- [correction-intake](./correction-intake.md) covers which findings make a correction lane due, the tracker each files in (comms spec `#reflection-correction`), and the read-only intake report of the open ones (`octo-feather-lane intake`).
- [factory-report](./factory-report.md) covers the factory report (`octo-feather-lane report`): its director reflection line, its owner-caught headline, a repository's full gate time against its gate-time budget and the box's memory admission state.
- [role-launch](./role-launch.md) covers each role's launch as Pi gets it (`pi-role --json`): tools, MCP and the web list.
- [role-overlay](./role-overlay.md) covers a box's role overlay through `pi-role`: a launch merging it and saying its file, `pi-role --show` printing the merged role file, that print launched as a role file (criterion: roles#acceptance-overlay-show).
- [skill-loading](./skill-loading.md) covers which skills Pi loads for a role: a launch refused naming each skill Pi did not load, the listed skills offered exactly, and the gate's `check-skills` (criteria: skills#acceptance-launch-refuses-unloaded, skills#acceptance-only-listed, skills#acceptance-skill-frontmatter).
- [shape](./shape.md) covers the owner starting the shaper with `just shape` in a target with Spec Chat linked (`just spec-chat`): Pi offered exactly the role file's skills, Spec Chat's from the target, none from home (criterion: roles#acceptance-shaper-launch).
- [qc-capture](./qc-capture.md) covers `just qc` capturing each declared demo into the evidence store and deciding from its checks.
- [qc-insufficient](./qc-insufficient.md) covers `just qc` giving insufficient evidence when a declared demo cannot run to its end, and `octo-feather-lane merge-ask` failing naming it.
- [qc-eval-verdict](./qc-eval-verdict.md) covers `just qc` judging an eval-backed criterion's declared demo, `octo-feather-qa --verdict`, from pinned stored runs: the same pass at two heads, insufficient evidence naming a changed role file.
- [qc-browser](./qc-browser.md) covers `just qc` running a declared browser demo in the qc sandbox and storing its screenshots in the record.
- [qc-sandbox](./qc-sandbox.md) covers the qc sandbox run by hand (`scripts/octo-feather-qc-sandbox -- CMD`) on srt: its proof and its refused escapes.
- [qc-sandbox-cost](./qc-sandbox-cost.md) covers the qc sandbox's CPU per run around a judge that does nothing, run after run.
- [qc-advisory](./qc-advisory.md) covers `just qc` showing the judgment model's advisory answer beside each recorded result, the result unchanged by it.
- [qc-fallback](./qc-fallback.md) covers `just qc` giving a criterion with neither a tagged test nor a declared demo insufficient evidence naming that it has neither, no judge, sandbox or model started.
- [qc-stale](./qc-stale.md) covers `just qc` linking each built criterion to its evidence record, capture commit and tests, and `octo-feather-spec-status show` naming a built criterion current or stale.
- [spec-revision-init](./spec-revision-init.md) covers `octo-feather-spec-status init` on an owner-accepted spec revision over its existing status file, and `check` after it (what init does then: issue-lifecycle spec `#spec-status-file`).
- [status-merge](./status-merge.md) covers the status-file merge driver: `octo-feather-spec-status merge` on files, and a `git merge main` with a role launch's env settling status rows by the row rule or stopping conflicted.
- [starter-acceptance](./starter-acceptance.md) covers a template-born repo's starter criterion judged by `just qc` from the record its tagged acceptance test left in the claims gate, with no demo.
- [template-edge](./template-edge.md) covers a template-born repo's starter command validating its JSON request at the edge: a request holding an unknown field refused naming it, the same request without it greeted.
- [gate-tiers](./gate-tiers.md) covers the gate's two tiers: `octo-feather-integrate` running the full gate at a checkpoint (pilot, listed path) and the fast tier otherwise, `just fast` selecting tests from recorded coverage, `just fast-list` its dry run, and a map written past a red item.
- [kit-hook](./kit-hook.md) covers the kit's `just setup` installing its git hook for a maintainer and refusing an agent or a clone with worktrees, a commit refused by the hook's `just fast` on a red static check, then let through once fixed, and a machine commit the hook skips.
- [template-tiers](./template-tiers.md) covers a template-born repo's two tiers: `just check` showing each test kind and the shared fixture prepared once, `just fast` picking tests with the stack's own tool, the git hook on `just fast`, each run's trend line and the factory report's gate budget block from it.
- [merge-ask-proof](./merge-ask-proof.md) covers `octo-feather-lane merge-ask` refusing a lane head with no current recorded full gate pass, and `octo-feather-integrate` running a brownfield target's own gate in full at every integration with no recipe added, the merge ask's gate time against the target's gate-time budget, shown, never decided on, and its refusal naming a built criterion the lane's commits made stale with no qc result at the judged head, then its `Proved again` list once qc passed it.
- [merge-tiers](./merge-tiers.md) covers merge tiers and the merge guard as a supervisor and the director use them: `octo-feather-lane merge-ask`'s tier block (each reason kind, Waits for, the incomplete block), `relay` (the director's pane only; its carry across a clean merge of main and qc's status-only commits), `merge` refusing or merging by tier and relay and recording the ask it merged on, and `digest` printing a UTC day's merges, on the realcase's recorded runs; it links the relay's carry across a resolved main merge, an eval repin and the lane's own merges, and the director's `ruling`, proved by their tagged tests.
- [pilot-pr](./pilot-pr.md) covers a lane's pilot recorded on its draft PR: `octo-feather-integrate`, `gh pr create --draft`, `just qc` on the pilot's criteria and `octo-feather-lane verdict`, the PR showing qc's status-only commit and the verdict naming the head it follows.
- [one-execution](./one-execution.md) covers a target's final full gate, given the lane's claims, running a tagged acceptance test once in the qc sandbox into one evidence record, and one `just qc` naming every spec's status file judging each criterion from its record without rerunning it, in one status-only commit.
- [capture-any-runner](./capture-any-runner.md) covers the qc capture through a runner the kit ships no plugin for (the plain-sh fixture): `octo-feather-contract` refusing `tags` without `[capture]`, `octo-feather-integrate --full` recording the tagged case and `just qc` judging from that record, an unreadable results line red, a leftover process insufficient, a browser case reaching the contract's pinned headless shell, `octo-feather-slot status` naming the holder of a whole full gate, and `octo-feather-lane report`'s gate time line.
- [one-execution-incomplete](./one-execution-incomplete.md) covers `just qc` giving insufficient evidence for a claimed criterion whose tagged test the gate skipped.
- [qc-reprove](./qc-reprove.md) covers `just qc` on a lane's head finding by itself each built criterion the lane's own commits make stale, judging it again and marking it in the report with the changed path, its passed row keeping the PR that built it with the new record and head, and marking none for a covered path changed only by a merge of main, and judging two criteria of one demo command from one run of it.
- [qa-runs](./qa-runs.md) covers the factory evals running each case several times (`octo-feather-qa --runs N`; criterion: quality#acceptance-qa-repeats).
- [qa-baseline](./qa-baseline.md) covers a case's time and tokens over several runs and a baseline kit compared beside the current one (`octo-feather-qa --runs N --baseline COMMIT`; criteria: quality#acceptance-qa-cost, quality#acceptance-qa-baseline).
- [qa-analyst](./qa-analyst.md) covers the deterministic analysis of a baseline comparison and its rerun on a stored run (`octo-feather-qa --analyze`; criterion: quality#acceptance-qa-analyst).
- [qa-evidence](./qa-evidence.md) covers a stored run's evidence block (`octo-feather-qa --analyze --evidence`): its content, the same bytes twice, and its pin read by `--verdict`.
- [qa-review](./qa-review.md) covers an eval case a maintainer reviews: its kept output, a recorded verdict and note, and the next run showing them (`octo-feather-qa --review`; criterion: quality#acceptance-qa-review).
- [qa-history](./qa-history.md) covers a regression case whose fixture is a real repository at a commit (the repository forms: `.agents/skills/eval-cases/references/schema.md`, Case; criterion: quality#acceptance-qa-history).
- [run-slots](./run-slots.md) covers the box's heavy-run slot: a lane's `just test` over more than heavy_items items without its grant asking the slot for its own lane (`octo-feather-slot --help`, hold), the director's grant (`octo-feather-slot grant`), `octo-feather-slot status`, and the granted run holding the slot.
- [queued-completion](./queued-completion.md) covers a worker's `herdr-say --parent` while its supervisor compacts: the completion queued, never resent, delivered once after compaction (criterion: comms#acceptance-queued-completion).
- [parent-resumed](./parent-resumed.md) covers a worker's `herdr-say --parent` after its supervisor resumed on a new pane without a park: the new pane gets the notice naming the result file, the director nothing (criterion: comms#acceptance-parent-resumed).
- [result-file](./result-file.md) covers a worker's report kept in its result file while its supervisor compacts, one send, then read by the supervisor through `octo-feather-handoff results` (criterion: comms#acceptance-result-file).
- [result-missing](./result-missing.md) covers `octo-feather-handoff results` showing a worker that exited without reporting as `ended, no result file` (criterion: comms#acceptance-result-missing).
- [inbox-question](./inbox-question.md) covers the owner's inbox in the terminal (`octo-feather-inbox`): the director's question raised in a lane supervisor's name, listed, shown, answered in words with the issue comment, the supervisor woken and the director told, an agent's answer refused, and the empty list (criteria: inbox#acceptance-inbox-empty, #acceptance-director-question, #acceptance-question-answered, #acceptance-agent-refused).
- [inbox-merge-ask](./inbox-merge-ask.md) covers a tier 3 merge ask in the owner's inbox: raised by `octo-feather-lane merge-ask`, which says so and that it waits for the owner with its reasons, listed, shown, answered merge with the issue comment, the supervisor woken and the director told, and a second answer refused (criteria: issue-lifecycle#acceptance-tier-three-waits, inbox#acceptance-inbox-lists, #acceptance-ask-shown, #acceptance-answer-choice, #acceptance-answer-comment, #acceptance-answer-unreached, #acceptance-answer-twice, #acceptance-director-told).
- [inbox-review](./inbox-review.md) covers a review link a lane sends up as an ask in the owner's inbox (`octo-feather-inbox raise review`): raised by the lane's supervisor, refused from another pane, listed, and opened showing the link as the place to answer with more info and no Accept (criterion: inbox#acceptance-review-link).
- [inbox-notice](./inbox-notice.md) covers spec call notices in the owner's inbox: a weakens call logged with `octo-feather-spec-status call` raises a notice, listed and shown with nothing to answer, and the owner's `octo-feather-inbox dismiss` takes it out of the list (criteria: inbox#acceptance-notice-listed, #acceptance-notice-dismissed).
- [inbox-words](./inbox-words.md) covers more info and the owner's words on a tier 3 merge ask: the owner's more info, explained by the lane's supervisor (`octo-feather-inbox explain`); the owner's words replied to as a question (`reply`) and read as merge (`read`), with its notice (criteria: inbox#acceptance-more-info, #acceptance-more-info-explained, #acceptance-words-read, #acceptance-words-question).
- [inbox-stale](./inbox-stale.md) covers stale and replaced merge asks in the owner's inbox: a merge ask whose PR head moved left out of `octo-feather-inbox list` and its answer refused, withdrawn, and a merge ask at a later head replacing the earlier (criteria: inbox#acceptance-answer-stale, #acceptance-stale-not-listed, #acceptance-ask-replaced).
- [inbox-ruling](./inbox-ruling.md) covers the director's `octo-feather-lane ruling` answering the lane's open tier 3 merge ask: the owner's words posted, the ask answered as read by the director as merge, the supervisor woken, and the notice of the reading listed (criterion: inbox#acceptance-words-chat).
- [lane-start](./lane-start.md) covers the director's lane start (`octo-feather-lane start`): the lane workspace with its supervisor, the worktree and branch from origin's main, the lane record, the goal then the brief, the director log line and the printed key, pane and issue; filing a top-level parent with --new and refusing a sub-issue ticket; its refusal of an existing lane and the rerun that finishes a stopped start (criteria: issue-lifecycle#acceptance-lane-start, #acceptance-lane-start-files, #acceptance-lane-start-sub-issue, #acceptance-lane-start-exists, #acceptance-lane-start-rerun).
- [director-relaunch](./director-relaunch.md) covers `octo-feather-start --director --relaunch` in a real scratch Herdr session: its refusals (busy, own scope, own pane, same session, bare start, park refused), each leaving the director as it was, then the relaunch to a new pane (criteria: comms#acceptance-director-relaunch-busy, -own-scope, -same-session).
- [spec-pr](./spec-pr.md) covers the director's spec PR (`octo-feather-spec-pr`) on a shaping branch `spec/<slug>`: its branch and main-conflict refusals, a new spec whose main moved and a revision whose status is on main replayed from the realcase, and the rerun that changes nothing (criterion: issue-lifecycle#acceptance-spec-pr).
- [lane-promote](./lane-promote.md) covers promoting an accepted evolutionary prototype as a lane branch's first commit (`octo-feather-lane promote`).
- [prototype-restart](./prototype-restart.md) covers `octo-feather-prototype restart` in a scratch fixture target with the pinned Spec Chat: a value the owner saved gone after the restart, the screen showing the fixture's value again, then stop (criterion: prototyping#acceptance-fixture-write).
- [prototype-freeze](./prototype-freeze.md) covers the shaper's `octo-feather-prototype start` and `freeze` in the fixture target with the pinned Spec Chat: freeze refused naming an unsettled note, then the candidate served and named by the screen's page (criteria: prototyping#acceptance-freeze, #acceptance-freeze-open-note).
- [prototype-state](./prototype-state.md) covers `octo-feather-prototype state`: frozen naming the candidate, then live with it withdrawn once the owner sends a note on its screen (criterion: prototyping#acceptance-unfreeze).
- [prototype-compare](./prototype-compare.md) covers `just qc` comparing a lane's built screen with its accepted evolutionary prototype by picture, step by step at 1440 and 390: a step over tolerance failing its criterion with the pictures in the record, every step within leaving it its own proof's.
- [prototype-call](./prototype-call.md) covers the supervisor's `octo-feather-prototype call` on a walkthrough step of an accepted prototype's screen and `octo-feather-spec-status calls` listing it with its page link, the page served by the pinned Spec Chat showing the screen before and after (criterion: prototyping#acceptance-interface-call).
- [prototype-spike](./prototype-spike.md) covers a spike's or a throwaway prototype's session (`octo-feather-prototype start spike|throwaway`, `end`): its checkout outside every worktree of the target, freeze refused, and after end the target's branches and worktrees holding none of its code (criterion: prototyping#acceptance-disposable-outside).
- [scratch-roots](./scratch-roots.md) covers the factory's scratch roots (`octo-feather-scratch`): a SIGKILLed run's root listed stale beside a live one's, an unmarked dir never listed, and `sweep` removing only the stale root, naming it with its size, and `need gate` following a run's recorded peak and refusing (75) with the df line and the holders below it, and an agent's root (its TMPDIR) listed with its pane and removed by `herdr-close` (the rule: owner ruling 2026-12-06 #694).
