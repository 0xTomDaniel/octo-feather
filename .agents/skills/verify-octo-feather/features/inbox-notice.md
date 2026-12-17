# inbox-notice

Criteria:

- [inbox#acceptance-notice-listed](../../../../docs/specs/inbox.spec.html#acceptance-notice-listed)
- [inbox#acceptance-notice-dismissed](../../../../docs/specs/inbox.spec.html#acceptance-notice-dismissed)
- [inbox#kinds](../../../../docs/specs/inbox.spec.html#kinds) (a lane's fourth spec call notice, raised when the call is logged)

Drive criterion: `inbox#acceptance-notice-listed`
Drive criterion: `inbox#acceptance-notice-dismissed`

## Sub-features

- `octo-feather-spec-status call SPEC ...` the supervisor's spec call logged, raising its notices (which: `octo-feather-spec-status --help`, call).
- `octo-feather-inbox list` and `show ID` a notice: nothing to answer, only dismiss.
- `octo-feather-inbox dismiss ID` the owner's dismiss: the notice leaves the list.

## How to get to it (user POV)

- The supervisor, in the lane's checkout: `octo-feather-spec-status call docs/specs/<slug>.spec.html --lane LANE --kind KIND ...` (`octo-feather-spec-status --help`); `octo-feather-prototype call` logs its interface call the same way.
- The owner, in any terminal on the factory's box: `octo-feather-inbox list`, `show ID`, `dismiss ID` (`octo-feather-inbox --help`).
- The record: scripts/inbox.py, its docstring.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive inbox-notice`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/inbox-notice/`.

The world, under `scratch/inbox-notice/`: a scratch state whose lane gh98 names supervisor `zs1:p1`, issue `gh98` and the realcase, the director at `zd1:p1`; a scratch target repo whose `docs/specs/x.spec.html` holds criteria acceptance-a and acceptance-b, its status file accepted at its one commit. No pane is sent to and no forge read: no stand-in.

- **Question** (`question`). From the director's pane, `raise question gh98 "Ship it?"`: exit 0, gh98-1 in the owner's inbox.
- **Refused** (`refused`, `refused-calls`). A weakens call for lane gh97, which has no record: exit 1, `no open lane gh97`, `nothing written`; `calls --since` the spec's commit lists 0 calls.
- **Three calls** (`call-1` to `call-3`). Lane gh98's clarifying calls on acceptance-a: each only `logged: <log> (commit it)`.
- **Fourth** (`fourth`). Its fourth: exit 0, `logged: <log> (commit it)` and `inbox: notice gh98-2 is in the owner's inbox: lane gh98 made more than three spec calls: its fourth, of kind clarifies, on criterion acceptance-a of x.spec.html: word a 4`.
- **List** (`list`). Two lines: the question gh98-1, then `gh98-2  notice  <realcase>  nothing to answer  <age>  <title>`.
- **Show** (`show`). `ask gh98-2: notice, open`, who waits nobody, ending with how to dismiss it.
- **Agent refused** (`agent-refused`). `dismiss` with `OCTO_FEATHER_ROLE=supervisor`: exit 1, `only the owner dismisses a notice`, `gh98-2 is still open`.
- **Dismiss** (`dismiss`, `dismiss-again`). As the owner: exit 0, `inbox: notice gh98-2 dismissed`; again: exit 1, `dismissed already`.
- **List after** (`list-after`). Only the question gh98-1.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- The driving agent carries `PI_CODING_AGENT`, which the drive's env keeps: a case that dismisses as the owner must unset it, as `dismiss` does, or it is refused like an agent.
