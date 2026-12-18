# inbox-call

Criteria:

- [issue-lifecycle#acceptance-call-weakens](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-weakens)
- [issue-lifecycle#acceptance-call-adds-asked](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-adds-asked)
- [issue-lifecycle#acceptance-call-ruled-no-ask](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-ruled-no-ask)
- [issue-lifecycle#acceptance-call-many](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-many)
- [issue-lifecycle#acceptance-call-ask-replaced](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-ask-replaced)
- [issue-lifecycle#acceptance-call-ask-changed](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-ask-changed) (its refusal in the terminal only: the criterion is Telegram's)
- [issue-lifecycle#acceptance-call-ask-denied](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-ask-denied)
- [issue-lifecycle#acceptance-call-denied](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-denied)
- [issue-lifecycle#acceptance-call-approved-tier](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-approved-tier) (the rule: [issue-lifecycle#gates-tier-ruling](../../../../docs/specs/issue-lifecycle.spec.html#gates-tier-ruling))
- [issue-lifecycle#acceptance-call-ask-into-merge](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-ask-into-merge) (the rule: [issue-lifecycle#gates-call-decision](../../../../docs/specs/issue-lifecycle.spec.html#gates-call-decision))
- [issue-lifecycle#acceptance-call-listed](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-listed)
- [issue-lifecycle#acceptance-call-added](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-call-added)
- [inbox#kinds](../../../../docs/specs/inbox.spec.html#kinds), [inbox#ask-life](../../../../docs/specs/inbox.spec.html#ask-life), [inbox#answering](../../../../docs/specs/inbox.spec.html#answering)

Drive criterion: `issue-lifecycle#acceptance-call-weakens`
Drive criterion: `issue-lifecycle#acceptance-call-adds-asked`
Drive criterion: `issue-lifecycle#acceptance-call-ruled-no-ask`
Drive criterion: `issue-lifecycle#acceptance-call-many`
Drive criterion: `issue-lifecycle#acceptance-call-ask-replaced`
Drive criterion: `issue-lifecycle#acceptance-call-ask-denied`
Drive criterion: `issue-lifecycle#acceptance-call-denied`
Drive criterion: `issue-lifecycle#acceptance-call-approved-tier`
Drive criterion: `issue-lifecycle#acceptance-call-ask-into-merge`
Drive criterion: `issue-lifecycle#acceptance-call-listed`
Drive criterion: `issue-lifecycle#acceptance-call-added`

## Sub-features

- `octo-feather-spec-status call SPEC ...` the supervisor's spec call logged, raising its ask or notice (which: `octo-feather-spec-status --help`, call).
- `octo-feather-inbox list` and `show ID` a call ask: its answers, the call and its spec text then.
- `octo-feather-inbox answer ID approve`, `answer ID --words TEXT` and `answer ID more-info` on a call ask whose spec text changed (what follows: [inbox#life-stale](../../../../docs/specs/inbox.spec.html#life-stale)).
- `octo-feather-inbox answer ID deny|approve` on a call ask: the comment on the lane's issue, the supervisor woken; an approval linked from the call's line as its `ruling`; how `octo-feather-lane merge-ask` reads it: `octo-feather-lane --help`, merge-ask. `read ID approve|deny` of the owner's words on it, the same effects (`octo-feather-inbox --help`).
- `octo-feather-lane merge-ask PR`: the spec calls the lane adds listed after the tier block; a tier 3 one's ask, the calls it offers deny for and the call asks it takes over: [issue-lifecycle#gates-call-decision](../../../../docs/specs/issue-lifecycle.spec.html#gates-call-decision), [inbox#kind-merge](../../../../docs/specs/inbox.spec.html#kind-merge); `octo-feather-inbox answer ID deny <call>` on it, or `read ID deny <call>` of the owner's words (`octo-feather-inbox --help`).

## How to get to it (user POV)

- The supervisor, in the lane's checkout: `octo-feather-spec-status call docs/specs/<slug>.spec.html --lane LANE --kind KIND ... [--ruling URL]` (`octo-feather-spec-status --help`).
- The owner, in any terminal on the factory's box: `octo-feather-inbox list`, `show ID`, `answer ID CHOICE` (`octo-feather-inbox --help`).
- The record: scripts/inbox.py, its docstring.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive inbox-call`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/inbox-call/`.

The world, under `scratch/inbox-call/`: the inbox-notice drive's (features/inbox-notice.md), with lanes gh96, gh95 and gh94 beside gh98, each naming itself as issue; criterion acceptance-c added to x.spec.html after acceptance-b (`C holds.`), planned in its status file. The testkit's Herdr first on PATH, the director's pane zd1:p1 its one pane; no forge read.

- **Ruled** (`ruled`, `list-ruled`). gh95's adds call on acceptance-c with `--ruling https://github.com/<realcase>/issues/20`: only `logged: <log> (commit it)`; the list: `inbox: nothing needs the owner`.
- **Weakens** (`weakens`). acceptance-b weakened to `B holds for some cases.`; gh98's weakens call on it, `drop b`: `inbox: ask gh98-1 is in the owner's inbox: lane gh98 logged a spec call that weakens criterion acceptance-b of x.spec.html: drop b`; zd1:p1 gets the one line `inbox: ask gh98-1 raised in the owner's inbox for lane gh98 (call approval): <that title>; the owner answers it, nothing to relay` ([inbox#raise-director-told](../../../../docs/specs/inbox.spec.html#raise-director-told)).
- **Adds** (`adds`). gh96's adds call on acceptance-c, `adds c`: `inbox: ask gh96-1 is in the owner's inbox: ...adds criterion acceptance-c...`.
- **Many** (`many-1` to `many-4`). gh94's four clarifying calls: the first three only logged; the fourth raises notice gh94-1, `lane gh94 made more than three spec calls: its fourth...`.
- **List** (`list`). Three lines: gh98-1 and gh96-1 as `<id>  approval  <realcase>  waits: lane <lane>'s supervisor  blocks: nothing  <age>  <title>  answers: approve, deny, more info`, then the notice gh94-1; nothing from gh95.
- **Replaced** (`replaced`, `show-now`). acceptance-b's text changed to `B holds for one case, &lt;slug&gt;.`: the list shows gh98-2 in gh98-1's place, same title and answers, no gh98-1; `show gh98-2` holds `  acceptance-b: B holds for one case, <slug>.`.
- **Changed** (`approve-changed`). The text changed again; the owner's `answer gh98-2 approve`: exit 1, `ask gh98-2: call changed since the ask (now ask gh98-3); ask gh98-2 is withdrawn (changed): answer ask gh98-3, the call as it now reads; nothing recorded`.
- **Words changed** (`words-changed`). The text changed again; the owner's `answer gh98-3 --words "why drop it?"`: exit 1, the same for gh98-3, now gh98-4.
- **More info changed** (`more-info-changed`). Changed again; `answer gh98-4 more-info`: exit 1, the same for gh98-4, now gh98-5.
- **List after** (`list-after`). gh98-5 in gh98-4's place, offering its answers.
- **Show changed** (`show-changed`). Changed again; `show gh98-5`: exit 1, the same for gh98-5, now gh98-6, ending `nothing shown` ([inbox#life-stale](../../../../docs/specs/inbox.spec.html#life-stale)).
- **Answers** (their own worlds, `scratch/inbox-call-deny/` and `scratch/inbox-call-approve/`, each with the testkit's gh answering only `tests/gate/kit/testkit/recordings/inbox-call-98.json` and its Herdr panes zs1:p1, zd1:p1; the clock at each recording's minute).
  - **Deny** (`deny-call`, `deny`). gh98's weakens call on acceptance-b (`drop b`, the spec's B text weakened); the owner's `answer gh98-1 deny`: `inbox: answer to gh98-1 recorded: deny`, `comment: https://github.com/<realcase>/issues/98#issuecomment-7802127177`, `lane gh98's supervisor woken (zs1:p1)`; the lines delivered: zd1:p1 (the raise), zs1:p1 holding `: deny; send the call back as rework: revert its spec edit`, then zd1:p1 (the answer).
  - **Denied** (`denied-check`, `denied-calls`). The supervisor's act by hand: the spec's B text back, the call line's `denied` set `{"at": "2026-12-11T00:20:00Z", "note": "the owner denied"}`; `octo-feather-spec-status check` exits 0; `calls --since <base>` shows `1. weakens DENIED (2026-12-11T00:20:00Z: the owner denied): ..., lane gh98, role supervisor, ...` and `(1 weakens, 0 adds, 0 clarifies; 1 denied).`.
  - **Approve** (`approve-call`, `approve`, `approve-linked`). The repo cloned from `inbox-call-98.bundle` (realcase PR #112) at its base; gh98's adds call on acceptance-c (spec and status as J holds them); the owner's `answer gh98-1 approve`: `recorded: approve`, `comment: .../issues/98#issuecomment-7802194709`, woken; the call log now equals J's, its line's `ruling` that comment.
  - **Approved tier** (`approved-tier`). At H (`origin/gh98-1791-approved`), a full pass recorded at J, lane gh98 naming PR 112: `octo-feather-lane merge-ask 112 --status docs/specs/demo.status.json --repo <realcase>` holds `Tier: 2`, `- spec call demo 2026-12-17T09:00:00Z adds acceptance-c: approved by the owner on its ask, <that comment>`, `Waits for: nobody`.
- **Taken over** (its own world, `scratch/inbox-call-into/`: the testkit's gh answering only `inbox-call-98.json` tier_into, listed_into and denied_into; Herdr's zs1:p1, zd1:p1; `inbox-call-98.bundle` (realcase PR #116) at its base, a full gate pass at its J, lane gh98 naming PR 116; the clock at 2026-12-17T09:00:00Z). The rule: [issue-lifecycle#gates-call-decision](../../../../docs/specs/issue-lifecycle.spec.html#gates-call-decision), [inbox#kind-merge](../../../../docs/specs/inbox.spec.html#kind-merge).
  - **Call** (`into-call`). gh98's adds call on acceptance-c (`adds acceptance-c`, why `c is due`, evidence `a failing command for c`), the spec and status as #116's J holds them: ask gh98-1 raised.
  - **Merge ask** (`into-merge-ask`). At H (`origin/gh98-1780-into`): `merge-ask 116 --status docs/specs/demo.status.json --repo <realcase>`: `Tier: 3`; stderr `inbox: merge ask gh98-2 (PR #116 at 5188c393b0fd) is in the owner's inbox`.
  - **List** (`into-list`). One line: gh98-2 ... `merge PR #116: g  answers: merge, send back, more info, deny spec call demo 2026-12-17T09:00:00Z adds acceptance-c`; no gh98-1.
  - **Show** (`into-show`). `ask gh98-1: approval, withdrawn`, ending `> taken over by the merge ask gh98-2`.
  - **Deny** (`into-deny`). The owner's `answer gh98-2 deny spec call ...`: `recorded: deny spec call ...`, `comment: .../issues/98#issuecomment-7815357286`, `lane gh98's supervisor woken (zs1:p1)`; zs1:p1's line holds `: deny spec call ...; send the call back as rework`.
- **Another version** (its own world, `scratch/inbox-call-into-other/`, as Taken over's; gh answering tier_into alone).
  - **Call** (`into-other-call`). The same call logged with acceptance-c reading `C holds for two cases.`: ask gh98-1; then the spec as J holds it at H, that edit left unpushed in the checkout.
  - **Refused** (`into-other-refused`). `merge-ask 116 ...`: exit 1, the tier block printed, stderr `octo-feather-lane merge-ask: merge ask of PR #116 refused: call ask gh98-1 is open on <the call as logged> with text {"acceptance-c": "...C holds for two cases.</p>"}; PR #116's head 5188c393b0fd has <the call> with text {"acceptance-c": "...C holds.</p>"}. Settle it first: recheck with octo-feather-inbox list (its one subject check withdraws an ask its call's worktree no longer holds as asked), that worktree holding the call meant, and push the matching call log and spec so the PR's head carries them; then rerun octo-feather-lane merge-ask 116; nothing raised or withdrawn`; no `inbox: merge ask` line.
  - **List** (`into-other-list`). One line: gh98-1, `answers: approve, deny, more info`.
- **PR #22** (its own world, `scratch/inbox-call-taken/`: the testkit's gh answering only `merge-tier-1258.json` tier_clarify and tier_adds; Herdr's zs1:p1, zd1:p1; a clone of `realcase-tiers.bundle`, a full gate pass at PRs #21's and #22's J; lane gh1255 naming PR 22, issue gh98; the clock at 2026-12-17T12:00:00Z).
  - **Call** (`taken-call`). gh1255's adds call on acceptance-d (`adds acceptance-d`, why `the realcase recording for #1258`, evidence `a recorded case of the merge ask's tier (octo-feather #1258)`) in a spec repo of its own, acceptance-d reading `D holds.`, the clock frozen at 2026-11-24T22:35:47Z: PR #22's call, field for field: ask gh1255-1 raised.
  - **Listed** (`calls-listed`). `merge-ask 21`: under `Clarifies or adds detail, criteria unchanged (listed): 1`, `1. clarifies: docs/specs/demo.spec.html, lane gh1255, role supervisor, at 2026-11-24T22:35:47Z` with its anchors, criteria, what and why lines; `Waits for: nobody`; no `inbox:` line.
  - **Another repository** (`taken-other-repo`). `merge-ask 22 --repo 0xTomDaniel/octo-feather`: exit 1, `lane gh1255's record and its asks are in 0xTomDaniel/octo-feather-realcase, this merge ask reads PR #22 in 0xTomDaniel/octo-feather: ...; nothing read, no ask raised`, no gh call. Why: the subject key (scripts/inbox.py, bound_lane).
  - **Unread** (`taken-unread`). `merge-ask 22`: exit 1; stdout `Adds scope or a criterion (flagged: added scope; ...): 1` and its `1. adds: ...` line, `Clarifies ... (listed): 0`; stderr `... refused: call ask gh1255-1 is open on ...; PR #22's head 382aee818332 has spec call demo 2026-11-24T22:35:47Z adds acceptance-d, unreadable at 382aee818332 (docs/specs/demo.spec.html not there). Settle it first: ...; nothing raised or withdrawn` (#22's head holds no demo spec).
  - **List** (`taken-list`). One line: gh1255-1, `answers: approve, deny, more info`.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- The driving agent carries `PI_CODING_AGENT`: the owner's cases unset it, as `approve-changed`, `words-changed` and `more-info-changed` do, or they are refused as an agent's.
