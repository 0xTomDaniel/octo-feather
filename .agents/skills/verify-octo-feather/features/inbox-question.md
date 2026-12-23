# inbox-question

Criteria:

- [inbox#acceptance-inbox-empty](../../../../docs/specs/inbox.spec.html#acceptance-inbox-empty)
- [inbox#acceptance-director-question](../../../../docs/specs/inbox.spec.html#acceptance-director-question)
- [inbox#acceptance-question-answered](../../../../docs/specs/inbox.spec.html#acceptance-question-answered)
- [inbox#acceptance-agent-refused](../../../../docs/specs/inbox.spec.html#acceptance-agent-refused)
- [inbox#answering](../../../../docs/specs/inbox.spec.html#answering) (the answer's checks and its one fixed effect)

Drive criterion: `inbox#acceptance-inbox-empty`
Drive criterion: `inbox#acceptance-director-question`
Drive criterion: `inbox#acceptance-question-answered`
Drive criterion: `inbox#acceptance-agent-refused`

## Sub-features

- `list` the owner's open asks, one line each, or `inbox: nothing needs the owner`.
- `raise question LANE TITLE` the director's question in the name of lane LANE's supervisor, only in the director's pane.
- `show ID` one ask: its fields, then how to answer it or the answer on record.
- A usage slip (arguments matching no form, as `show ID approve`): one line naming the slip and the right form on stderr, exit 64, never the whole help (`octo-feather-inbox --help`).
- `answer ID --words TEXT|-` the owner's words: recorded, the lane's issue commented, the supervisor woken and the director told one line each; refused, nothing recorded, when the comment fails or from an agent's pane (what it reads and what it proves: scripts/inbox.py, AGENT_DECLARED).

## How to get to it (user POV)

- The owner, in his own login shell on the factory's box (never an agent's pane), nothing running: `octo-feather-inbox list`, `show ID`, `answer ID --words ...` (`octo-feather-inbox --help`). His shell finds it through README's link into `~/.local/bin`; `just install-check`'s `inbox` line proves it (features/install-check.md). The director, in its pane: `octo-feather-inbox raise question LANE TITLE`.
- What it reads and writes: scripts/inbox.py, its record docstring.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive inbox-question`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/inbox-question/`.

The world, under `scratch/inbox-question/`: a scratch state whose lane gh98 names supervisor `zs1:p1`, issue `gh98` and the realcase, the director at `zd1:p1`; both panes in the testkit's Herdr (`tests/gate/kit/testkit/herdr.py`, its `prompts` the lines delivered); the testkit's gh (`testkit/gh.py`) answering only the real comment recorded on realcase #98 (`testkit/recordings/inbox-question-98.json`); the testkit's clock at the recorded minute.

- **Empty** (`empty`). `list`: exit 0, stdout exactly `inbox: nothing needs the owner`.
- **Raise refused** (`raise-refused`). From the supervisor's pane: exit 1, `only the director raises a question to the owner`, `no question raised`; then **Refused list** (`refused-list`): `list` says `inbox: nothing needs the owner`.
- **Raise** (`raise`). From the director's pane, with a `--why`: exit 0, `inbox: question gh98-1 is in the owner's inbox; who waits: lane gh98's supervisor (zs1:p1)`.
- **List** (`list`). One line: `gh98-1  question  <realcase>  waits: lane gh98's supervisor  blocks: gh98  <age>  <title>`.
- **Show** (`show`). The ask open, its title and why, ending with how to answer it in words, then more info.
- **Agent refused** (`agent-refused`). `answer` with `OCTO_FEATHER_ROLE=supervisor`: exit 1, `only the owner answers an ask`, `ask gh98-1 is still open`; nothing sent to any pane, no gh call.
- **Answer** (`answer`). As the owner (the case's command unsets `PI_CODING_AGENT` and `OCTO_FEATHER_ROLE`): exit 0, `recorded; question closed`, the comment's link, `lane gh98's supervisor woken (zs1:p1)`; one prompt to `zs1:p1` quoting the words, then one to `zd1:p1` naming the ask; gh asked once, the issue comment on #98.
- **Show answered** (`show-answered`). The ask answered, the owner's words quoted, the comment's link.
- **Empty after** (`empty-after`). `list` says nothing needs the owner again.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- The comment's body is its tape's request: a change to its wording, or a clock off the recorded minute, fails `answer`, exit 1, `the comment on issue 98 failed (... fake gh: no recording for call 1 ...)`; re-recording posts a real comment on realcase #98 (tests/gate/kit/inbox_question.py's docstring names the world).
- The drive runs every case through the contract's entry, never from a login shell, and replays no usage slip. Both are proven by `tests/gate/kit/test_inbox_owner_shell.py`. `answer_lines` runs `show`'s `or:` line as printed and its `answer:` line, with the words in place of `TEXT|-`, from a login shell with no agent environment. `usage_slips` replays the slips, `show gh98-1 approve` first, each one line and exit 64, with the agent refusal unchanged. By hand: `scripts/octo-feather-inbox show gh1835-1 approve; echo $?` prints the one line and 64.
- The driving agent carries `PI_CODING_AGENT`, which the drive's env keeps: a case that answers as the owner must unset it, as `answer` does, or it is refused like an agent.
