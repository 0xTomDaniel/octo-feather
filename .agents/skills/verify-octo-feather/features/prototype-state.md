# prototype-state

Criteria:

- [prototyping#acceptance-unfreeze](../../../../docs/specs/prototyping.spec.html#acceptance-unfreeze)

Drive criterion: `prototyping#acceptance-unfreeze`

What state prints and which note counts as sent while frozen: `octo-feather-prototype --help`, state.

## Sub-features

- `state-started` a started session never frozen: live.
- `state-frozen` after a freeze: frozen, naming the candidate.
- `state-live` the note sent: live, that candidate withdrawn, the note named.

## How to get to it (user POV)

- The shaper, asked by the owner for the session's state, runs `octo-feather-prototype state SLUG` from any checkout of the target and answers from its lines.
- The owner writes a note on the frozen candidate's screen in Spec Chat's review page; the page sends it as written.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0; the kit's vendored cache holds Spec Chat at its pin (`just vendored-fetch`).

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive prototype-state`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/prototype-state/`.

The world is [prototype-freeze](./prototype-freeze.md)'s: the fixture target, Spec Chat at the kit's pin on loopback, the owner's events as `curl` posts to `/api/events`.

- **Start** (`start`). Exit 0.
- **Started** (`state-started`). Exit 0, stdout exactly `state: live`.
- **Frozen** (`freeze`, `state-frozen`). After the prototyper's commit and a freeze: `state: frozen` and `candidate: <the freeze's candidate>`.
- **Sent** (`note`, `note-sent`, `state-live`). The owner's comment on `#value` and its hand-off, posted as the page sends a note (each as written, with its own hand-off): `state: live`, `withdrawn: <that candidate>`, `note: mockups/screen/01-screen.mockup.html: u1 on #value: 'Make the value bold'`.
- **Stopped** (`stop`, `review-host-stop`). Each exit 0.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- The withdrawn candidate stays served and at spec/SLUG's head until the next freeze (`octo-feather-prototype --help`, freeze).
- The review service and the frozen prototype outlive their cases: the drive stops both in its last cases, even when an earlier case failed.
