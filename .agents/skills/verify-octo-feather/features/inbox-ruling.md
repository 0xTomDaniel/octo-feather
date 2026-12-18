# inbox-ruling

Criteria:

- [inbox#acceptance-words-chat](../../../../docs/specs/inbox.spec.html#acceptance-words-chat)

Drive criterion: `inbox#acceptance-words-chat`

## Sub-features

- `octo-feather-lane ruling PR HEAD --words TEXT|-` in the director's pane posts the owner's words on the lane's issue (`octo-feather-lane --help`, ruling), then answers the lane's open tier 3 merge ask for that PR at that head, read by the director as merge, and raises the notice of that reading (when, and what it records: scripts/inbox.py, answer_ruling).
- `octo-feather-inbox list` shows that notice and no open ask for the PR; `show ID` the ask answered, the ruling's comment as its comment.

## How to get to it (user POV)

- The supervisor, in the lane's checkout: `octo-feather-lane merge-ask PR --status FILE` passing at tier 3 raises the ask (features/inbox-merge-ask.md).
- The director, in its own pane: `octo-feather-lane ruling PR HEAD --words TEXT`.
- The owner, in any terminal on the factory's box: `octo-feather-inbox list`, `show ID` (`octo-feather-inbox --help`).
- The record: scripts/inbox.py, its docstring.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive inbox-ruling`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/inbox-ruling/`.

The world, under `scratch/inbox-ruling/`: inbox-merge-ask's (a clone of `realcase-tiers.bundle` on `gh1255-1257-tier`, lane gh98 naming `pr = 1`, supervisor `zs1:p1`, issue `gh98`, the director at `zd1:p1`, both panes in the testkit's Herdr); the testkit's gh answering only real gh's recordings (`merge-tier-1257.json` tier_failed, then `inbox-ruling-98.json` ruled: the PR read, GitHub's compare, the comment on #98; then `inbox-merge-ask-98.json` listed, the PR's head the ask's subject check reads before the ruling posts); the testkit's clock at that recording's time.

- **Merge ask** (`merge-ask`). In the supervisor's pane: exit 0, `Tier: 3`, ask gh98-1 in the owner's inbox.
- **Ruling** (`ruling`). In the director's pane, `ruling 1 e8bfbde9214f --words "yes, merge #1 as it is"`: exit 0, the comment's link alone on stdout; stderr ends with the posted line, `ruling: ask gh98-1 answered: the owner's words, read by the director as merge; notice gh98-2 raised` and `ruling: lane gh98's supervisor woken (zs1:p1)`; after the raise's prompt to `zd1:p1` ([inbox#raise-director-told](../../../../docs/specs/inbox.spec.html#raise-director-told)), one prompt, to `zs1:p1`; one issue comment in the gh log.
- **List** (`list`). One line: the notice gh98-2 quoting the words and naming merge as the director's reading; no open ask for PR #1.
- **Show** (`show`). `ask gh98-1: approval, answered`, by director (director's pane), `> merge`, the ruling's comment.

## Gotchas

- The comment's body is its tape's request: a change to the ruling's wording, the words, or a clock off the recorded minute fails the ruling (`fake gh: no recording ...`).
- Where it answers no ask (when: scripts/inbox.py, answer_ruling), the ruling posts the same and says `ruling: no ask answered: <why>` (tests/gate/kit/inbox_ruling.py proves it; the drive does not).
