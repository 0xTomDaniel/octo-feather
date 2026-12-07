# prototype-call

Criteria:

- [prototyping#acceptance-interface-call](../../../../docs/specs/prototyping.spec.html#acceptance-interface-call)

Drive criterion: `prototyping#acceptance-interface-call`

What the command does, its refusals and the page: `octo-feather-prototype --help`, call. The comparison, the records and a call as a step's baseline: `scripts/prototype_compare.py`'s docstring. The listing: `octo-feather-spec-status --help`, calls.

## Sub-features

- `call-refused` a step not in the accepted mockup: exit 2, no call log written.
- `call` the supervisor's interface call on step `shown` after turning its heading red: one interface line in the call log naming the step at the head.
- `calls` `octo-feather-spec-status calls` lists it in its own group, naming the step, with its page link.
- `page`, `picture` the page, fetched from the review host, shows the screen before and after at each width; its pictures are served as PNG.

## How to get to it (user POV)

- The supervisor of a lane that promoted an accepted evolutionary prototype changes a walkthrough step's screen, commits, then runs, in the lane's checkout and its own Herdr pane, `octo-feather-prototype call <slug> <mockup file>#<step> --why "..." --evidence "..."`, and commits the call log line it appends.
- The merge ask's calls list: `octo-feather-spec-status calls`.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0; agent-browser at its pin with its Chrome (`just install-check`); the pinned Spec Chat in the vendored cache (`just vendored-fetch`).

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive prototype-call`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/prototype-call/`.

The world: the prototype-compare drive's scratch target (a candidate by plain git, the spec PR merged to main), one lane branch `gh12` off main promoting the prototype and turning the heading red; the pinned Spec Chat extracted into the scratch, its review service on loopback with its state in the scratch's XDG_STATE_HOME, which holds the evidence store and the call pages' repo too; the caller's pane `w1:p2`.

- **Refused** (`call-refused`). Step `01-screen.mockup.html#nowhere`: exit 2, `not a step of the accepted mockups`, no `screen.calls.jsonl`.
- **Call** (`call`). Exit 0, `call: interface, step 01-screen.mockup.html#shown, commit <head>`; the log holds one line, kind `interface`, steps that step, commit the head.
- **Listed** (`calls`). `octo-feather-spec-status calls --since main docs/specs`: exit 0, the group `Changes a screen of an accepted evolutionary prototype`, `steps: 01-screen.mockup.html#shown`, `page: http://127.0.0.1:<port>/screen-calls/docs/<name>.spec.html`.
- **Page** (`page`, `picture`). The page answers with images `before at 1440`, `after at 1440`, `before at 390`, `after at 390`; the built picture at 390 answers `200 image/png`.
- **Side effects.** The review service is stopped through `review-host stop` (`review-host-stop`); every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- `just qc` passing the step against the call's picture, and failing it again once the call is denied, is the tagged test's (tests/gate/kit/test_prototype_call.py): qc's status commit runs `octo-feather-spec-status check`, which accepts kind `interface` only once #1483 lands.
- The call takes its pictures in the caller's own run, not the qc sandbox: agent-browser finds its Chrome as the caller's HOME does.
