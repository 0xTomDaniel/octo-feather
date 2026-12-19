# inbox-words

Criteria:

- [inbox#acceptance-more-info](../../../../docs/specs/inbox.spec.html#acceptance-more-info)
- [inbox#acceptance-more-info-explained](../../../../docs/specs/inbox.spec.html#acceptance-more-info-explained)
- [inbox#acceptance-words-read](../../../../docs/specs/inbox.spec.html#acceptance-words-read)
- [inbox#acceptance-words-question](../../../../docs/specs/inbox.spec.html#acceptance-words-question)

Drive criterion: `inbox#acceptance-more-info`
Drive criterion: `inbox#acceptance-more-info-explained`
Drive criterion: `inbox#acceptance-words-read`
Drive criterion: `inbox#acceptance-words-question`

## Sub-features

- `octo-feather-inbox answer ID more-info [--words TEXT|-]` the owner asks more info on an open ask; `answer ID --words TEXT|-` on an ask that is no question, the owner's words picking none of its answers.
- `octo-feather-inbox explain ID TEXT|-`, `reply ID TEXT|-`, `read ID ANSWER` the waiting lane's supervisor's messages and reading.
- `list` marks an ask so waiting; `show` lists its messages. What each records, what it leaves the ask waiting for and who may run it: scripts/inbox.py, its docstring.

## How to get to it (user POV)

- The owner, in any terminal on the factory's box: `octo-feather-inbox answer ID more-info`, `answer ID --words ...`, `list`, `show ID` (`octo-feather-inbox --help`).
- The lane's supervisor, in its pane: `octo-feather-inbox explain|reply ID TEXT`, `read ID ANSWER`, as the line that wakes it names.
- The merge ask itself: the inbox-merge-ask feature (features/inbox-merge-ask.md).

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive inbox-words`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/inbox-words/`.

The world, under `scratch/inbox-words/`: the inbox-merge-ask drive's (features/inbox-merge-ask.md), the testkit's gh answering only real gh's recordings (`merge-tier-1257.json` tier_failed, then `inbox-words-98.json` listed nine times, once per command on the open ask: every one reads the PR's head first, and read), the testkit's clock at that recording's time.

- **Merge ask** (`merge-ask`). In the supervisor's pane: gh98-1 raised.
- **More info** (`more-info`). As the owner, with words: exit 0, `inbox: more info asked on gh98-1; it waits for lane gh98's supervisor's explanation`, the supervisor woken; after the raise's prompt to `zd1:p1` ([inbox#raise-director-told](../../../../docs/specs/inbox.spec.html#raise-director-told)), one prompt to `zs1:p1`.
- **Listed waiting** (`list-explanation`). The ask's line ends `waiting for lane gh98's supervisor's explanation`.
- **Explain** (`explain-refused`, `explain`). From the director's pane: exit 1, `only lane gh98's supervisor explains ask gh98-1`; from the supervisor's: recorded, it offers its answers again.
- **Shown explained** (`show-explained`). The owner's words, then the explanation under the ask, then how to answer it; no waiting line.
- **Words as a question** (`words-question`, `reply`, `show-replied`). The owner's words wait for the reading; the supervisor's reply; the ask open showing the words, the reply and its answers.
- **Words read as merge** (`words-merge`, `list-reading`, `read`). The owner's words; the line marked waiting for the reading; the supervisor's `read gh98-1 merge`: the comment on #98 in the gh log, `notice gh98-2 raised: ...`, one prompt to `zd1:p1` naming the PR, merge and the head.
- **Listed after** (`list-after`). Only the notice, quoting the words and naming merge; no line for gh98-1.

## Gotchas

- The reading's comment body is its tape's request: a change to its wording, the words, or a clock off the recorded minute refuses `read` (the comment fails: `fake gh: no recording ...`).
- The driving agent carries `PI_CODING_AGENT`: the owner's cases unset it, or they are refused like an agent's; the supervisor's cases set `HERDR_PANE_ID` to its pane.
- Each list reads PR #1's head: the tape holds one recorded read per list of the open merge ask.
