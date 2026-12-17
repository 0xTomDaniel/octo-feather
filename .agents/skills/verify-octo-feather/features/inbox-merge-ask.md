# inbox-merge-ask

Criteria:

- [issue-lifecycle#acceptance-tier-three-waits](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-tier-three-waits)
- [inbox#acceptance-inbox-lists](../../../../docs/specs/inbox.spec.html#acceptance-inbox-lists)
- [inbox#acceptance-ask-shown](../../../../docs/specs/inbox.spec.html#acceptance-ask-shown)
- [inbox#acceptance-answer-choice](../../../../docs/specs/inbox.spec.html#acceptance-answer-choice)
- [inbox#acceptance-answer-comment](../../../../docs/specs/inbox.spec.html#acceptance-answer-comment)
- [inbox#acceptance-answer-unreached](../../../../docs/specs/inbox.spec.html#acceptance-answer-unreached) (its tagged test only: the drive wakes a live pane)
- [inbox#acceptance-answer-twice](../../../../docs/specs/inbox.spec.html#acceptance-answer-twice)
- [inbox#acceptance-director-told](../../../../docs/specs/inbox.spec.html#acceptance-director-told)
- [comms#acceptance-report-owner-queue](../../../../docs/specs/comms.spec.html#acceptance-report-owner-queue) (the factory report's owner queue over this ask)

Drive criterion: `issue-lifecycle#acceptance-tier-three-waits`
Drive criterion: `inbox#acceptance-inbox-lists`
Drive criterion: `inbox#acceptance-ask-shown`
Drive criterion: `inbox#acceptance-answer-choice`
Drive criterion: `inbox#acceptance-answer-comment`
Drive criterion: `inbox#acceptance-answer-twice`
Drive criterion: `inbox#acceptance-director-told`
Drive criterion: `comms#acceptance-report-owner-queue`

## Sub-features

- `octo-feather-lane merge-ask PR` passing at tier 3 raises the ask in the owner's inbox: one stderr line naming the ask id and who waits, the tier block on stdout naming its reasons and `Waits for: the owner` (`octo-feather-lane --help`, merge-ask).
- `octo-feather-inbox list` lists it, a merge ask checked against its PR's head (the marks: scripts/inbox.py, its docstring and head_moved).
- `octo-feather-inbox show ID` its fields, the PR and head it was asked about, the answers it offers.
- `octo-feather-inbox answer ID CHOICE` the owner's pick: its checks and effects are scripts/inbox.py's (answer_choice).
- `octo-feather-lane report` the factory report: its owner queue (`octo-feather-lane --help`, report).

## How to get to it (user POV)

- The supervisor, in the lane's checkout: `octo-feather-lane merge-ask PR --status FILE`; the lane record must name the PR (`pr = N`).
- The owner, in any terminal on the factory's box: `octo-feather-inbox list`, `show ID`, `answer ID merge` (`octo-feather-inbox --help`).
- The director: `octo-feather-lane report`.
- The record: scripts/inbox.py, its docstring.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive inbox-merge-ask`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/inbox-merge-ask/`.

The world, under `scratch/inbox-merge-ask/`: a clone of `tests/gate/kit/testkit/recordings/realcase-tiers.bundle` on `gh1255-1257-tier` (realcase PR #1, `Failed:` listing a criterion: tier 3), a full gate pass recorded at its judged head; a scratch state whose lane gh98 names `pr = 1`, supervisor `zs1:p1`, issue `gh98` and the realcase, and whose lane gh99 (no PR) holds one hand-written gate line, `spec-review` asked at `2026-12-10T22:15:52Z`, the director at `zd1:p1`; both panes in the testkit's Herdr (`prompts` the lines delivered); the testkit's gh answering only real gh's recordings (`merge-tier-1257.json` tier_failed, then `inbox-merge-ask-98.json` listed and answered); the testkit's clock at that recording's time.

- **Merge ask** (`merge-ask`). In the supervisor's pane: exit 0, the tier block on stdout (`Tier: 3`, `- failed criterion demo#acceptance-c: repair ticket #99`, `Waits for: the owner`), stderr `inbox: merge ask gh98-1 (PR #1 at e8bfbde9214f) is in the owner's inbox; who waits: lane gh98's supervisor (zs1:p1)`.
- **List** (`list`). One line: `gh98-1  approval  <realcase>  waits: lane gh98's supervisor  blocks: gh98  <1m  merge PR #1: the realcase tier lane  answers: merge, send back, more info`, no head mark.
- **Show** (`show`). Title, the tier reason as why, the PR link first in evidence, `asked about: PR #1 at head <full sha>`, `answers: merge, send back, more info`.
- **Report** (`report`). `octo-feather-lane report`: exit 0, its owner queue `owner queue:`, `  lane gh99 gate spec-review asked 2026-12-10T22:15:52Z (4h0m ago)`, then `  lane gh98 gate merge asked <gh98-1's raise> (0m ago)`, oldest first.
- **Answer** (`answer`). As the owner: exit 0, `recorded: merge`, the comment's link, `lane gh98's supervisor woken (zs1:p1)`; after the raise's prompt to `zd1:p1` ([inbox#raise-director-told](../../../../docs/specs/inbox.spec.html#raise-director-told)), one prompt to `zs1:p1`, then one to `zd1:p1` naming the PR, merge and the head; the issue comment on #98 in the gh log.
- **Answer twice** (`answer-twice`). `answer gh98-1 send back`: exit 1, the answer on record (`merge`) shown, no new prompt.
- **Empty after** (`empty-after`). `list` says nothing needs the owner.
- **Report after** (`report-after`). The queue holds lane gh99's line alone: gh98-1 is answered.

## Gotchas

- The report reads GitHub for lane gh98's PR, its repository's gate budget and prior counts: none is in the tape, so it names them unread and still exits 0. Its ages come from the testkit's clock, each command's own: the merge ask's age may read `-0m`.

- The comment's body is its tape's request: a change to its wording, or a clock off the recorded minute, refuses `answer` (the comment fails: `fake gh: no recording ...`).
- The driving agent carries `PI_CODING_AGENT`: the answer cases unset it, or they are refused like an agent's.
- The merge ask must run in the lane's checkout with the lane record naming the PR, or it prints `inbox: no ask raised in the owner's inbox: ...` and still passes.
