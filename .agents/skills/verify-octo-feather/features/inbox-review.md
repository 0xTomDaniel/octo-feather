# inbox-review

Criteria:

- [inbox#acceptance-review-link](../../../../docs/specs/inbox.spec.html#acceptance-review-link)
- [inbox#who-raises](../../../../docs/specs/inbox.spec.html#who-raises) (a review link raised by the kit command that sends it)

Drive criterion: `inbox#acceptance-review-link`

## Sub-features

- `raise review LANE LINK TITLE` the review link lane LANE sends up, an approval in the owner's inbox, run by that lane's supervisor (who may run it and what that proves: scripts/inbox.py, raise_review).
- `list` shows it among the open asks; `show ID` shows the link as the place to answer and offers more info.

## How to get to it (user POV)

- The lane's supervisor, in its pane, once the spec's review row is registered: `octo-feather-inbox raise review LANE LINK TITLE [--why TEXT]...` (`octo-feather-inbox --help`), in place of a herdr-say of the link.
- The owner, in any terminal on the factory's box: `octo-feather-inbox list`, `show ID`; the answer is given on the page the link opens.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive inbox-review`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/inbox-review/`.

The world, under `scratch/inbox-review/`: a scratch state whose lane gh98 names supervisor `zs1:p1`, issue `gh98` and the realcase, the director at `zd1:p1`; the testkit's gh (`tests/gate/kit/testkit/gh.py`) first on PATH with no recording, so a forge call would fail and is logged; the testkit's clock at a fixed minute.

- **Raise refused** (`raise-refused`). From the director's pane: exit 1, `only lane gh98's supervisor raises its review link`, `no review raised`; then **Refused list** (`refused-list`): `list` says `inbox: nothing needs the owner`.
- **Raise** (`raise`). From the supervisor's pane, with a `--why`: exit 0, `inbox: review gh98-1 is in the owner's inbox; who waits: lane gh98's supervisor (zs1:p1)`.
- **Raise again** (`raise-again`). The same link and title: `... is already in the owner's inbox ...`, one ask.
- **List** (`list`). One line: `gh98-1  approval  <realcase>  waits: lane gh98's supervisor  blocks: gh98  <age>  <title>`.
- **Show** (`show`). The ask open, its title and why, ending with `answer: on the page the link opens, <link>` then `or: more info, ...`; no Accept anywhere; no gh call.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- A raising case runs as the world's supervisor pane, `zs1:p1` (who counts: scripts/inbox.py, raise_review); any other pane is refused, as `raise-refused` shows.
- More info is offered only: the `more-info` answer itself is issue 1676's.
