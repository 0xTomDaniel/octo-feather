# prototype-freeze

Criteria:

- [prototyping#acceptance-freeze](../../../../docs/specs/prototyping.spec.html#acceptance-freeze)
- [prototyping#acceptance-freeze-open-note](../../../../docs/specs/prototyping.spec.html#acceptance-freeze-open-note)

Drive criterion: `prototyping#acceptance-freeze`
Drive criterion: `prototyping#acceptance-freeze-open-note`

What a candidate is, what freeze refuses and what it prints: `octo-feather-prototype --help`.

## Sub-features

- `start` the shaper starts the session in spec/screen's checkout: the prototyper's checkout and the review link.
- `open-note` freeze with the owner's note handed off and acknowledged, not resolved: refused naming it, nothing made.
- `freeze` the owner resolved it: the candidate at spec/screen, the review link and the screen's page.
- `page` the screen's page through Spec Chat names the candidate: its answer's header, and its top line as a browser draws it (Spec Chat's prototype commit line), the shaper's checkout moved on past it.
- `screen` the screen at the session's prototype origin shows the candidate's tree.

## How to get to it (user POV)

- The shaper, in its own checkout (spec/SLUG checked out): `octo-feather-prototype start SLUG SPEC --owner PANE --question <the question>` (it spawns and briefs the prototyper), then, once the owner asks to review the screen, `octo-feather-prototype freeze SLUG`; `stop SLUG` stops the served candidate.
- The owner writes notes on the screen's mockup page in Spec Chat's review page, and resolves them there.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0; the kit's vendored cache holds Spec Chat at its pin (`just vendored-fetch`); for the page line, `agent-browser` and qc.toml's [browser] headless shell (`just install-check`).

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive prototype-freeze`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/prototype-freeze/`.

The world: a scratch copy of `tests/fixtures/prototype-target` on main, spec/screen in the shaper's checkout, Spec Chat extracted at the kit's pin (`check-vendored --extract`), its state in a scratch `XDG_STATE_HOME` and its service on loopback; the shaper's pane w1:p1 of a testkit Herdr world, as `prototype-spike.md` says. Each case runs from the shaper's checkout (`env -C <checkout>`); the owner's events are `curl` posts to `/api/events`, as the page posts them; the prototyper's commit is the drive's own git step.

- **Help** (`help`). `--help` names freeze, the candidate's trailer and the record's path.
- **Start** (`start`). Exit 0, the prototyper's checkout, its `prototyper:` pane and a review link on loopback.
- **Note** (`note`, `note-sent`, `acknowledge`). The owner's comment on `#value` and its hand-off, then the agent's acknowledgement by Spec Chat's own `emit-reply.sh`.
- **Open note** (`open-note`). Exit 2, `01-screen.mockup.html: note u1 on #value is acknowledged` and the note's text on stderr; spec/screen unmoved, no frozen checkout. Acknowledged settles nothing, as done does not (which statuses settle a note: `octo-feather-prototype --help`, freeze).
- **Freeze** (`resolve`, `freeze`). The owner's resolve, then exit 0: `candidate:` at spec/screen's head, a `screen:` line for the mockup page.
- **Page** (`page`). The mockup page's `X-Spec-Chat-Commit` header names the candidate.
- **Page line** (`page-line-open`, `page-line-drawn`, `page-line`, `page-line-close`). The shaper commits past the candidate on spec/screen (the drive's own git step); the mockup page opened by `agent-browser` in qc.toml's [browser] pin's headless shell (its state in the scratch): once Spec Chat draws `#hx-proto-commit`, it reads `Prototype at <the candidate's 7-character id>`, the full id its title (why the candidate: `octo-feather-prototype --help`, freeze). Unreachable, not passed, on a box without that shell or `agent-browser` (`just install-check`).
- **Screen** (`screen`). The prototype origin through Spec Chat shows `<h1>Candidate one</h1>`.
- **Stopped** (`stop`, `review-host-stop`). The served candidate and the review service stopped, each exit 0.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- The review service and the frozen prototype outlive their cases: the drive stops both in its last cases (`stop`, `review-host stop`), even when an earlier case failed.
- A stale vendored cache fails the world's set-up (`check-vendored --extract`), before any case: run `just vendored-fetch`.
- The candidate invariants across two freezes (`git revert -m 1`, a fresh clone's find) are the tagged test's, `tests/gate/kit/test_prototype_freeze.py`, not this drive's.
