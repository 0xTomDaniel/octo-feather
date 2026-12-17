# inbox-call

Criteria:

- [issue-lifecycle#acceptance-call-weakens](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-weakens)
- [issue-lifecycle#acceptance-call-adds-asked](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-adds-asked)
- [issue-lifecycle#acceptance-call-ruled-no-ask](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-ruled-no-ask)
- [issue-lifecycle#acceptance-call-many](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-many)
- [issue-lifecycle#acceptance-call-ask-replaced](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-ask-replaced)
- [issue-lifecycle#acceptance-call-ask-changed](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-ask-changed) (its refusal in the terminal only: the criterion is Telegram's)
- [inbox#kinds](../../../../docs/specs/inbox.spec.html#kinds), [inbox#ask-life](../../../../docs/specs/inbox.spec.html#ask-life), [inbox#answering](../../../../docs/specs/inbox.spec.html#answering)

Drive criterion: `issue-lifecycle#acceptance-call-weakens`
Drive criterion: `issue-lifecycle#acceptance-call-adds-asked`
Drive criterion: `issue-lifecycle#acceptance-call-ruled-no-ask`
Drive criterion: `issue-lifecycle#acceptance-call-many`
Drive criterion: `issue-lifecycle#acceptance-call-ask-replaced`

## Sub-features

- `octo-feather-spec-status call SPEC ...` the supervisor's spec call logged, raising its ask or notice (which: `octo-feather-spec-status --help`, call).
- `octo-feather-inbox list` and `show ID` a call ask: its answers, the call and its spec text then.
- `octo-feather-inbox answer ID approve`, `answer ID --words TEXT` and `answer ID more-info` on a call ask whose spec text changed (what follows: [inbox#life-stale](../../../../docs/specs/inbox.spec.html#life-stale)).

## How to get to it (user POV)

- The supervisor, in the lane's checkout: `octo-feather-spec-status call docs/specs/<slug>.spec.html --lane LANE --kind KIND ... [--ruling URL]` (`octo-feather-spec-status --help`).
- The owner, in any terminal on the factory's box: `octo-feather-inbox list`, `show ID`, `answer ID CHOICE` (`octo-feather-inbox --help`).
- The record: scripts/inbox.py, its docstring.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive inbox-call`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/inbox-call/`.

The world, under `scratch/inbox-call/`: the inbox-notice drive's (features/inbox-notice.md), with lanes gh96, gh95 and gh94 beside gh98, each naming itself as issue. No pane is sent to and no forge read: no stand-in.

- **Ruled** (`ruled`, `list-ruled`). gh95's adds call on acceptance-a with `--ruling https://github.com/<realcase>/issues/20`: only `logged: <log> (commit it)`; the list: `inbox: nothing needs the owner`.
- **Weakens** (`weakens`). gh98's weakens call on acceptance-b, `drop b`: `inbox: ask gh98-1 is in the owner's inbox: lane gh98 logged a spec call that weakens criterion acceptance-b of x.spec.html: drop b`.
- **Adds** (`adds`). gh96's adds call on acceptance-a: `inbox: ask gh96-1 is in the owner's inbox: ...adds criterion acceptance-a...`.
- **Many** (`many-1` to `many-4`). gh94's four clarifying calls: the first three only logged; the fourth raises notice gh94-1, `lane gh94 made more than three spec calls: its fourth...`.
- **List** (`list`). Three lines: gh98-1 and gh96-1 as `<id>  approval  <realcase>  waits: lane <lane>'s supervisor  blocks: nothing  <age>  <title>  answers: approve, deny, more info`, then the notice gh94-1; nothing from gh95.
- **Replaced** (`replaced`, `show-now`). acceptance-b's text changed to `B holds for one case, &lt;slug&gt;.`: the list shows gh98-2 in gh98-1's place, same title and answers, no gh98-1; `show gh98-2` holds `  acceptance-b: B holds for one case, <slug>.`.
- **Changed** (`approve-changed`). The text changed again; the owner's `answer gh98-2 approve`: exit 1, `ask gh98-2: call changed since the ask (now ask gh98-3)`, `ask gh98-2 is withdrawn (changed), the answer not recorded`.
- **Words changed** (`words-changed`). The text changed again; the owner's `answer gh98-3 --words "why drop it?"`: exit 1, `ask gh98-3: call changed since the ask (now ask gh98-4)`, `ask gh98-3 is withdrawn (changed), the answer not recorded`.
- **More info changed** (`more-info-changed`). Changed again; `answer gh98-4 more-info`: exit 1, the same for gh98-4, now gh98-5.
- **List after** (`list-after`). gh98-5 in gh98-4's place, offering its answers.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- The driving agent carries `PI_CODING_AGENT`: the owner's cases unset it, as `approve-changed`, `words-changed` and `more-info-changed` do, or they are refused as an agent's.
